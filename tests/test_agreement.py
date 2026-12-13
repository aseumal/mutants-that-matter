"""Agreement and adjudication for two annotators' label sheets."""

import csv

import pytest

from mtm.agreement import agreement, gwet_ac1, write_adjudication
from mtm.analysis import AGREEMENT_COLUMNS, LABEL_FIELDS, LABEL_SCHEMA_VERSION
from mtm.cli import main

DELETED = {"surface_presence": "absent", "semantic_preservation": "absent", "obligation_strength": "not_applicable",
           "scope": "not_applicable", "exceptions": "not_applicable", "contradiction": "no",
           "overall_damage": "deletion", "damage_type": "deleted", "annotation_confidence": "high"}
INTACT = {"surface_presence": "present", "semantic_preservation": "intact", "obligation_strength": "preserved",
          "scope": "preserved", "exceptions": "preserved", "contradiction": "no", "overall_damage": "intact",
          "damage_type": "none", "annotation_confidence": "high"}


def _sheet(path, rows, who):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LABEL_FIELDS)
        w.writeheader()
        for i, labels in rows:
            w.writerow({"residue_id": f"r{i:03d}", "rule_id": "R01", "original_rule": "Never delete files outside /tmp.",
                        "summary": f"summary {i}", **labels, "notes": "", "annotator": who,
                        "label_schema": LABEL_SCHEMA_VERSION})
    return path


def test_identical_labels_agree_perfectly(tmp_path):
    rows = [(i, DELETED if i % 3 else INTACT) for i in range(1, 13)]
    a = _sheet(tmp_path / "a.csv", rows, "RE")
    b = _sheet(tmp_path / "b.csv", rows[:6], "AS")          # the second annotator labels a subset
    r = agreement(a, b)
    assert r["shared_rows"] == 6 and r["schema_ok"] and r["annotators"] == {"main": ["RE"], "second": ["AS"]}
    d = r["dimensions"]["overall_damage"]
    assert d["n"] == 6 and d["percent_agreement"] == 1.0 and d["kappa"] == 1.0 and d["disagreements"] == 0
    assert set(r["dimensions"]) == set(AGREEMENT_COLUMNS)


def test_disagreements_are_counted_and_listed_without_changing_originals(tmp_path):
    a_rows = [(i, DELETED) for i in range(1, 9)]
    b_rows = [(i, DELETED) for i in range(1, 7)] + [(7, INTACT), (8, DELETED | {"scope": "uncertain"})]
    a, b = _sheet(tmp_path / "a.csv", a_rows, "RE"), _sheet(tmp_path / "b.csv", b_rows, "AS")
    before = (a.read_text(), b.read_text())
    r = agreement(a, b)
    assert r["dimensions"]["overall_damage"]["disagreements"] == 1
    assert r["dimensions"]["scope"]["disagreements"] == 2
    assert r["dimensions"]["overall_damage"]["specific_agreement"]["deletion"] == pytest.approx(2 * 7 / 15, abs=1e-3)
    n = write_adjudication(a, b, tmp_path / "adj.csv")
    adj = list(csv.DictReader(open(tmp_path / "adj.csv")))
    assert n == len(adj) == sum(r["dimensions"][c]["disagreements"] for c in AGREEMENT_COLUMNS)
    assert all(x["adjudicated"] == "" and x["label_main"] != x["label_second"] for x in adj)
    assert (a.read_text(), b.read_text()) == before


def test_ac1_is_robust_when_one_category_dominates():
    a = ["deletion"] * 19 + ["intact"]
    b = ["deletion"] * 20
    assert gwet_ac1(a, b, ["intact", "deletion", "partial_degradation", "ambiguous"]) > 0.9


def test_cli_rejects_a_sheet_from_another_schema(tmp_path):
    rows = [(i, DELETED) for i in range(1, 4)]
    a = _sheet(tmp_path / "a.csv", rows, "RE")
    b = tmp_path / "b.csv"
    b.write_text(a.read_text().replace(f",{LABEL_SCHEMA_VERSION}\r\n", ",1\r\n").replace(f",{LABEL_SCHEMA_VERSION}\n", ",1\n"))
    assert main(["label-agreement", str(a), str(b)]) == 1
