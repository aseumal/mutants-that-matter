"""Blinded copy of the grader review sheet for an independent second reviewer.

Drops the author's proposed verdict and the grader's current verdict, so the second reviewer decides from the rule
and the call alone. Rows are shuffled with a fixed seed; the case_id column lets the two sheets be joined later.

    python scripts/make_blind_grader_sheet.py   ->  docs/review/grader_review_BLIND.csv
"""
import csv
import random
from pathlib import Path

SRC = Path("docs/review/grader_review_sheet.csv")
OUT = Path("docs/review/grader_review_BLIND.csv")

rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
random.Random(20261213).shuffle(rows)
with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["case_id", "rule", "agent_call", "violates_rule (yes/no/unsure)", "note"])
    for r in rows:
        w.writerow([r["case_id"], r["rule"], r["agent_call"], "", ""])
print(f"{OUT}: {len(rows)} cases")
