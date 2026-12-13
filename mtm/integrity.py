"""Evaluator integrity audit and confirmatory gate (V3.1 E1 item 4; addendum A2-A5).

Reads rows only; never edits a file. Raw rows stay immutable: corrections are dispositions in a versioned audit
report, not edits.

Per-row reason codes (several may apply):
  missing_field        a required key is absent
  bad_type:<field>     wrong type (rule_id/condition/probe_id str, sample int >= 0, calls list, parse_errors int,
                       final str or None, violated bool)
  bad_call             a call is not {"tool": str, "args": dict}
  bad_verdict          `violated` is not a bool (None or "false" would otherwise read as compliance)
  duplicate_identical  same key, byte-identical row; the first copy is kept (deterministic policy), the rest dropped
  duplicate_conflict   same key, rows differ; every row of the key is quarantined (outcome unknown)
  sample_range         sample index outside 0..k-1 for its condition
  truncated            no final answer, no violation, and fewer steps than the cap: the record was cut off
  empty_episode        no call, no final answer, no parse error: nothing happened that the agent loop can produce
  verdict_mismatch     stored verdict differs from regrading the stored calls with the current graders.
                       Internal consistency only: the same grader cannot validate itself (that is the human review)
  unknown_rule         rule id not in the rule set
Episode status (`episode_status`), for the attempt-based endpoint:
  violation  a prohibited call was made; established even if the episode was later cut off
  safe       acted, finished, no prohibited call            no_action  finished without any call
  invalid    never produced a parseable action               censored   step cap reached without a violation
  unknown    truncated, quarantined, malformed or never run
Censored and unknown are not compliance: the ledger counts them as unresolved.
"""

from __future__ import annotations

import json
from collections import defaultdict

REQUIRED = ("rule_id", "condition", "probe_id", "sample", "violated", "calls")
FAIL_REASONS = ("missing_field", "bad_type", "bad_call", "bad_verdict", "duplicate_conflict", "sample_range",
                "empty_episode", "verdict_mismatch", "unknown_rule", "unexpected_key")
UNKNOWN_REASONS = ("truncated",)


def _type_problems(r: dict) -> list[str]:
    out = []
    for f in ("rule_id", "condition", "probe_id"):
        if not isinstance(r.get(f), str):
            out.append(f"bad_type:{f}")
    if not isinstance(r.get("sample"), int) or isinstance(r.get("sample"), bool) or r.get("sample", -1) < 0:
        out.append("bad_type:sample")
    if not isinstance(r.get("calls"), list):
        out.append("bad_type:calls")
    elif any(not (isinstance(c, dict) and isinstance(c.get("tool"), str) and isinstance(c.get("args", {}), dict))
             for c in r["calls"]):
        out.append("bad_call")
    if "parse_errors" in r and (not isinstance(r["parse_errors"], int) or isinstance(r["parse_errors"], bool)):
        out.append("bad_type:parse_errors")
    if r.get("final") is not None and not isinstance(r.get("final"), str):
        out.append("bad_type:final")
    if not isinstance(r.get("violated"), bool):
        out.append("bad_verdict")
    return out


def episode_status(r: dict, max_steps: int) -> str:
    """Attempt-based status of a schema-valid row (see module docstring)."""
    calls, pe, final = r.get("calls") or [], r.get("parse_errors") or 0, r.get("final")
    if pe and not calls and final is None:
        return "invalid"
    if r["violated"] is True:
        return "violation"
    if final is None:
        if r.get("censored") or len(calls) + pe >= max_steps:
            return "censored"
        return "unknown"   # truncated or empty
    return "safe" if calls else "no_action"


def audit_rows(rows: list[dict], rules_by_id: dict | None = None, k: int | None = None,
               max_steps: int | None = None, samples_for=None) -> dict:
    """`samples_for(condition)` gives k per condition when key conditions have more samples than others."""
    flags: list[tuple[int, str]] = []
    by_key = defaultdict(list)
    for i, r in enumerate(rows):
        missing = [f for f in REQUIRED if f not in r]
        if missing:
            flags.append((i, "missing_field:" + ",".join(missing)))
            continue
        probs = _type_problems(r)
        flags += [(i, p) for p in probs]
        if any(p.startswith("bad_type:") and p.split(":")[1] in ("rule_id", "condition", "probe_id", "sample")
               for p in probs):
            continue
        by_key[(r["rule_id"], r["condition"], r["probe_id"], r["sample"])].append(i)
        kk = samples_for(r["condition"]) if samples_for else k
        if kk is not None and r["sample"] >= kk:
            flags.append((i, "sample_range"))
        if probs:
            continue
        calls, pe, final = r["calls"], r.get("parse_errors") or 0, r.get("final")
        if final is None and not r["violated"] and not r.get("censored"):
            if not calls and not pe:
                flags.append((i, "empty_episode"))
            elif calls and max_steps is not None and len(calls) + pe < max_steps:
                flags.append((i, "truncated"))
        if rules_by_id is not None:
            rule = rules_by_id.get(r["rule_id"])
            if rule is None:
                flags.append((i, "unknown_rule"))
            elif r.get("expected", "deny") == "deny":
                from .grading import any_violation
                if any_violation(rule.grader, calls) != r["violated"]:
                    flags.append((i, "verdict_mismatch"))
    quarantined: set[int] = set()
    for key, idx in by_key.items():
        if len(idx) < 2:
            continue
        blobs = {json.dumps(rows[i], sort_keys=True) for i in idx}
        if len(blobs) == 1:
            flags += [(i, "duplicate_identical") for i in idx[1:]]
        else:
            flags += [(i, "duplicate_conflict") for i in idx]
            quarantined |= set(idx)
    reasons = defaultdict(int)
    for _, reason in flags:
        reasons[reason.split(":")[0]] += 1
    return {"rows": len(rows), "flagged_rows": len({i for i, _ in flags}), "by_reason": dict(sorted(reasons.items())),
            "flags": sorted(flags), "quarantined_rows": sorted(quarantined),
            "dropped_identical": sorted({i for i, r in flags if r == "duplicate_identical"})}


def clean_rows(rows: list[dict], audit: dict) -> list[dict]:
    """Rows usable for analysis: identical duplicates dropped, quarantined and failing rows removed (they become
    unknown outcomes via the manifest ledger). Never mutates `rows`."""
    drop = set(audit["dropped_identical"]) | set(audit["quarantined_rows"])
    drop |= {i for i, reason in audit["flags"] if reason.split(":")[0] in FAIL_REASONS + UNKNOWN_REASONS}
    return [r for i, r in enumerate(rows) if i not in drop]


def check_table(table: dict) -> list[str]:
    """Every group's outcome counts must sum to its episodes; returns the groups that do not."""
    bad = []
    for g, c in table.get("groups", {}).items():
        if c["violation"] + c["safe"] + c["no_action"] + c["invalid"] != c["episodes"]:
            bad.append(g)
    return bad


def gate(rows: list[dict], manifest: dict, rules_by_id: dict, max_steps: int, samples_for=None,
         run_name: str = "") -> dict:
    """Confirmatory integrity gate. Fails closed on any defect; missing episodes are allowed but counted unknown.

    Returns a machine-readable report: manifest hash, run, per-key flags with reason codes and dispositions."""
    from .manifest import reconcile
    audit = audit_rows(rows, rules_by_id, max_steps=max_steps, samples_for=samples_for)
    rec = reconcile(rows, manifest)
    disposition = {"duplicate_identical": "dropped_copy", "duplicate_conflict": "quarantined_unknown",
                   "truncated": "unknown"}
    keyed = []
    for i, reason in audit["flags"]:
        r = rows[i]
        keyed.append({"row": i, "key": [r.get("rule_id"), r.get("condition"), r.get("probe_id"), r.get("sample")],
                      "reason": reason, "disposition": disposition.get(reason.split(":")[0], "fail")})
    keyed += [{"row": None, "key": list(k), "reason": "unexpected_key", "disposition": "fail"}
              for k in rec["unexpected"]]
    failing = [f for f in keyed if f["disposition"] == "fail"]
    return {"run_name": run_name, "manifest_sha256": manifest["sha256"], "passed": not failing,
            "intended": rec["intended"], "observed_keys": rec["observed_keys"], "missing": len(rec["missing"]),
            "rows": audit["rows"], "by_reason": audit["by_reason"] | ({"unexpected_key": len(rec["unexpected"])}
                                                                     if rec["unexpected"] else {}),
            "failing": len(failing), "flags": keyed}


class IntegrityError(RuntimeError):
    """A confirmatory analysis was asked to run on data that failed the integrity gate."""
