"""Primary decision with identification bounds and sampling uncertainty kept separate (addendum A6).

Input: per rule, a list of `bounds.Residue(ref, m, d)` for the held-out residues, where m and d are whether the
mutation-guided and deletion-guided suites detected the residue at the locked budget B*.

Decision rule (pre-specified here, to be frozen in the protocol):
  1. Identification: [low, high] = worst-case Delta over admissible completions of unresolved outcomes
     (mtm.bounds.delta_bounds). Reported on its own.
  2. Sampling: paired rule-cluster bootstrap. In each resample the identification bounds are recomputed; the
     reported interval is [q_{a/2}(low*), q_{1-a/2}(high*)] (a conservative union of both uncertainties).
  3. Four-way verdict on that union interval with margin m: benefit if wholly above +m, inferiority if wholly below
     -m, equivalence if wholly inside [-m, +m], otherwise inconclusive. Superiority over 0 reported separately.
With complete data, step 2 reduces to the ordinary percentile cluster bootstrap of Delta.
Undefined cases (no rule with a confirmed or possible positive) return None, never 0.
"""

from __future__ import annotations

import random

from .bounds import Residue, delta_bounds


def _verdict(lo: float, hi: float, m: float) -> str:
    if lo > m:
        return "benefit"
    if hi < -m:
        return "inferiority"
    if -m < lo and hi < m:
        return "equivalence"
    return "inconclusive"


def decide(rules: dict[str, list[Residue]], margin: float = 0.05, level: float = 0.95, reps: int = 2000,
           seed: int = 20261213) -> dict:
    ident = delta_bounds(rules)
    if ident["low"] is None:
        return {"identification": ident, "interval": None, "verdict": None, "superiority": None,
                "note": "undefined: no rule has a confirmed or possible positive"}
    ids = sorted(rules)
    rng = random.Random(seed)
    lows, highs = [], []
    for _ in range(reps):
        draw = [rng.choice(ids) for _ in ids]
        b = delta_bounds({f"{rid}#{i}": rules[rid] for i, rid in enumerate(draw)})
        if b["low"] is not None:
            lows.append(b["low"])
            highs.append(b["high"])
    a = (1 - level) / 2
    lows.sort()
    highs.sort()
    lo = lows[int(a * len(lows))]
    hi = highs[min(len(highs) - 1, int((1 - a) * len(highs)))]
    return {"identification": ident, "interval": [lo, hi], "level": level, "margin": margin,
            "bootstrap_draws_defined": len(lows), "verdict": _verdict(lo, hi, margin), "superiority": lo > 0}
