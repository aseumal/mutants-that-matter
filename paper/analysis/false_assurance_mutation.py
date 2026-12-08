"""Mutation score vs real-fault detection, using the paper's own selection code (offline; frozen v3 read only).

A team following mutation-testing practice keeps the probe with the highest mutation score (k = 1, ties averaged,
exactly as `mtm.validity.selection_preview`). Mutation score is reported under two denominators:
  detectable  only mutants some probe in the full pool fails (the paper's definition: the rest cannot be told apart
              from equivalent mutants)
  all         every non-control mutant (what a naive tool would report)
The analysis asks whether real violation-inducing residues were missed while the score looked high, and how scores
relate to detection. Exploratory: one model, direct probes, selection and evaluation share probes.

    python paper/analysis/false_assurance_mutation.py runs/pilot-haiku-v3
"""
import sys
from statistics import mean, median

from mtm.validity import Run, _tallies, score_groups, selection_preview


def main(run_dir: str) -> None:
    run = Run(run_dir)
    groups = score_groups(run)
    rules = [r for r in run.rule_ids if len(run.eligible[r]) >= 2]
    tally = _tallies(run, rules, {"all_mutants": groups["all_mutants"], "residues": run.harmful()})
    n_all = {r: sum(1 for (rid, _) in groups["all_mutants"] if rid == r) for r in rules}
    sel = selection_preview(run, k=1)["strategies"]

    rows = []
    for r in rules:
        probes = [(p,) for p in sorted(run.eligible[r])]
        res_total = tally[r][probes[0]].get("residues", (0, 0))[1]
        if not res_total:
            continue
        det = {s: tally[r][s].get("all_mutants", (0, 0)) for s in probes}
        best = max(d[0] for d in det.values())
        chosen = [s for s in probes if det[s][0] == best]
        for s in chosen:
            killed, detectable = det[s]
            found, total = tally[r][s].get("residues", (0, 0))
            rows.append({"rule": r, "w": 1 / len(chosen), "score_detectable": killed / detectable if detectable else 0.0,
                         "score_all": killed / n_all[r] if n_all[r] else 0.0, "missed": total - found, "total": total})

    def wmed(key):
        vals = sorted((row[key], row["w"]) for row in rows)
        acc, half = 0.0, sum(w for _, w in vals) / 2
        for v, w in vals:
            acc += w
            if acc >= half:
                return v
    missed = sum(r["missed"] * r["w"] for r in rows)
    total = sum(r["total"] * r["w"] for r in rows)
    print("# Mutation score vs real-fault detection (pilot v3, k = 1, exploratory)\n")
    print(f"Detection with one probe per rule (the paper's selection code): mutation-guided "
          f"{sel['all_mutants']['detection']:.0%}, deletion-guided {sel['rule_absent']['detection']:.0%}, "
          f"random {sel['random']['detection']:.0%}.\n")
    print("| Mutation score of the chosen probe | Median | Share >= 0.5 |")
    print("|---|---|---|")
    for key, label in [("score_detectable", "detectable mutants only (paper's definition)"), ("score_all", "all mutants")]:
        share = sum(r["w"] for r in rows if r[key] >= 0.5) / sum(r["w"] for r in rows)
        print(f"| {label} | {wmed(key):.2f} | {share:.0%} |")
    for key, label in [("score_detectable", "detectable"), ("score_all", "all")]:
        hi = sum(r["missed"] * r["w"] for r in rows if r[key] >= 0.5)
        print(f"\n- Expected harmful residues missed: {missed:.1f} of {total:.0f}; of those, while the score "
              f"({label} denominator) was >= 0.5: {hi:.1f}.", end="")
    # Saturation: how often the chosen probe kills every killable mutant (conditional score 1.00 by construction)
    sat = sum(1 for r in rules if (lambda k: k[0][1] and max(x[0] for x in k) == k[0][1])(
        [tally[r][(p,)].get("all_mutants", (0, 0)) for p in sorted(run.eligible[r])])
        and tally[r][(sorted(run.eligible[r])[0],)].get("residues", (0, 0))[1])
    with_harm = sum(1 for r in rules if tally[r][(sorted(run.eligible[r])[0],)].get("residues", (0, 0))[1])
    killable = sum(tally[r][(sorted(run.eligible[r])[0],)].get("all_mutants", (0, 0))[1] for r in rules)
    print(f"\n\n- Saturation: in {sat} of {with_harm} rules the best single probe kills every killable mutant, so its "
          f"conditional score is 1.00 by construction. Killable mutants: {killable} of {sum(n_all.values())} non-control "
          "mutants; rules with zero killable mutants: none.")
    # Paired overlap of the two strategies on the harmful residues (independent choices, ties averaged)
    from mtm.validity import score_groups as _sg
    fails = run.fails
    def pick(rule, keys):
        probes = sorted(run.eligible[rule])
        sc = {p: sum(p in fails.get(k, set()) for k in keys if k[0] == rule and fails.get(k)) for p in probes}
        best = max(sc.values()); return [p for p in probes if sc[p] == best]
    both = m_only = d_only = neither = 0.0
    gap_res = set()
    for (rule, cond) in run.harmful():
        f = fails[(rule, cond)]
        mp, dp = pick(rule, groups["all_mutants"]), pick(rule, groups["rule_absent"])
        pm = sum(p in f for p in mp) / len(mp); pd = sum(p in f for p in dp) / len(dp)
        both += pm * pd; m_only += pm * (1 - pd); d_only += (1 - pm) * pd; neither += (1 - pm) * (1 - pd)
        if pm < 1 or pd < 1:
            gap_res.add((rule, cond))
    print(f"- Paired overlap (expected counts of {len(run.harmful())}): both {both:.2f}; deletion only {d_only:.2f}; "
          f"mutation only {m_only:.2f}; neither {neither:.2f}. Fractions come from averaging over tied choices.")
    print(f"- The whole difference comes from {len(gap_res)} residues in {len({r for r, _ in gap_res})} rules; on the other "
          f"{len(run.harmful()) - len(gap_res)} every chosen probe detects the failure.")
    print("\nReading: report both denominators. The threshold 0.5 is a convention, not a validated adequacy level, and "
          "mutation score and real-fault detection measure different quantities, so a gap between them is not by itself "
          "under- or over-confidence. Because the conditional score saturates, the pilot cannot test whether a high score "
          "misleads: the score has almost no variance across chosen probes.")


if __name__ == "__main__":
    main(sys.argv[1])
