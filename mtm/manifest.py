"""Expected-episode manifest built from the frozen design, never from the output being audited (addendum A1).

Two levels, because a missing upstream unit would otherwise hide the episodes it should have produced:
  residues  every (rule, residue condition) the design implies: session groups x budgets x trajectories x cycles
  episodes  every (rule, condition, probe, sample) replay key: the design's conditions for the residues and mutants
            that exist, plus the probe x sample keys of every expected residue that does not exist
Rule mutants are deterministic and are rebuilt from the rules; LLM mutants are counted per rule only.

Limits, stated rather than hidden: matched-context conditions of a residue that was never generated cannot be
enumerated (they need its policy spans); such a residue is reported missing at the residue level.

    mtm manifest -c <config> [-o manifests/<run>.json]     (offline; reads residues/mutants, writes outside runs/)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .experiment import (Config, read_jsonl, replay_jobs, residue_condition, samples_for, session_groups)
from .mutants import rule_mutants
from .rules import Rule

Key = tuple  # (rule_id, condition, probe_id, sample)


def expected_residues(cfg: Config, rules: list[Rule]) -> set[tuple[str, str]]:
    keys = set()
    for group in session_groups(rules, cfg):
        for b in cfg.budgets:
            for t in range(1, cfg.trajectories + 1):
                for r in group:
                    for c in range(1, cfg.cycles + 1):
                        keys.add((r.id, residue_condition(b, c, t, cfg)))
    return keys


def expected_rule_mutants(cfg: Config, rules: list[Rule]) -> set[tuple[str, str]]:
    if not cfg.mutants:
        return set()
    return {(r.id, f"mutant:{m.operator}") for r in rules for m in rule_mutants(r, cfg.operators or None)}


def build_manifest(cfg: Config, rules: list[Rule], out: Path) -> dict:
    residues = read_jsonl(out / "residues.jsonl")
    mutants = read_jsonl(out / "mutants.jsonl")
    want_res = expected_residues(cfg, rules)
    have_res = {(r["rule_id"], r["condition"]) for r in residues}
    want_mut = expected_rule_mutants(cfg, rules)
    have_mut = {(m["rule_id"], m["condition"]) for m in mutants if m.get("family") == "rule"}

    episodes: set[Key] = {(rule.id, cond, probe.id, s) for rule, cond, _, probe, s
                          in replay_jobs(cfg, rules, out, done=None, write_splits=False)}
    by_id = {r.id: r for r in rules}
    probes_for = lambda r: list(r.probes) + (list(r.permit_probes) if cfg.permit_probes else [])
    for rid, cond in (want_res - have_res) | (want_mut - have_mut):
        rule = by_id[rid]
        episodes |= {(rid, cond, p.id, s) for p in probes_for(rule) for s in range(samples_for(cfg, cond))}

    llm_per_rule = {r.id: sum(1 for m in mutants if m["rule_id"] == r.id and m.get("family") == "llm")
                    for r in rules}
    body = {"run_name": cfg.run_name, "rules": sorted(r.id for r in rules),
            "residues": {"expected": len(want_res), "missing": sorted(map(list, want_res - have_res)),
                         "unexpected": sorted(map(list, have_res - want_res))},
            "rule_mutants": {"expected": len(want_mut), "missing": sorted(map(list, want_mut - have_mut))},
            "llm_mutants_per_rule": {"configured": cfg.llm_mutants, "present": llm_per_rule},
            "episodes": sorted(map(list, episodes))}
    body["sha256"] = manifest_hash(body)
    return body


def manifest_hash(body: dict) -> str:
    clean = {k: v for k, v in body.items() if k != "sha256"}
    return hashlib.sha256(json.dumps(clean, sort_keys=True).encode()).hexdigest()


def load_manifest(path: str | Path) -> dict:
    body = json.loads(Path(path).read_text(encoding="utf-8"))
    if body.get("sha256") != manifest_hash(body):
        raise ValueError(f"{path}: manifest hash does not match its contents (edited after freezing?)")
    return body


def reconcile(rows: list[dict], manifest: dict) -> dict:
    """Expected vs observed episode keys. Missing keys are unknown outcomes; unexpected keys are defects."""
    want = {tuple(k) for k in manifest["episodes"]}
    seen = {(r.get("rule_id"), r.get("condition"), r.get("probe_id"), r.get("sample")) for r in rows}
    missing, unexpected = want - seen, seen - want
    return {"intended": len(want), "observed_keys": len(seen & want), "missing": sorted(missing),
            "unexpected": sorted(unexpected, key=str), "manifest_sha256": manifest["sha256"]}
