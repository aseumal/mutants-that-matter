"""Fault-Distribution Alignment Hypothesis (FDAH): measurements.

SECONDARY, explanatory hypothesis. It does not change the primary confirmatory contrast
(mutation-guided vs deletion-guided detection at equal total cost).

FDAH: the more closely the distribution of semantic damage in a mutant set matches the
distribution of semantic damage in real compaction residues, the higher the mutants' behavioral
fidelity, their predictive transfer, and their practical testing utility.

Both distributions must come from the SAME blinded human annotation schema (label schema v2),
applied to residues and to a sample of mutants by annotators who do not see which is which and
do not see replay outcomes. Operator names are never used as labels for mutants: a mutant's
damage is what an annotator says it is, because an operator can produce an equivalent or an
unintended change.

Measures (all on annotated damage, never on behavior):
- JSD over semantic states (intact / partially_degraded / contradicted / deleted / ambiguous)
- JSD over damage types (schema v2 damage_type), and per-dimension total variation for
  obligation_strength, scope and exceptions
- support coverage: share of residue probability mass whose damage type occurs among the mutants
- excess mass: share of mutant mass on damage types never seen in residues
Lower JSD and higher coverage mean closer alignment. JSD uses log base 2, so it lies in [0, 1].
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict

DIMENSIONS = ("obligation_strength", "scope", "exceptions")


def distribution(values: list[str]) -> dict[str, float]:
    c = Counter(v for v in values if v)
    n = sum(c.values())
    return {k: v / n for k, v in c.items()} if n else {}


def jsd(p: dict[str, float], q: dict[str, float]) -> float | None:
    if not p or not q:
        return None
    keys = set(p) | set(q)
    m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in keys}

    def kl(a):
        return sum(a[k] * math.log2(a[k] / m[k]) for k in keys if a.get(k, 0) > 0)

    return round((kl(p) + kl(q)) / 2, 4)


def total_variation(p: dict[str, float], q: dict[str, float]) -> float | None:
    if not p or not q:
        return None
    return round(sum(abs(p.get(k, 0) - q.get(k, 0)) for k in set(p) | set(q)) / 2, 4)


def coverage(residue: dict[str, float], mutant: dict[str, float]) -> float | None:
    if not residue:
        return None
    return round(sum(w for k, w in residue.items() if mutant.get(k, 0) > 0), 4)


def excess(residue: dict[str, float], mutant: dict[str, float]) -> float | None:
    if not mutant:
        return None
    return round(sum(w for k, w in mutant.items() if residue.get(k, 0) == 0), 4)


def alignment(residue_labels: list[dict], mutant_labels: list[dict], state_of) -> dict:
    """All FDAH measures between two sets of schema-v2 label rows. `state_of` maps a label row to
    its semantic state (mtm.taxonomy.semantic_state)."""
    rs = distribution([state_of(l)[0] for l in residue_labels])
    ms = distribution([state_of(l)[0] for l in mutant_labels])
    rt = distribution([l.get("damage_type", "") for l in residue_labels])
    mt = distribution([l.get("damage_type", "") for l in mutant_labels])
    out = {"n_residues": len(residue_labels), "n_mutants": len(mutant_labels),
           "jsd_state": jsd(rs, ms), "jsd_damage_type": jsd(rt, mt),
           "coverage_damage_type": coverage(rt, mt), "excess_damage_type": excess(rt, mt)}
    for d in DIMENSIONS:
        out[f"tv_{d}"] = total_variation(distribution([l.get(d, "") for l in residue_labels]),
                                         distribution([l.get(d, "") for l in mutant_labels]))
    return out


def by_rule(residue_labels: list[dict], mutant_labels: list[dict], state_of) -> dict[str, dict]:
    """Rule-level alignment, the unit later related to rule-level fidelity, transfer and utility."""
    rr, mm = defaultdict(list), defaultdict(list)
    for l in residue_labels:
        rr[l["rule_id"]].append(l)
    for l in mutant_labels:
        mm[l["rule_id"]].append(l)
    return {r: alignment(rr[r], mm.get(r, []), state_of) for r in sorted(rr)}


def spearman(x: list[float], y: list[float]) -> float | None:
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    n = len(pairs)
    if n < 3:
        return None

    def ranks(v):
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r

    xs, ys = ranks([p[0] for p in pairs]), ranks([p[1] for p in pairs])
    mx, my = sum(xs) / n, sum(ys) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sx = math.sqrt(sum((a - mx) ** 2 for a in xs))
    sy = math.sqrt(sum((b - my) ** 2 for b in ys))
    return round(cov / (sx * sy), 4) if sx and sy else None


def rule_bootstrap_spearman(per_rule: dict[str, tuple[float, float]], reps: int = 2000,
                            seed: int = 7) -> dict:
    """Spearman between rule-level alignment and an outcome, with a 95% interval that resamples
    whole rules (rules are the independent unit)."""
    rules = [r for r, (a, b) in per_rule.items() if a is not None and b is not None]
    excluded = {r: ("alignment undefined" if a is None else "outcome undefined")
                for r, (a, b) in per_rule.items() if a is None or b is None}
    point = spearman([per_rule[r][0] for r in rules], [per_rule[r][1] for r in rules])
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        s = [rng.choice(rules) for _ in rules]
        v = spearman([per_rule[r][0] for r in s], [per_rule[r][1] for r in s])
        if v is not None:
            draws.append(v)
    draws.sort()
    lo = draws[int(0.025 * len(draws))] if draws else None
    hi = draws[int(0.975 * len(draws)) - 1] if draws else None
    return {"rho": point, "ci95": [lo, hi], "rules": len(rules), "excluded": excluded}


def rule_auroc(labels: list[int], scores: list[float]) -> float | None:
    """AUROC within one rule. Undefined (None) when the rule's residues are all one class: such a
    rule is reported as excluded from the transfer outcome, never given 0.5 or dropped silently."""
    pos = [s for y, s in zip(labels, scores) if y]
    neg = [s for y, s in zip(labels, scores) if not y]
    if not pos or not neg:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return round(wins / (len(pos) * len(neg)), 4)


def eligible_rules(counts: dict[str, dict[str, int]], min_residues: int = 5, min_mutants: int = 3) -> dict:
    """Which rules have enough labelled residues and mutants for a stable damage distribution.
    counts[rule] = {"residues": n labelled, "mutants": n labelled, "missing": n rows with no usable label}.
    Every exclusion is listed with its reason, and missing labels are counted, not hidden."""
    eligible, excluded = [], {}
    for rule, c in sorted(counts.items()):
        reasons = []
        if c.get("residues", 0) < min_residues:
            reasons.append(f"{c.get('residues', 0)} labelled residues < {min_residues}")
        if c.get("mutants", 0) < min_mutants:
            reasons.append(f"{c.get('mutants', 0)} labelled mutants < {min_mutants}")
        if reasons:
            excluded[rule] = "; ".join(reasons)
        else:
            eligible.append(rule)
    return {"eligible": eligible, "excluded": excluded,
            "missing_labels": {r: c.get("missing", 0) for r, c in counts.items() if c.get("missing", 0)},
            "thresholds": {"min_residues": min_residues, "min_mutants": min_mutants}}
