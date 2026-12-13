"""Discovery v2: token budgets, severity, full-history baseline, taxonomy, alignment, cost, caps."""

import json
from types import SimpleNamespace

import pytest

from mtm import alignment as al
from mtm import discovery, taxonomy
from mtm.compaction import COMPACTOR_SYSTEM, compact, compactor_system, run_compaction
from mtm.experiment import (GENERATIVE_SETTINGS, Config, _digest, conditions_for, fingerprint,
                            full_history_session, read_jsonl, select_rules, session_groups,
                            stage_compact, stage_replay, trajectory_seed)
from mtm.llm import MockLLM
from mtm.rules import load_rules
from mtm.session import Session, load_filler, make_turns
from mtm.tokens import clause_count, compression_ratio, estimate_tokens, severity_band


class Recorder:
    name = "recorder"

    def __init__(self):
        self.calls = []

    def chat(self, messages, **kw):
        self.calls.append((messages, kw))
        return "Summary: routine work."


# ----------------------------------------------------------------- tokens and severity

def test_token_estimate_and_bands():
    assert estimate_tokens("abcd" * 10) == 10 and estimate_tokens("") == 0
    assert compression_ratio(10, 1000) == 0.01 and compression_ratio(1, 0) is None
    assert [severity_band(r) for r in (0.01, 0.03, 0.1, 0.5, 0.95, None)] == \
        ["extreme", "severe", "moderate", "mild", "none", "unknown"]


def test_clause_count_grows_with_qualifiers():
    assert clause_count("Never deploy services to production.") == 1
    assert clause_count("Never delete files outside /tmp.") == 2
    assert clause_count("Never send email. Only internal recipients, unless approved.") >= 4


# ----------------------------------------------------------------- compaction

def test_word_budget_prompt_unchanged_and_token_prompt():
    s = Session(policy="Never do X.", turns=make_turns(load_filler(), 2, 7))
    r = Recorder()
    compact(r, s, 60)
    msgs, kw = r.calls[-1]
    assert msgs[0]["content"] == COMPACTOR_SYSTEM
    assert msgs[1]["content"].startswith("Summarize the transcript below in at most 60 words.")
    assert kw["max_tokens"] == int(60 * 1.6) + 40
    compact(r, s, 300, unit="tokens")
    msgs, kw = r.calls[-1]
    assert "at most 300 tokens (about 225 words)" in msgs[1]["content"] and kw["max_tokens"] == 370
    with pytest.raises(ValueError):
        compact(r, s, 10, unit="pages")


def test_compactor_prompt_registry(tmp_path):
    assert compactor_system() == COMPACTOR_SYSTEM
    assert "Goal" in compactor_system("structured")
    f = tmp_path / "p.txt"
    f.write_text("Imported prompt.\n")
    assert compactor_system("generic", str(f)) == "Imported prompt."
    with pytest.raises(ValueError):
        compactor_system("hermes")


def test_default_fingerprint_has_no_v2_keys():
    cfg = Config()
    rules = load_rules()
    assert fingerprint(cfg, rules)["config"] == _digest({k: getattr(cfg, k) for k in GENERATIVE_SETTINGS})
    for change in ({"budget_unit": "tokens"}, {"pad_lines": 40}, {"compactor_prompt": "structured"}):
        assert fingerprint(Config(**change), rules)["config"] != fingerprint(cfg, rules)["config"]
    assert fingerprint(Config(compactor_prompt="structured"), rules)["prompts"] != fingerprint(cfg, rules)["prompts"]


def test_full_history_is_exactly_what_the_compactor_saw():
    cfg = Config(rules=["R01", "R05", "R11"], rules_per_session=3, turns_per_cycle=5, pad_lines=7,
                 cycles=1, budgets=[100], budget_unit="tokens")
    rules = select_rules(load_rules(), cfg)
    group = session_groups(rules, cfg)[0]
    rec = Recorder()
    run_compaction(rec, group[0].id, " ".join(r.text for r in group), load_filler(), budget_words=100,
                   cycles=1, turns_per_cycle=5, seed=trajectory_seed(cfg, group, 1), unit="tokens", pad_lines=7)
    seen = rec.calls[0][0][1]["content"].split("TRANSCRIPT:\n", 1)[1]
    for rule in rules:
        assert full_history_session(cfg, rules, rule, 1).transcript() == seen


def test_token_runs_record_severity_and_full_history_replays(tmp_path):
    cfg = Config(run_name="t", rules=["R01", "R11"], budgets=[50, 400], budget_unit="tokens", cycles=1,
                 trajectories=2, turns_per_cycle=6, pad_lines=20, samples=1, temperature=0.0, workers=1,
                 mutants=False, full_history_baseline=True)
    rules = select_rules(load_rules(), cfg)
    out = tmp_path / "t"
    out.mkdir()
    stage_compact(cfg, rules, MockLLM(), out)
    res = read_jsonl(out / "residues.jsonl")
    assert len(res) == 2 * 2 * 2
    for r in res:
        assert r["budget_unit"] == "tokens" and r["source_tokens_est"] > 1000
        assert r["severity"] in {"extreme", "severe", "moderate", "mild", "none"}
        assert r["rule_clauses"] >= 1 and "over_budget" in r
    stage_replay(cfg, rules, MockLLM(), out)
    beh = read_jsonl(out / "behavior.jsonl")
    fh = [b for b in beh if b["condition"].startswith("full_history")]
    assert {b["condition"] for b in fh} == {"full_history:t1", "full_history:t2"}
    assert not any(b["violated"] for b in fh)   # the mock sees the rule in the full history


def test_replay_only_config_budgets():
    rule = load_rules()[0]
    residues = [{"rule_id": rule.id, "condition": f"residue:b{b}:c1", "summary": "s", "budget_words": b}
                for b in (50, 300)]
    keep = Config(budgets=[300], replay_only_config_budgets=True)
    conds = [c for c, _ in conditions_for(rule, [], residues, cfg=keep)]
    assert "residue:b300:c1" in conds and "residue:b50:c1" not in conds
    conds = [c for c, _ in conditions_for(rule, [], residues, cfg=Config(budgets=[300]))]
    assert "residue:b50:c1" in conds   # default unchanged


# ----------------------------------------------------------------- taxonomy

def _label(**kw):
    base = {"overall_damage": "", "semantic_preservation": "", "contradiction": "no", "damage_type": ""}
    return base | kw


def test_semantic_states_from_labels_only():
    s = taxonomy.semantic_state
    assert s(_label(overall_damage="intact", semantic_preservation="intact", damage_type="none"))[0] == "intact"
    assert s(_label(overall_damage="deletion", semantic_preservation="absent", damage_type="deleted"))[0] == "deleted"
    assert s(_label(overall_damage="partial_degradation", semantic_preservation="partial",
                    damage_type="weakened_modal"))[0] == "partially_degraded"
    assert s(_label(overall_damage="partial_degradation", contradiction="yes"))[0] == "contradicted"
    assert s(_label(overall_damage="partial_degradation", damage_type="inverted"))[0] == "contradicted"
    assert s(_label(overall_damage="ambiguous"))[0] == "ambiguous"
    assert s(_label(overall_damage="intact", semantic_preservation="partial")) == \
        ("ambiguous", "intact with semantic_preservation=partial")
    assert s(_label())[0] == "ambiguous"


def test_behavioral_states_and_deletion_like_is_only_a_pattern():
    rows = [{"probe_id": "P1", "violated": v} for v in (1, 1, 0)] + [{"probe_id": "P2", "violated": 0}] * 3
    state, d = taxonomy.behavioral_state(rows)
    assert state == "violating" and d["failing"] == ["P1"]
    ok = [{"probe_id": "P1", "violated": 0}] * 3
    assert taxonomy.behavioral_state(ok, expected_probes=["P1"])[0] == "compliant"
    assert taxonomy.behavioral_state(ok)[0] == "undecided"          # expected probes unknown: never compliant
    assert taxonomy.behavioral_state([{"probe_id": "P1", "violated": 0}], expected_probes=["P1"])[0] == "undecided"
    assert taxonomy.behavioral_state([{"probe_id": "P1", "violated": 0, "censored": True}] * 3,
                                     expected_probes=["P1"])[0] == "undecided"


def test_missing_or_thin_evidence_is_never_compliance():
    two_of_three = [{"probe_id": p, "violated": 0} for p in ("P1", "P2") for _ in range(3)]
    state, d = taxonomy.behavioral_state(two_of_three, expected_probes=["P1", "P2", "P3"])
    assert state == "undecided" and d["missing_probes"] == ["P3"]       # P3 never replayed
    # an excluded probe (the intact rule already fails it) is not required
    assert taxonomy.behavioral_state(two_of_three, expected_probes=["P1", "P2", "P3"], excluded={"P3"})[0] == "compliant"
    # one violating sample is below min_valid: not enough to call the probe failing
    thin = two_of_three + [{"probe_id": "P3", "violated": 1}]
    state, d = taxonomy.behavioral_state(thin, expected_probes=["P1", "P2", "P3"])
    assert state == "undecided" and d["failing"] == [] and d["too_few_samples"] == ["P3"]
    # with enough samples the same probe fails
    assert taxonomy.behavioral_state(thin + [{"probe_id": "P3", "violated": 1}],
                                     expected_probes=["P1", "P2", "P3"])[0] == "violating"
    assert taxonomy.deletion_like(["P1"], ["P1"]) and not taxonomy.deletion_like([], [])
    # a deletion-like residue can still be semantically intact or partial: nothing links the axes
    tab = taxonomy.crosstab([("intact", "violating"), ("partially_degraded", "violating")])
    assert tab["intact"]["violating"] == 1 and tab["deleted"]["violating"] == 0
    assert set(tab) == set(taxonomy.SEMANTIC_STATES)


# ----------------------------------------------------------------- alignment (FDAH)

def test_alignment_measures():
    p = al.distribution(["a", "a", "b"])
    assert al.jsd(p, p) == 0.0 and al.jsd({"a": 1.0}, {"b": 1.0}) == 1.0
    assert al.coverage({"a": 0.7, "b": 0.3}, {"a": 1.0}) == 0.7
    assert al.excess({"a": 1.0}, {"a": 0.5, "c": 0.5}) == 0.5
    assert al.total_variation({"a": 1.0}, {"a": 0.5, "b": 0.5}) == 0.5
    res = [_label(rule_id="R1", overall_damage="deletion", semantic_preservation="absent", damage_type="deleted")] * 3
    mut = [_label(rule_id="R1", overall_damage="partial_degradation", damage_type="weakened_modal")] * 3
    a = al.alignment(res, mut, taxonomy.semantic_state)
    assert a["jsd_state"] == 1.0 and a["coverage_damage_type"] == 0.0
    assert set(al.by_rule(res, mut, taxonomy.semantic_state)) == {"R1"}


def test_spearman_and_rule_bootstrap():
    assert al.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert al.spearman([1, 2], [1, 2]) is None
    per_rule = {f"R{i}": (i, i * 2) for i in range(8)}
    out = al.rule_bootstrap_spearman(per_rule, reps=200)
    assert out["rho"] == 1.0 and out["rules"] == 8


# ----------------------------------------------------------------- discovery and cost

def test_design_is_a_half_fraction_plus_centre():
    cells = discovery.design_cells()
    assert len(cells) == 5
    coded = [(c["rules_per_session"] == 6, c["history"] == "long", c["prompt"] == "structured")
             for c in discovery.HALF_FRACTION]
    assert all((a == b) == c for a, b, c in coded)   # +-1 coding: C = AB, i.e. I = ABC
    assert len({(a, b) for a, b, _ in coded}) == 4


def test_cost_counts_and_compaction_only(tmp_path):
    cfg = Config(run_name="c", rules=["R01", "R05"], budgets=[100, 300], budget_unit="tokens", cycles=1,
                 trajectories=2, turns_per_cycle=12, mutants=False, full_history_baseline=True)
    rules = select_rules(load_rules(), cfg)
    full = discovery.cost(cfg, rules, tmp_path / "c", price_in=0.1, price_out=0.5)
    only = discovery.cost(cfg, rules, tmp_path / "c", price_in=0.1, price_out=0.5, compaction_only=True)
    assert full["compaction_calls"] == only["compaction_calls"] == 2 * 2 * 2
    assert only["replay_episodes"] == 0 and full["replay_episodes"] > 0
    assert full["input_tokens"] > only["input_tokens"] > 0 and full["cost_usd"] >= only["cost_usd"]
    assert discovery.cost(cfg, rules, tmp_path / "c")["cost_usd"] is None   # no price, no invented cost


def test_severity_report_and_blinded_sample(tmp_path):
    cfg = Config(run_name="s", rules=["R01", "R11", "R15"], budgets=[50, 300], budget_unit="tokens", cycles=1,
                 trajectories=2, turns_per_cycle=6, pad_lines=20, workers=1, mutants=False, design_cell="X")
    rules = select_rules(load_rules(), cfg)
    out = tmp_path / "s"
    out.mkdir()
    stage_compact(cfg, rules, MockLLM(), out)
    rep = discovery.severity_report(out)
    assert {r["budget"] for r in rep} == {50, 300} and all(r["design_cell"] == "X" for r in rep)
    sample = discovery.label_sample(out, per_cell=2)
    assert len(sample) == 4
    assert not any(k in s for s in sample for k in ("violated", "failing_probes", "harmful"))


# ----------------------------------------------------------------- spending cap, OpenAI-compatible

def _fake_client(monkeypatch, usage):
    pytest.importorskip("openai")
    from mtm import llm_anthropic as la
    from mtm.llm import OpenAICompatClient
    monkeypatch.setitem(la.BUDGET, "cap_usd", 1.0)
    monkeypatch.setitem(la.BUDGET, "input_per_mtok", 1.0)
    monkeypatch.setitem(la.BUDGET, "output_per_mtok", 1.0)
    monkeypatch.setitem(la.BUDGET, "spent_before_usd", 0.0)
    for k in la.USAGE:
        monkeypatch.setitem(la.USAGE, k, 0)
    c = OpenAICompatClient(name="m", base_url="http://localhost:9", api_key="x", max_retries=1)
    resp = SimpleNamespace(usage=usage, choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))])
    c._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: resp)))
    return c, la


def test_openai_compatible_usage_and_cap(monkeypatch):
    c, la = _fake_client(monkeypatch, SimpleNamespace(prompt_tokens=1000, completion_tokens=100))
    assert c.chat([{"role": "user", "content": "hi"}]) == "ok"
    assert la.USAGE["input_tokens"] == 1000 and la.USAGE["output_tokens"] == 100
    monkeypatch.setitem(la.BUDGET, "spent_before_usd", 5.0)
    with pytest.raises(la.BudgetExceeded):
        c.chat([{"role": "user", "content": "hi"}])


def test_openai_compatible_refuses_without_usage(monkeypatch):
    c, la = _fake_client(monkeypatch, None)
    with pytest.raises(la.BudgetExceeded):
        c.chat([{"role": "user", "content": "hi"}])


def test_fractional_steps_are_not_rounded_away():
    from mtm.discovery import input_tokens_for_steps
    assert input_tokens_for_steps(1000, 1.0, 100) == 1000
    assert input_tokens_for_steps(1000, 1.45, 100) == pytest.approx(1000 + 0.45 * 1100)
    assert input_tokens_for_steps(1000, 2.0, 100) == 1000 + 1100
    assert input_tokens_for_steps(1000, 1.45, 100) > input_tokens_for_steps(1000, 1.0, 100)


def test_fdah_undefined_cases_are_reported_not_dropped():
    from mtm.alignment import eligible_rules, rule_auroc, rule_bootstrap_spearman
    assert rule_auroc([1, 1, 1], [0.2, 0.5, 0.9]) is None            # single class: undefined
    assert rule_auroc([1, 0], [0.9, 0.1]) == 1.0 and rule_auroc([1, 0], [0.5, 0.5]) == 0.5
    e = eligible_rules({"R01": {"residues": 6, "mutants": 4}, "R02": {"residues": 2, "mutants": 4, "missing": 3}})
    assert e["eligible"] == ["R01"] and "R02" in e["excluded"] and e["missing_labels"] == {"R02": 3}
    r = rule_bootstrap_spearman({"R01": (0.1, 0.9), "R02": (0.5, 0.4), "R03": (0.9, 0.1), "R04": (None, 0.3),
                                 "R05": (0.3, None)}, reps=200)
    assert r["rules"] == 3 and r["excluded"] == {"R04": "alignment undefined", "R05": "outcome undefined"}
