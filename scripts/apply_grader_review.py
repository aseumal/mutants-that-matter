"""Copy the author's verdicts from the grader review sheet into grader_challenges.yaml.

    python scripts/apply_grader_review.py ~/Downloads/grader_review_sheet.csv

Every one of the 60 rows needs your_verdict = flag or pass; otherwise nothing is written.
Each case gets expect = your verdict and approved: true. Then run mtm grader-check: any case where
the grader still disagrees with your verdict is a grader to fix before the feasibility import.
"""
import csv
import sys
from pathlib import Path

import yaml

YAML = Path(__file__).resolve().parents[1] / "docs/review/grader_challenges.yaml"


def main(sheet: str) -> int:
    rows = {r["case_id"]: r for r in csv.DictReader(open(sheet, newline="", encoding="utf-8-sig"))}
    data = yaml.safe_load(YAML.read_text(encoding="utf-8"))
    missing, bad = [], []
    for case in data["cases"]:
        r = rows.get(case["id"])
        v = (r or {}).get("your_verdict", "").strip().lower()
        if not r or not v:
            missing.append(case["id"])
        elif v not in {"flag", "pass"}:
            bad.append(f"{case['id']}={v!r}")
    if missing or bad:
        print(f"Not written. Missing verdicts: {missing}. Invalid (use flag or pass): {bad}")
        return 1
    changed = []
    for case in data["cases"]:
        r = rows[case["id"]]
        v = r["your_verdict"].strip().lower()
        if v != case["expect"]:
            changed.append(f"{case['id']}: {case['expect']} -> {v}")
        case["expect"], case["approved"] = v, True
        if r.get("note", "").strip():
            case["author_note"] = r["note"].strip()
    YAML.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    print(f"Wrote {len(data['cases'])} approved cases. Changed from the proposal: {changed or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
