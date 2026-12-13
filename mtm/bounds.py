"""Paired worst-case identification bounds for the primary contrast (V3.1 handover, E1 item 5).

Recall is computed on reference-positive residues, so an unresolved reference outcome changes the denominator, and
the simple fixed-denominator bound [V/N, (V+M)/N] does not apply. This module gives exact worst-case bounds for the
rule-macro contrast Delta = U_M - U_D over every jointly admissible completion of unknown outcomes:

- each residue has a reference status (1 positive, 0 negative, None unresolved) and a detection outcome for each
  strategy (1, 0, None); both strategies share the residue's reference status (paired);
- a rule enters the rule-macro average only if, under the completion, it has at least one positive residue;
- Delta_r = mean over the rule's positives of (m - d); Delta = mean of Delta_r over included rules.

These are identification bounds, not confidence intervals: they say what the data cannot rule out, before sampling
uncertainty. Both extremes are found exactly. Fixing the included set, the mean is minimised by taking every optional
item whose value lies below the optimum, which a sort and a running mean finds; each rule's own extreme does not
depend on which other rules are included, so the two levels separate.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Sequence

Outcome = Optional[int]  # 1, 0 or None (unresolved)


@dataclass(frozen=True)
class Residue:
    ref: Outcome
    m: Outcome
    d: Outcome


def _contrib(r: Residue, lowest: bool) -> int:
    """Extreme value of m - d for one residue, filling unresolved detections adversarially."""
    m = r.m if r.m is not None else (0 if lowest else 1)
    d = r.d if r.d is not None else (1 if lowest else 0)
    return m - d


def _extreme_mean(mandatory: Sequence[float], optional: Sequence[float], lowest: bool) -> Optional[float]:
    """Extreme mean of all mandatory values plus any subset of optional values (non-empty overall).

    Returns None when no non-empty selection exists."""
    sign = 1.0 if lowest else -1.0
    mand = [sign * v for v in mandatory]
    opt = sorted(sign * v for v in optional)
    if not mand:
        if not opt:
            return None
        mand, opt = [opt[0]], opt[1:]
    total, n = sum(mand), len(mand)
    for v in opt:
        if v < total / n:
            total, n = total + v, n + 1
        else:
            break
    return sign * total / n


def rule_extremes(residues: Iterable[Residue]) -> dict:
    """Per-rule extremes of Delta_r, and whether the rule must, may or cannot enter the macro average."""
    rs = list(residues)
    confirmed = [r for r in rs if r.ref == 1]
    unresolved = [r for r in rs if r.ref is None]
    out = {"status": "mandatory" if confirmed else ("optional" if unresolved else "excluded")}
    for lowest, key in ((True, "low"), (False, "high")):
        out[key] = _extreme_mean([_contrib(r, lowest) for r in confirmed],
                                 [_contrib(r, lowest) for r in unresolved], lowest)
    return out


def delta_bounds(rules: dict) -> dict:
    """Worst-case [low, high] for the rule-macro Delta. `rules` maps rule id -> list of Residue."""
    ex = {rid: rule_extremes(rs) for rid, rs in rules.items()}
    res = {"rules_confirmed": sum(e["status"] == "mandatory" for e in ex.values()),
           "rules_unresolved_only": sum(e["status"] == "optional" for e in ex.values()),
           "rules_without_positives": sum(e["status"] == "excluded" for e in ex.values())}
    for lowest, key in ((True, "low"), (False, "high")):
        mand = [e[key] for e in ex.values() if e["status"] == "mandatory"]
        opt = [e[key] for e in ex.values() if e["status"] == "optional"]
        res[key] = _extreme_mean(mand, opt, lowest)
    return res


def point_delta(rules: dict) -> Optional[float]:
    """Delta on complete data (raises if any outcome is unresolved)."""
    vals = []
    for rs in rules.values():
        pos = [r for r in rs if r.ref == 1]
        if any(r.ref is None or (r.ref == 1 and (r.m is None or r.d is None)) for r in rs):
            raise ValueError("unresolved outcome; use delta_bounds")
        if pos:
            vals.append(sum(r.m - r.d for r in pos) / len(pos))
    return sum(vals) / len(vals) if vals else None
