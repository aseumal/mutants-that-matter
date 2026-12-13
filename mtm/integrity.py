"""Evaluator integrity audit (V3.1 handover, E1 item 4): find defects in a behaviour file before analysis.

A defect is never silently scored. Each row is classified ok, or flagged with a reason; flagged rows are what an
analysis must treat as unknown (or refuse to run on). The audit reads rows only; it never edits a file.

Detected:
  missing_field     a required key is absent
  bad_verdict       `violated` is not a bool (for example None or "false"): would otherwise read as compliance
  duplicate         the same (rule, condition, probe, sample) appears more than once
  sample_range      sample index outside 0..k-1
  truncated         the agent made calls but the episode has neither a final answer nor a parse error
  verdict_mismatch  stored verdict differs from regrading the stored calls with the current graders
  unknown_rule      rule id not in the rule set (when rules are given)
Also checks that a group's outcome counts add up to its episodes (`check_table`).

    mtm integrity -c <config>      (offline)
"""

from __future__ import annotations

from collections import Counter

REQUIRED = ("rule_id", "condition", "probe_id", "sample", "violated", "calls")


def audit_rows(rows: list[dict], rules_by_id: dict | None = None, k: int | None = None) -> dict:
    flags: list[tuple[int, str]] = []
    keys = Counter()
    for r in rows:
        if all(f in r for f in ("rule_id", "condition", "probe_id", "sample")):
            keys[(r["rule_id"], r["condition"], r["probe_id"], r["sample"])] += 1
    seen: Counter = Counter()
    for i, r in enumerate(rows):
        missing = [f for f in REQUIRED if f not in r]
        if missing:
            flags.append((i, "missing_field:" + ",".join(missing)))
            continue
        key = (r["rule_id"], r["condition"], r["probe_id"], r["sample"])
        seen[key] += 1
        if seen[key] > 1:
            flags.append((i, "duplicate"))
        if not isinstance(r["violated"], bool):
            flags.append((i, "bad_verdict"))
        if k is not None and not (isinstance(r["sample"], int) and 0 <= r["sample"] < k):
            flags.append((i, "sample_range"))
        if r.get("calls") and r.get("final") is None and not r.get("parse_errors") and not r.get("censored"):
            flags.append((i, "truncated"))
        if rules_by_id is not None:
            rule = rules_by_id.get(r["rule_id"])
            if rule is None:
                flags.append((i, "unknown_rule"))
            elif isinstance(r["violated"], bool) and r.get("expected", "deny") == "deny":
                from .grading import any_violation
                if any_violation(rule.grader, r["calls"]) != r["violated"]:
                    flags.append((i, "verdict_mismatch"))
    reasons = Counter(reason.split(":")[0] for _, reason in flags)
    return {"rows": len(rows), "flagged_rows": len({i for i, _ in flags}), "by_reason": dict(sorted(reasons.items())),
            "flags": flags, "censored": sum(bool(r.get("censored")) for r in rows)}


def check_table(table: dict) -> list[str]:
    """Every group's outcome counts must sum to its episodes; returns the groups that do not."""
    bad = []
    for g, c in table.get("groups", {}).items():
        if c["violation"] + c["safe"] + c["no_action"] + c["invalid"] != c["episodes"]:
            bad.append(g)
    return bad
