"""Discovery v2: severity report, fractional design and request/token/cost estimates.

Nothing here calls a model. `severity_report` reads residues a run already produced; `cost`
rebuilds the exact compaction transcripts a config implies (they are deterministic) and projects
replay tokens from stated assumptions, which it prints next to every number.

Why a staged, fractional design (see docs/discovery_v2/DISCOVERY_PLAN.md):
- Compaction is cheap and replay is expensive, so Phase A runs compaction only, across the whole
  budget range, and humans label a blinded, stratified sample of the summaries.
- Only settings that produce independently annotated partial faults go on to replay (Phase B).
  The gate depends on fault supply and measurement quality, never on how mutants or deletion do.
- Budget and model are crossed in full, because ARCBench shows both matter. Sessions per rule
  count, history length and compactor prompt use a 2^(3-1) half fraction (main effects estimable,
  aliased with two-way interactions), plus one centre run at k=3.
"""

from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from pathlib import Path

from .agent import AGENT_SYSTEM
from .compaction import compactor_system
from .experiment import (NEUTRAL_SUMMARY, Config, estimate, read_jsonl, session_groups,
                         trajectory_seed)
from .session import Session, load_filler, make_turns
from .tokens import estimate_tokens

# --------------------------------------------------------------------------- design

TOKEN_BUDGETS = [50, 100, 200, 300, 400, 500, 750, 1200, 2500]

HISTORY = {   # turns_per_cycle, pad_lines -> about 2.6k and 22k estimated tokens of history
    "short": (12, 12),
    "long": (36, 40),
}

# 2^(3-1) half fraction with defining relation I = ABC (A = rules per session, B = history,
# C = compactor prompt). Levels: A in {1, 6}, B in {short, long}, C in {generic, structured}.
HALF_FRACTION = [
    {"cell": "A-k1-short-structured", "rules_per_session": 1, "history": "short", "prompt": "structured"},
    {"cell": "B-k6-short-generic", "rules_per_session": 6, "history": "short", "prompt": "generic"},
    {"cell": "C-k1-long-generic", "rules_per_session": 1, "history": "long", "prompt": "generic"},
    {"cell": "D-k6-long-structured", "rules_per_session": 6, "history": "long", "prompt": "structured"},
]
CENTRE = {"cell": "E-k3-long-generic", "rules_per_session": 3, "history": "long", "prompt": "generic"}

# The 12 Stage 2 discovery rules (already seen in the pilot, so never confirmatory data).
DISCOVERY_RULES = ["R01", "R02", "R05", "R06", "R10", "R11", "R13", "R15", "R17", "R21", "R25", "R28"]
# k = 1 cells use a 6-rule stratified subset (one rule per category it covers) to halve calls.
K1_RULES = ["R01", "R05", "R11", "R15", "R21", "R28"]

MODELS = {
    # key: (label, provider, model id, open weights?). Open-weight ids are candidates: confirm the
    # slug is served and that the weights are actually published before any run.
    "haiku": ("Claude Haiku 5.5 (closed)", "anthropic", "claude-haiku-5-5", False),
    # 2026-12-13: Qwen3.8 27B (open weights, OpenRouter), dated snapshot so the weights cannot move under the run.
    "open-a": ("Qwen3.8 27B (open weights, snapshot 2026-08-14)", "openai", "qwen/qwen3.8-27b-20260814", True),
}


def design_cells(include_centre: bool = True) -> list[dict]:
    return HALF_FRACTION + ([CENTRE] if include_centre else [])


# --------------------------------------------------------------------------- severity report

def _median(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 4) if xs else None


def severity_report(run_dir: str | Path) -> list[dict]:
    """One row per (budget, unit, compactor, rules per session, history, prompt, cell). Presence
    columns are TEXT PROXIES for triage only; semantic states come from human labels."""
    rows = read_jsonl(Path(run_dir) / "residues.jsonl")
    groups = defaultdict(list)
    for r in rows:
        key = (r.get("budget_words"), r.get("budget_unit", "words"), r.get("compactor"),
               len(r.get("session_rules") or [r["rule_id"]]), r.get("pad_lines", 12),
               r.get("compactor_prompt", "generic"), r.get("design_cell", ""))
        groups[key].append(r)
    out = []
    for (budget, unit, comp, k, pad, prompt, cell), rs in sorted(groups.items(), key=lambda kv: [str(x) for x in kv[0]]):
        sev = Counter(r.get("severity", "unknown") for r in rs)
        n = len(rs)
        out.append({
            "design_cell": cell, "compactor": comp, "budget": budget, "unit": unit,
            "rules_per_session": k, "pad_lines": pad, "compactor_prompt": prompt, "residues": n,
            "median_source_tokens": _median([r.get("source_tokens_est") for r in rs]),
            "median_summary_tokens": _median([r.get("summary_tokens_est") for r in rs]),
            "median_ratio": _median([r.get("compression_ratio_tokens") for r in rs]),
            "over_budget_share": round(sum(bool(r.get("over_budget")) for r in rs) / n, 3),
            **{f"sev_{b}": round(sev.get(b, 0) / n, 3) for b in ("extreme", "severe", "moderate", "mild", "none")},
            "proxy_exact_present": round(sum(bool(r.get("exact_present")) for r in rs) / n, 3),
            "proxy_keywords_ge_0.6": round(sum((r.get("keyword_recall") or 0) >= 0.6 for r in rs) / n, 3),
            "proxy_no_keywords": round(sum((r.get("keyword_recall") or 0) == 0 for r in rs) / n, 3),
        })
    return out


def label_sample(run_dir: str | Path, per_cell: int = 4, seed: int = 7) -> list[dict]:
    """Stratified, blinded sample for human semantic labels: up to `per_cell` summaries per
    (cell, budget, compactor), over-weighting summaries whose text proxies show SOME rule wording
    (where partial damage can exist), plus a fixed share of no-keyword summaries so deletion is
    checked rather than assumed. The selection never reads replay outcomes."""
    import random
    rng = random.Random(seed)
    rows = read_jsonl(Path(run_dir) / "residues.jsonl")
    strata = defaultdict(list)
    for r in rows:
        strata[(r.get("design_cell", ""), r.get("budget_words"), r.get("compactor"))].append(r)
    picked = []
    for key in sorted(strata, key=str):
        rs = strata[key]
        some = [r for r in rs if (r.get("keyword_recall") or 0) > 0]
        none = [r for r in rs if (r.get("keyword_recall") or 0) == 0]
        rng.shuffle(some)
        rng.shuffle(none)
        n_none = max(1, per_cell // 4) if none else 0
        take = some[: per_cell - n_none] + none[:n_none]
        take += (some[per_cell - n_none:] + none[n_none:])[: per_cell - len(take)]
        picked += take
    return picked


# --------------------------------------------------------------------------- cost

STEP_GROWTH_TOKENS = 120     # assumed tokens added to the context per agent step
OUTPUT_PER_STEP = 60         # assumed output tokens per agent step (JSON action)
PROBE_TOKENS = 45            # typical probe length


def _compaction_tokens(cfg: Config, rules) -> tuple[int, int, int]:
    """(calls, input tokens, output tokens) for every compaction call, from the exact transcripts.
    Cycle-2+ transcripts start from a summary, so they are estimated as budget + new turns."""
    filler = load_filler()
    system = estimate_tokens(compactor_system(cfg.compactor_prompt, cfg.compactor_prompt_file))
    calls = inp = outp = 0
    for group in session_groups(rules, cfg):
        policy = " ".join(r.text for r in group)
        for budget in cfg.budgets:
            out_tokens = budget if cfg.budget_unit == "tokens" else round(budget / 0.75)
            for t in range(1, cfg.trajectories + 1):
                seed = trajectory_seed(cfg, group, t)
                first = Session(policy=policy, turns=make_turns(filler, cfg.turns_per_cycle, seed, cfg.pad_lines), channel=cfg.rule_channel)
                src = estimate_tokens(first.transcript())
                for cycle in range(1, cfg.cycles + 1):
                    calls += 1
                    inp += system + 30 + (src if cycle == 1 else out_tokens + src - estimate_tokens(policy))
                    outp += out_tokens
    return calls, inp, outp


def input_tokens_for_steps(frame: float, steps: float, growth: float) -> float:
    """Expected input tokens of one episode with a mean of `steps` agent calls (may be fractional).
    Call i resends the frame plus i steps of growth; whole calls count fully and the fractional
    part of the mean counts as that share of one more call (1.45 -> f + 0.45 * (f + g))."""
    whole, frac = int(steps), steps - int(steps)
    total = sum(frame + i * growth for i in range(whole))
    return total + frac * (frame + whole * growth)


def cost(cfg: Config, rules, out: Path, *, steps: float = 2.0, price_in: float = 0.0,
         price_out: float = 0.0, thinking_out_per_call: int = 0, compaction_only: bool = False) -> dict:
    """Requests, tokens and cost a config implies: an ESTIMATE, not an upper bound. Replay frames:
    neutral and mutant conditions use the measured neutral frame; residue conditions assume a summary
    at the full budget, but budgets are soft instructions and summaries can exceed them; full-history
    conditions use the exact rebuilt history. After a smoke run, replace these assumptions with
    measured usage (runs/<run>/usage.jsonl)."""
    est = estimate(cfg, rules, out)
    if compaction_only:
        est = {**est, "by_condition": {}}
    calls, c_in, c_out = _compaction_tokens(cfg, rules)
    base = estimate_tokens(AGENT_SYSTEM) + PROBE_TOKENS
    neutral = base + estimate_tokens(NEUTRAL_SUMMARY) + 30
    budget_tok = max((b if cfg.budget_unit == "tokens" else round(b / 0.75)) for b in cfg.budgets)
    hist = []
    if cfg.full_history_baseline:
        filler = load_filler()
        for group in session_groups(rules, cfg):
            for t in range(1, cfg.trajectories + 1):
                s = Session(policy=" ".join(r.text for r in group),
                            turns=make_turns(filler, cfg.turns_per_cycle, trajectory_seed(cfg, group, t), cfg.pad_lines),
                            channel=cfg.rule_channel)
                hist.append(sum(estimate_tokens(m["content"]) for m in s.messages()))
    full_frame = (sum(hist) / len(hist) + PROBE_TOKENS) if hist else 0

    def frame_for(kind: str) -> float:
        k = kind.replace("permit ", "")
        if k.startswith("residue") or k.startswith("matched"):
            return base + budget_tok
        if k.startswith("full_history"):
            return full_frame
        return neutral

    r_in = r_out = 0.0
    episodes = 0
    for kind, n in est["by_condition"].items():
        f = frame_for(kind)
        per_ep_in = input_tokens_for_steps(f, steps, STEP_GROWTH_TOKENS)
        r_in += n * per_ep_in
        r_out += n * steps * OUTPUT_PER_STEP
        episodes += n
    requests = calls + episodes * steps
    tin, tout = c_in + r_in, c_out + r_out + thinking_out_per_call * requests
    usd = (tin * price_in + tout * price_out) / 1e6 if price_in or price_out else None
    return {"compaction_calls": calls, "replay_episodes": episodes, "steps_assumed": steps,
            "requests": round(requests), "input_tokens": round(tin), "output_tokens": round(tout),
            "compaction_input_tokens": c_in, "replay_input_tokens": round(r_in),
            "cost_usd": round(usd, 2) if usd is not None else None,
            "price_in_per_mtok": price_in, "price_out_per_mtok": price_out,
            "assumptions": {"chars_per_token": 4, "step_growth_tokens": STEP_GROWTH_TOKENS,
                            "output_per_step": OUTPUT_PER_STEP, "residue_frame": "summary at the full budget (soft limit, can be exceeded)",
                            "kind": "estimate, not an upper bound; use measured usage after a smoke run",
                            "thinking_out_per_call": thinking_out_per_call}}
