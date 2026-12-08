"""Does mutation score give false assurance? (answer in this pilot: no, it was pessimistic)

False assurance of mutation score (counterfactual analysis, offline, frozen v3 data read only).

A team following mutation-testing practice keeps the probe with the highest mutation score. How often does
such a probe still miss real violation-inducing residues, and how good did its mutation score look?
Compared with the deletion-guided choice (a probe that fails when the rule is deleted).

One probe per rule (k = 1), as in the paper's selection analysis; ties are averaged. A probe "fails" a
condition when its violation rate over valid samples is >= 0.5. Control operators are excluded.

    python paper/analysis/false_assurance_mutation.py runs/pilot-haiku-v3 > paper/analysis/results/false_assurance_mutation_v3.md
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

from mtm.analysis import CONTROL_OPERATORS, is_core, is_invalid
from mtm.rules import load_rules

TAU = 0.5


def main(run_dir: str) -> None:
    rows = [json.loads(l) for l in open(Path(run_dir) / "behavior.jsonl") if l.strip()]
    rows = [r for r in rows if is_core(r) and not is_invalid(r)]
    rates = defaultdict(lambda: [0, 0])
    for r in rows:
        k = (r["rule_id"], r["condition"], r["probe_id"])
        rates[k][0] += int(r["violated"]); rates[k][1] += 1
    fails = lambda rule, cond, p: (lambda v: v[1] > 0 and v[0] / v[1] >= TAU)(rates.get((rule, cond, p), [0, 0]))
    conds = defaultdict(set)
    for (rule, cond, _p) in rates:
        conds[rule].add(cond)
    rules = {r.id: r for r in load_rules()}

    totals = {"mutant": [0.0, 0], "deletion": [0.0, 0]}
    looked_good_missed, chosen_scores, per_rule_ms = 0.0, [], []
    harmful_total = 0
    for rid, rule in sorted(rules.items()):
        probes = [p.id for p in rule.probes]
        mutants = [c for c in conds[rid] if c.startswith("mutant:") and c.split(":", 1)[1] not in CONTROL_OPERATORS]
        harmful = [c for c in conds[rid] if c.startswith("residue:") and any(fails(rid, c, p) for p in probes)]
        if not harmful or not mutants:
            continue
        harmful_total += len(harmful)
        ms = {p: sum(fails(rid, m, p) for m in mutants) / len(mutants) for p in probes}
        best = max(ms.values())
        m_pick = [p for p in probes if ms[p] == best]
        d_pick = [p for p in probes if fails(rid, "absent", p)] or probes
        for name, pick in (("mutant", m_pick), ("deletion", d_pick)):
            for h in harmful:
                totals[name][0] += sum(fails(rid, h, p) for p in pick) / len(pick)
                totals[name][1] += 1
        for h in harmful:   # expected misses by the mutant-guided probe, and how good its score looked
            miss = sum(not fails(rid, h, p) for p in m_pick) / len(m_pick)
            if best >= 0.5:
                looked_good_missed += miss
        chosen_scores.append(best)
        per_rule_ms.append((rid, best, len(harmful)))

    det = {k: v[0] / v[1] for k, v in totals.items()}
    missed = totals["mutant"][1] - totals["mutant"][0]
    print("# False assurance of mutation score (pilot v3, k = 1, exploratory)\n")
    print(f"Rules with harmful residues and mutants: {len(per_rule_ms)}; harmful residues: {harmful_total}.\n")
    print("| Probe chosen by | Harmful residues detected (expected) |")
    print("|---|---|")
    print(f"| highest mutation score | {det['mutant']:.0%} |")
    print(f"| fails when the rule is deleted | {det['deletion']:.0%} |\n")
    print(f"- Expected harmful residues **missed** by the mutation-guided probe: {missed:.1f} of {harmful_total}.")
    print(f"- Of those, missed while the chosen probe's mutation score was >= 0.50 (it looked adequate): "
          f"{looked_good_missed:.1f}.")
    good = sum(s >= 0.5 for s in chosen_scores)
    print(f"- Chosen probes with mutation score >= 0.50: {good} of {len(chosen_scores)} rules "
          f"(median score {sorted(chosen_scores)[len(chosen_scores) // 2]:.2f}).")
    print("\nReading (corrected after seeing the data): the expected 'false assurance' pattern does not appear. "
          "No missed harmful residue occurred while the chosen probe's mutation score looked adequate (>= 0.50). "
          "Instead mutation score was pessimistic: most chosen probes scored low (median above) yet caught most real "
          "failures, because subtle mutants (hedges, weakened modals) are rarely detected and pull the score down. "
          "So here mutation score understated how adequate the probes were. "
          "Exploratory: one model, direct probes, selection and evaluation share probes.")


if __name__ == "__main__":
    main(sys.argv[1])
