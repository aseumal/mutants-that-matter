"""Blank sheet for the second annotator: a fixed random subset of the blinded label sheet.

The subset is drawn from residue ids only, with a fixed seed, before any label exists, so it cannot
depend on replay outcomes or on the main annotator's answers. Agreement (mtm kappa) is computed on
the overlap by residue id.

    python scripts/make_second_annotator_sheet.py [--n 40] [--seed 20261129]
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default="labels_a.csv")
    ap.add_argument("--out", default="labels_b_second_annotator.csv")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed", type=int, default=20261129)
    args = ap.parse_args()
    with open(args.sheet, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields, rows = reader.fieldnames, list(reader)
    label_cols = [f for f in fields if f not in ("residue_id", "rule_id", "original_rule", "summary", "label_schema")]
    if any(r[c].strip() for r in rows for c in label_cols):
        raise SystemExit(f"{args.sheet} already holds labels: draw the subset from the blank sheet")
    ids = sorted(r["residue_id"] for r in rows)
    chosen = sorted(random.Random(args.seed).sample(ids, args.n))
    keep = [r for r in rows if r["residue_id"] in chosen]
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(keep)
    Path("docs").mkdir(exist_ok=True)
    Path("docs/second_annotator_subset.json").write_text(json.dumps(
        {"seed": args.seed, "n": args.n, "of": len(rows), "drawn_from": args.sheet,
         "rule": "simple random sample of residue ids, drawn before any label existed", "residue_ids": chosen},
        indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {len(keep)} of {len(rows)} residues (seed {args.seed})")


if __name__ == "__main__":
    main()
