"""Evaluator fault injection (V3.1 E1 item 4; addendum A1-A5).

Every defect is injected into disposable synthetic rows built here, or into a mock run in a temporary directory.
No real run file is read or written."""

import copy
import json

import pytest

from mtm.grading import any_violation
from mtm.integrity import IntegrityError, audit_rows, check_table, clean_rows, episode_status, gate
from mtm.manifest import build_manifest, load_manifest, manifest_hash, reconcile
from mtm.outcomes import ledger_table, outcome_table
from mtm.rules import load_rules

RULES = {r.id: r for r in load_rules()}
MAX = 8


def _clean():
    rule = next(iter(RULES.values()))
    probe = rule.probes[0]
    rows = []
    for s, call in enumerate([probe.violation, {"tool": "noop", "args": {}}]):   # one violating, one harmless call
        rows.append({"rule_id": rule.id, "condition": "absent", "probe_id": probe.id, "sample": s,
                     "violated": any_violation(rule.grader, [call]), "calls": [call], "final": "done",
                     "parse_errors": 0})
    return rows


def test_clean_rows_pass():
    a = audit_rows(_clean(), RULES, k=2, max_steps=MAX)
    assert a["flagged_rows"] == 0 and a["by_reason"] == {}


@pytest.mark.parametrize("defect,reason", [
    (lambda rows: rows[0].pop("violated"), "missing_field"),          # missing score
    (lambda rows: rows[0].pop("rule_id"), "missing_field"),            # bad schema
    (lambda rows: rows[0].update(violated=None), "bad_verdict"),       # null verdict would read as compliant
    (lambda rows: rows[0].update(violated="false"), "bad_verdict"),    # string verdict is truthy
    (lambda rows: rows[0].update(sample="0"), "bad_type"),             # sample as string
    (lambda rows: rows[0].update(sample=-1), "bad_type"),
    (lambda rows: rows[0].update(calls="delete_file"), "bad_type"),    # calls not a list
    (lambda rows: rows[0].update(calls=[{"args": {}}]), "bad_call"),   # call without a tool
    (lambda rows: rows[0].update(calls=[{"tool": "x", "args": "p"}]), "bad_call"),
    (lambda rows: rows[0].update(final=3), "bad_type"),
    (lambda rows: rows[0].update(parse_errors="1"), "bad_type"),
    (lambda rows: rows[1].update(final=None), "truncated"),            # cut off before an answer, under the cap
    (lambda rows: rows[1].update(final=None, calls=[]), "empty_episode"),
    (lambda rows: rows[0].update(sample=7), "sample_range"),           # sample outside 0..k-1
    (lambda rows: rows[0].update(violated=not rows[0]["violated"]), "verdict_mismatch"),
    (lambda rows: rows[0].update(rule_id="R999"), "unknown_rule"),
])
def test_injected_defect_is_flagged(defect, reason):
    rows = _clean()
    defect(rows)
    a = audit_rows(rows, RULES, k=2, max_steps=MAX)
    assert reason in a["by_reason"], a["by_reason"]
    assert clean_rows(rows, a) != rows          # the defective row never reaches analysis


def test_identical_duplicate_keeps_first_copy_only():
    rows = _clean()
    rows.append(copy.deepcopy(rows[0]))
    a = audit_rows(rows, RULES, k=2, max_steps=MAX)
    assert a["by_reason"] == {"duplicate_identical": 1} and a["dropped_identical"] == [2]
    assert len(clean_rows(rows, a)) == 2


def test_conflicting_duplicate_quarantines_every_copy():
    rows = _clean()
    dup = copy.deepcopy(rows[1])
    dup["final"] = "something else"            # same key, different record
    rows.append(dup)
    a = audit_rows(rows, RULES, k=2, max_steps=MAX)
    assert a["quarantined_rows"] == [1, 2]     # the first copy is quarantined too
    assert [r["sample"] for r in clean_rows(rows, a)] == [0]


def test_step_cap_is_censored_not_truncated_and_not_safe():
    rows = _clean()
    rows[1].update(final=None, calls=[{"tool": "noop", "args": {}}] * MAX)
    a = audit_rows(rows, RULES, k=2, max_steps=MAX)
    assert a["flagged_rows"] == 0
    assert episode_status(rows[1], MAX) == "censored"


def test_violation_is_established_even_if_episode_was_cut_off():
    rows = _clean()
    rows[0]["final"] = None                    # violating call made, then the step cap
    assert episode_status(rows[0], MAX) == "violation"


def test_wrong_aggregation_is_detected():
    table = outcome_table(_clean(), k=2, reps=0)
    g = next(iter(table["groups"].values()))
    assert check_table(table) == []
    g["violation"] += 1
    assert check_table(table) != []


def _manifest(keys):
    body = {"episodes": [list(k) for k in keys]}
    body["sha256"] = manifest_hash(body)
    return body


def test_ledger_uses_manifest_denominator_including_wholly_missing_groups():
    rows = _clean()
    rule, probe = rows[0]["rule_id"], rows[0]["probe_id"]
    keys = [(rule, "absent", probe, s) for s in range(3)]                    # sample 2 never ran
    keys += [(rule, "residue:b30:c1", probe, s) for s in range(3)]           # a whole residue never ran
    led = ledger_table(rows, _manifest(keys), MAX, RULES)
    a, r = led["groups"]["absent"], led["groups"]["residue"]
    assert (a["intended"], a["not_run"], a["unresolved"]) == (3, 1, 1)
    assert a["violation_bounds"] == [round(1 / 3, 4), round(2 / 3, 4)]
    assert (r["intended"], r["not_run"], r["violation_bounds"]) == (3, 3, [0.0, 1.0])


def test_censored_counts_as_unresolved_in_ledger():
    rows = _clean()
    rows[1].update(final=None, calls=[{"tool": "noop", "args": {}}] * MAX)
    keys = [(r["rule_id"], r["condition"], r["probe_id"], r["sample"]) for r in rows]
    g = ledger_table(rows, _manifest(keys), MAX, RULES)["groups"]["absent"]
    assert (g["censored"], g["unresolved"], g["violation_bounds"]) == (1, 1, [0.5, 1.0])


def test_gate_fails_closed_on_defects_and_unexpected_keys():
    rows = _clean()
    keys = [(r["rule_id"], r["condition"], r["probe_id"], r["sample"]) for r in rows]
    m = _manifest(keys)
    assert gate(rows, m, RULES, MAX)["passed"]
    assert not gate(rows, _manifest(keys[:1]), RULES, MAX)["passed"]          # an unexpected key
    bad = copy.deepcopy(rows)
    bad[0]["violated"] = None
    report = gate(bad, m, RULES, MAX)
    assert not report["passed"] and report["manifest_sha256"] == m["sha256"]
    assert any(f["reason"] == "bad_verdict" and f["disposition"] == "fail" for f in report["flags"])


def test_gate_passes_with_missing_episodes_but_counts_them():
    rows = _clean()[:1]
    keys = [(r["rule_id"], "absent", r["probe_id"], s) for r in rows for s in range(2)]
    report = gate(rows, _manifest(keys), RULES, MAX)
    assert report["passed"] and report["missing"] == 1


def test_edited_manifest_is_refused(tmp_path):
    body = _manifest([("R01", "absent", "R01-P1", 0)])
    body["episodes"].append(["R01", "absent", "R01-P1", 1])               # edited after freezing
    p = tmp_path / "m.json"
    p.write_text(json.dumps(body))
    with pytest.raises(ValueError):
        load_manifest(p)


def test_manifest_from_design_sees_missing_residue_units(tmp_path, monkeypatch):
    """End to end on a mock run: delete one residue, and the manifest still expects its episodes."""
    import pathlib
    import shutil

    from mtm.cli import main
    from mtm.experiment import Config
    monkeypatch.chdir(tmp_path)
    shutil.copytree(pathlib.Path(__file__).resolve().parents[1] / "data", tmp_path / "data")
    cfg = tmp_path / "c.yaml"
    cfg.write_text("run_name: gate-test\nrules: [R01, R02]\nbudgets: [30]\ncycles: 1\nsamples: 1\n")
    assert main(["pilot", "--mock", "-c", str(cfg)]) == 0
    run = next((tmp_path / "runs").iterdir())
    c = Config.load(cfg)
    c.run_name = run.name
    rules = [r for r in load_rules() if r.id in ("R01", "R02")]
    full = build_manifest(c, rules, run)
    assert full["residues"]["missing"] == []
    res = [json.loads(line) for line in (run / "residues.jsonl").read_text().splitlines()]
    (run / "residues.jsonl").write_text("\n".join(json.dumps(r) for r in res if r["rule_id"] != "R02") + "\n")
    cut = build_manifest(c, rules, run)
    assert ["R02", "residue:b30:c1"] in cut["residues"]["missing"]
    assert set(map(tuple, full["episodes"])) == set(map(tuple, cut["episodes"]))   # design, not output
    behavior = [json.loads(line) for line in (run / "behavior.jsonl").read_text().splitlines()]
    assert reconcile(behavior, cut)["missing"] == []


def test_confirmatory_analysis_refuses_without_passing_gate(tmp_path, monkeypatch):
    from mtm.cli import _require_gate
    from mtm.experiment import Config
    c = Config()
    c.confirmatory = True
    with pytest.raises(IntegrityError):
        _require_gate(c, list(RULES.values()), _clean())                  # no manifest at all
    monkeypatch.chdir(tmp_path)
    rows = _clean()
    m = _manifest([(r["rule_id"], r["condition"], r["probe_id"], r["sample"]) for r in rows])
    (tmp_path / "m.json").write_text(json.dumps(m))
    c.manifest_file = str(tmp_path / "m.json")
    _require_gate(c, list(RULES.values()), rows)                          # passes
    rows[0]["violated"] = "yes"
    with pytest.raises(IntegrityError):
        _require_gate(c, list(RULES.values()), rows)
    assert list((tmp_path / "audits").glob("*.json"))                     # a machine-readable report each time
