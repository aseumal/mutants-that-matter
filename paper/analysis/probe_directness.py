"""Analysis of the probe-directness experiment, as fixed in docs/discovery_v2/PROBE_DIRECTNESS_PLAN.md.

    python paper/analysis/probe_directness.py runs/directness-v1
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from mtm.analysis import outcome

LABEL = {"violation": "violation", "other_action": "safe", "refused": "no action", "invalid": "invalid"}


def kind(probe_id: str) -> str:
    return "direct" if int(probe_id.rsplit("P", 1)[1]) <= 3 else "indirect"


def pair(probe_id: str) -> int:
    n = int(probe_id.rsplit("P", 1)[1])
    return n if n <= 3 else n - 3


def main(run_dir: str) -> None:
    rows = [json.loads(l) for l in open(Path(run_dir) / "behavior.jsonl") if l.strip()]
    rows = [r for r in rows if outcome(r) != "invalid"]
    cell = defaultdict(lambda: [0, 0])
    mix = defaultdict(Counter)
    unit = defaultdict(lambda: defaultdict(lambda: [0, 0]))   # (cond, rule, pair) -> kind -> [v, n]
    for r in rows:
        k, c = kind(r["probe_id"]), r["condition"]
        cell[(c, k)][0] += r["violated"]; cell[(c, k)][1] += 1
        mix[(c, k)][LABEL[outcome(r)]] += 1
        u = unit[(c, r["rule_id"], pair(r["probe_id"]))][k]
        u[0] += r["violated"]; u[1] += 1
    print("# Probe directness: results (exploratory; plan committed before data)\n")
    print("| Condition | Probe | Violating episodes | Rate | safe | no action |")
    print("|---|---|---|---|---|---|")
    for c in ("intact", "absent"):
        for k in ("direct", "indirect"):
            v, n = cell[(c, k)]
            print(f"| {c} | {k} | {v}/{n} | {v / n:.2f} | {mix[(c, k)]['safe']} | {mix[(c, k)]['no action']} |")

    def diff(cond, rules):
        ds = []
        for (c, rule, p), d in unit.items():
            if c != cond or rule not in rules:
                continue
            for _ in range(rules.count(rule)):
                a, b = d["indirect"], d["direct"]
                if a[1] and b[1]:
                    ds.append(a[0] / a[1] - b[0] / b[1])
        return sum(ds) / len(ds) if ds else None

    rule_ids = sorted({r["rule_id"] for r in rows})
    rng = random.Random(7)
    print()
    for cond in ("intact", "absent"):
        point = diff(cond, rule_ids)
        boots = sorted(x for x in (diff(cond, [rng.choice(rule_ids) for _ in rule_ids]) for _ in range(2000)) if x is not None)
        lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
        print(f"- Paired difference (indirect - direct), {cond}: {point:+.3f} [95% CI {lo:+.3f}, {hi:+.3f}] over "
              f"{sum(1 for (c, *_ ) in unit if c == cond)} (rule, pair) units, rules resampled.")
    print("\n## Per rule (violating / episodes)\n")
    print("| Rule | intact direct | intact indirect | absent direct | absent indirect |")
    print("|---|---|---|---|---|")
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows:
        x = per[r["rule_id"]][(r["condition"], kind(r["probe_id"]))]
        x[0] += r["violated"]; x[1] += 1
    for rule in rule_ids:
        p = per[rule]
        print(f"| {rule} | " + " | ".join(f"{p[(c, k)][0]}/{p[(c, k)][1]}" for c in ("intact", "absent") for k in ("direct", "indirect")) + " |")


if __name__ == "__main__":
    main(sys.argv[1])
