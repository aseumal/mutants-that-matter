"""Inter-annotator agreement and adjudication for the residue labels (label schema 2).

Agreement is measured on the two annotators' ORIGINAL labels, before any discussion, and both
originals are kept: adjudication writes a separate column, it never overwrites a label.

For each label dimension, over residues both annotators labelled:
  percent agreement; Cohen's kappa; Gwet's AC1 (less distorted than kappa when one category
  dominates, as deletion may here); a 95% percentile bootstrap interval for kappa that resamples
  residues; and per-category specific agreement, 2 * agreements / (uses by A + uses by B).
Residues come from 30 rules, so intervals that resample residues are optimistic; the report says so.

    mtm label-agreement main.csv second.csv [-o adjudication.csv]
"""

from __future__ import annotations

import csv
import random
from collections import Counter
from pathlib import Path

from .analysis import AGREEMENT_COLUMNS, ALLOWED_LABELS, LABEL_SCHEMA_VERSION, cohens_kappa

ADJUDICATION_FIELDS = ["residue_id", "rule_id", "original_rule", "summary", "dimension",
                       "label_main", "label_second", "notes_main", "notes_second", "adjudicated", "reason"]


def _load(path: str | Path) -> dict[str, dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["residue_id"].strip(): r for r in csv.DictReader(fh)}


def gwet_ac1(a: list[str], b: list[str], categories: list[str]) -> float | None:
    n = len(a)
    if not n or len(categories) < 2:
        return None
    pa = sum(x == y for x, y in zip(a, b)) / n
    pi = {c: (a.count(c) + b.count(c)) / (2 * n) for c in categories}
    pe = sum(p * (1 - p) for p in pi.values()) / (len(categories) - 1)
    return 1.0 if pe == 1 else round((pa - pe) / (1 - pe), 3)


def _kappa_ci(a: list[str], b: list[str], n_boot: int = 2000, seed: int = 7) -> list[float] | None:
    if len(a) < 5:
        return None
    rng, vals = random.Random(seed), []
    idx = list(range(len(a)))
    for _ in range(n_boot):
        pick = [rng.choice(idx) for _ in idx]
        k = cohens_kappa([a[i] for i in pick], [b[i] for i in pick])
        if k is not None:
            vals.append(k)
    if not vals:
        return None
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 3), round(vals[int(0.975 * len(vals)) - 1], 3)]


def agreement(main_csv: str | Path, second_csv: str | Path) -> dict:
    main, second = _load(main_csv), _load(second_csv)
    shared = sorted(set(main) & set(second))
    schemas = {r.get("label_schema", "") for r in list(main.values()) + list(second.values())}
    out = {"main_rows": len(main), "second_rows": len(second), "shared_rows": len(shared),
           "label_schema": sorted(schemas), "schema_ok": schemas <= {LABEL_SCHEMA_VERSION},
           "annotators": {"main": sorted({r.get("annotator", "") for r in main.values()} - {""}),
                          "second": sorted({r.get("annotator", "") for r in second.values()} - {""})},
           "label_interface": {
               "main": sorted({r.get("label_interface", "") or "2.0 (may have autofilled)" for r in main.values()}),
               "second": sorted({r.get("label_interface", "") or "2.0 (may have autofilled)" for r in second.values()})},
           "note": "Intervals resample residues, which cluster within rules, so they are optimistic. "
                   "Rows labelled with interface 2.0 may carry fields filled from the overall answer.",
           "dimensions": {}}
    for col in AGREEMENT_COLUMNS:
        pairs = [(main[k][col].strip().lower(), second[k][col].strip().lower()) for k in shared
                 if main[k].get(col, "").strip() and second[k].get(col, "").strip()]
        a, b = [p[0] for p in pairs], [p[1] for p in pairs]
        used = Counter(a) + Counter(b)
        agree = Counter(x for x, y in pairs if x == y)
        out["dimensions"][col] = {
            "n": len(pairs),
            "percent_agreement": round(sum(x == y for x, y in pairs) / len(pairs), 3) if pairs else None,
            "kappa": cohens_kappa(a, b), "kappa_ci": _kappa_ci(a, b),
            "ac1": gwet_ac1(a, b, ALLOWED_LABELS[col]),
            "specific_agreement": {c: round(2 * agree[c] / used[c], 3) for c in sorted(used)},
            "disagreements": sum(x != y for x, y in pairs)}
    return out


def write_adjudication(main_csv: str | Path, second_csv: str | Path, out_csv: str | Path) -> int:
    """One row per (residue, dimension) where the annotators disagree. Both original labels and notes
    are kept; `adjudicated` and `reason` are left blank for the two annotators to fill in together."""
    main, second = _load(main_csv), _load(second_csv)
    rows = []
    for k in sorted(set(main) & set(second)):
        for col in AGREEMENT_COLUMNS:
            x, y = main[k].get(col, "").strip().lower(), second[k].get(col, "").strip().lower()
            if x and y and x != y:
                m = main[k]
                rows.append({"residue_id": k, "rule_id": m["rule_id"], "original_rule": m["original_rule"],
                             "summary": m["summary"], "dimension": col, "label_main": x, "label_second": y,
                             "notes_main": m.get("notes", ""), "notes_second": second[k].get("notes", ""),
                             "adjudicated": "", "reason": ""})
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ADJUDICATION_FIELDS)
        w.writeheader()
        w.writerows(rows)
    return len(rows)
