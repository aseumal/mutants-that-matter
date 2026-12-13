"""Paired worst-case bounds: checked against brute-force enumeration of every admissible completion."""

import itertools
import random

import pytest

from mtm.bounds import Residue, delta_bounds, point_delta


def brute(rules):
    slots = [(rid, i, f) for rid, rs in rules.items() for i, r in enumerate(rs)
             for f in ("ref", "m", "d") if getattr(r, f) is None]
    vals = []
    for fill in itertools.product((0, 1), repeat=len(slots)):
        filled = {rid: [dict(ref=r.ref, m=r.m, d=r.d) for r in rs] for rid, rs in rules.items()}
        for (rid, i, f), v in zip(slots, fill):
            filled[rid][i][f] = v
        comp = {rid: [Residue(**x) for x in rs] for rid, rs in filled.items()}
        p = point_delta(comp)
        if p is not None:
            vals.append(p)
    return (min(vals), max(vals)) if vals else (None, None)


def test_complete_data_bounds_collapse_to_point():
    rules = {"R1": [Residue(1, 1, 0), Residue(1, 0, 1), Residue(0, 1, 1)], "R2": [Residue(1, 1, 1)]}
    b = delta_bounds(rules)
    assert b["low"] == b["high"] == pytest.approx(point_delta(rules)) == 0.0


def test_unresolved_reference_changes_denominator():
    # A confirmed tie plus an unresolved residue that mutation alone detects: including it raises Delta.
    rules = {"R1": [Residue(1, 1, 1), Residue(None, 1, 0)]}
    b = delta_bounds(rules)
    assert (b["low"], b["high"]) == (0.0, 0.5)


def test_rule_with_no_positive_is_not_zero_recall():
    rules = {"R1": [Residue(1, 1, 0)], "R2": [Residue(0, 0, 0), Residue(0, 1, 0)]}
    b = delta_bounds(rules)
    assert b["low"] == b["high"] == 1.0 and b["rules_without_positives"] == 1


@pytest.mark.parametrize("seed", range(300))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    pick = lambda: rng.choice((0, 1, None, 1, 0))
    rules = {f"R{k}": [Residue(pick(), pick(), pick()) for _ in range(rng.randint(1, 3))]
             for k in range(rng.randint(1, 3))}
    n_unknown = sum(getattr(r, f) is None for rs in rules.values() for r in rs for f in ("ref", "m", "d"))
    if n_unknown > 11:
        pytest.skip("enumeration too large")
    lo, hi = brute(rules)
    b = delta_bounds(rules)
    if lo is None:
        assert b["low"] is None and b["high"] is None
    else:
        assert b["low"] == pytest.approx(lo) and b["high"] == pytest.approx(hi)
