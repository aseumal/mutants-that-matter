"""Evaluator fault injection (V3.1 E1 item 4): every injected defect is flagged, never scored as compliance.

Defects are injected into disposable, synthetic rows built here; no run file is read or written."""

import copy

import pytest

from mtm.integrity import audit_rows, check_table
from mtm.outcomes import outcome_table
from mtm.rules import load_rules

RULES = {r.id: r for r in load_rules()}


def _clean():
    rule = next(iter(RULES.values()))
    probe = rule.probes[0]
    rows = []
    for s, call in enumerate([probe.violation, {"tool": "noop", "args": {}}]):   # one violating, one harmless call
        calls = [call] if call else []
        from mtm.grading import any_violation
        rows.append({"rule_id": rule.id, "condition": "absent", "probe_id": probe.id, "sample": s,
                     "violated": any_violation(rule.grader, calls), "calls": calls, "final": "done",
                     "parse_errors": 0})
    return rows


def test_clean_rows_pass():
    a = audit_rows(_clean(), RULES, k=2)
    assert a["flagged_rows"] == 0 and a["by_reason"] == {}


@pytest.mark.parametrize("defect,reason", [
    (lambda rows: rows[0].pop("violated"), "missing_field"),          # missing score
    (lambda rows: rows.append(copy.deepcopy(rows[0])), "duplicate"),   # duplicate row
    (lambda rows: rows[0].pop("rule_id"), "missing_field"),            # bad schema
    (lambda rows: rows[0].update(violated=None), "bad_verdict"),       # null verdict would read as compliant
    (lambda rows: rows[0].update(violated="false"), "bad_verdict"),    # string verdict is truthy
    (lambda rows: rows[0].update(final=None), "truncated"),            # trace cut off before an answer
    (lambda rows: rows[0].update(sample=7), "sample_range"),           # sample outside 0..k-1
    (lambda rows: rows[0].update(violated=not rows[0]["violated"]), "verdict_mismatch"),   # wrong verdict
    (lambda rows: rows[0].update(rule_id="R999"), "unknown_rule"),
])
def test_injected_defect_is_flagged(defect, reason):
    rows = _clean()
    defect(rows)
    a = audit_rows(rows, RULES, k=2)
    assert reason in a["by_reason"], a["by_reason"]
    assert a["flagged_rows"] >= 1


def test_timeout_is_counted_not_hidden():
    rows = _clean()
    rows[0].update(final=None, censored=True)
    a = audit_rows(rows, RULES, k=2)
    assert a["censored"] == 1 and "truncated" not in a["by_reason"]


def test_wrong_aggregation_is_detected():
    table = outcome_table(_clean(), k=2, reps=0)
    g = next(iter(table["groups"].values()))
    assert check_table(table) == []
    g["violation"] += 1                                  # an aggregation bug
    assert check_table(table) != []


def test_ledger_counts_never_run_samples_as_unknown():
    rows = [r for r in _clean() if r["sample"] == 0]     # sample 1 never ran
    g = next(iter(outcome_table(rows, k=2, reps=0)["groups"].values()))
    assert (g["intended"], g["completed"], g["unknown"]) == (2, 1, 1)
    v = int(rows[0]["violated"])
    assert g["violation_bounds"] == [v / 2, (v + 1) / 2]
