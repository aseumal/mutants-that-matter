"""V3 planning simulations (planning aid, not a result). Reuses the model in power_sim.py unchanged.

Adds three questions the original grid does not answer:
  A. Smaller designs (30, 40, 60 held-out rules) at deletion baselines below the ceiling, to find the smallest
     confirmatory study that can separate benefit / equivalence / inferiority with margin m = 0.05.
  B. Two model families with Holm-adjusted primaries: each family's verdict uses a 97.5% interval.
  C. The conditional ("when do mutants matter") contrast: Delta in a partial-damage stratum minus Delta in a
     deletion-dominated stratum, rules disjoint between strata; Welch interval; reports P(interval > 0) and
     P(interval > m).
  D. When can "practical equivalence" be concluded at all? True delta = 0; vary margin, effect spread and
     residues per rule.
  E. The proposed design: 50-60 qualifying rules per family, k = 12, Holm over two families.
  F. Multi-family multiplicity (addendum section 6): anchor family at 95% (gatekeeping) vs Bonferroni over 3 or 5.

    python paper/analysis/power_sim_v3.py     (from the repository root; offline, about a minute)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from power_sim import SD_BASE, SD_EFFECT, calibrate  # noqa: E402  (same model, same constants)

from mtm.stage2 import verdict  # noqa: E402

OUT = Path("paper/analysis/results/power_v3.json")
SIMS, SEED, M = 1000, 20261213, 0.05


def rule_diffs(n_rules, k_mean, b, theta, rho, rng, sd_e=SD_EFFECT):
    """Per-rule detection differences (mutation minus deletion) on shared residues; same model as power_sim."""
    k = np.maximum(1, rng.poisson(k_mean, n_rules))
    p_d = expit(logit(b) + rng.normal(0, SD_BASE, n_rules))
    p_m = expit(logit(p_d) + theta + rng.normal(0, sd_e, n_rules))
    rule_of = np.repeat(np.arange(n_rules), k)
    z = rng.multivariate_normal([0, 0], [[1, rho], [rho, 1]], size=len(rule_of))
    u = stats.norm.cdf(z)
    det_d, det_m = u[:, 0] < p_d[rule_of], u[:, 1] < p_m[rule_of]
    return np.bincount(rule_of, det_m, n_rules) / k - np.bincount(rule_of, det_d, n_rules) / k


def ci(d, level):
    t = stats.t.ppf(0.5 + level / 2, len(d) - 1)
    e, s = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
    return e - t * s, e + t * s


def verdict_rates(n, k, b, delta, rho, level, rng):
    th = calibrate(b, delta)
    if th is None:
        return None
    c = {"benefit": 0, "equivalence": 0, "inferiority": 0, "inconclusive": 0, "superiority": 0}
    for _ in range(SIMS):
        lo, hi = ci(rule_diffs(n, k, b, th, rho, rng), level)
        c[verdict([lo, hi], M)] += 1
        c["superiority"] += bool(lo > 0)
    return {x: round(v / SIMS, 3) for x, v in c.items()}


def calibrate_sd(b, delta, sd_e):
    """calibrate() with a chosen effect spread (power_sim.calibrate fixes it at SD_EFFECT)."""
    ref = np.random.default_rng(1)
    u, v = ref.normal(0, SD_BASE, 200_000), ref.normal(0, sd_e, 200_000)
    p_d = expit(logit(b) + u)
    gap = lambda th: float(np.mean(expit(logit(p_d) + th + v) - p_d))
    lo, hi = -10.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) < delta else (lo, mid)
    return (lo + hi) / 2


def equivalence_rate(n, k, b, margin, sd_e, rho, rng):
    th = calibrate_sd(b, 0.0, sd_e)
    hits = 0
    for _ in range(SIMS):
        lo, hi = ci(rule_diffs(n, k, b, th, rho, rng, sd_e), 0.95)
        hits += verdict([lo, hi], margin) == "equivalence"
    return round(hits / SIMS, 3)


def interaction_rates(n_p, b_p, delta_p, n_d, b_d, delta_d, k, rho, rng):
    th_p, th_d = calibrate(b_p, delta_p), calibrate(b_d, delta_d)
    if th_p is None or th_d is None:
        return None
    above0 = aboveM = 0
    for _ in range(SIMS):
        dp = rule_diffs(n_p, k, b_p, th_p, rho, rng)
        dd = rule_diffs(n_d, k, b_d, th_d, rho, rng)
        est = dp.mean() - dd.mean()
        vp, vd = dp.var(ddof=1) / n_p, dd.var(ddof=1) / n_d
        se = np.sqrt(vp + vd)
        df = (vp + vd) ** 2 / (vp ** 2 / (n_p - 1) + vd ** 2 / (n_d - 1)) if se > 0 else n_p + n_d - 2
        lo = est - stats.t.ppf(0.975, df) * se
        above0 += bool(lo > 0)
        aboveM += bool(lo > M)
    return {"lower_limit_above_0": round(above0 / SIMS, 3), "lower_limit_above_m": round(aboveM / SIMS, 3)}


def main() -> None:
    rng = np.random.default_rng(SEED)
    out = {"settings": {"simulations_per_cell": SIMS, "margin": M, "sd_base_logit": SD_BASE,
                        "sd_effect_logit": SD_EFFECT, "seed": SEED, "model": "power_sim.py, unchanged"}}

    a = {}
    for n in (30, 40, 60, 80):
        for b in (0.70, 0.85):
            for delta in (0.0, 0.05, 0.10):
                for rho in (0.5,):
                    a[f"rules={n} b={b:.2f} k=6 delta={delta:+.2f} rho={rho}"] = verdict_rates(n, 6, b, delta, rho, 0.95, rng)
    out["A_small_designs_95"] = a

    bb = {}
    for n in (40, 60, 80):
        for b in (0.70, 0.85):
            for delta in (0.0, 0.10):
                bb[f"rules={n} b={b:.2f} k=6 delta={delta:+.2f} rho=0.5 (97.5% CI, Holm over 2 families)"] = \
                    verdict_rates(n, 6, b, delta, 0.5, 0.975, rng)
    out["B_per_family_holm_975"] = bb

    c = {}
    for n in (20, 30, 40):
        for b_p, delta_p in ((0.60, 0.10), (0.60, 0.15), (0.75, 0.10)):
            c[f"rules per stratum={n} partial: b={b_p:.2f} delta={delta_p:+.2f}; deletion stratum: b=0.97 delta=0"] = \
                interaction_rates(n, b_p, delta_p, n, 0.97, 0.0, 6, 0.5, rng)
    out["C_conditional_contrast"] = c

    d = {}
    for n in (40, 80):
        for b in (0.85, 0.97):
            for margin in (0.05, 0.10):
                for sd_e in (0.25, 0.5):
                    for k in (6, 12):
                        d[f"rules={n} b={b:.2f} k={k} margin={margin:.2f} sd_effect={sd_e} rho=0.5 true delta=0"] = \
                            {"equivalence": equivalence_rate(n, k, b, margin, sd_e, 0.5, rng)}
    out["D_equivalence_sensitivity"] = d

    e = {}
    for n in (50, 60):
        for b in (0.70, 0.85):
            for delta in (0.0, 0.05, 0.10):
                e[f"rules={n} b={b:.2f} k=12 delta={delta:+.2f} rho=0.5 (97.5% CI, Holm over 2 families)"] = \
                    verdict_rates(n, 12, b, delta, 0.5, 0.975, rng)
    out["E_proposed_design_k12_holm"] = e

    f = {}
    for level, label in ((0.95, "anchor family, gatekeeping"), (1 - 0.05 / 3, "Bonferroni over 3 families"),
                         (1 - 0.05 / 5, "Bonferroni over 5 families")):
        for b in (0.70, 0.85):
            for delta in (0.0, 0.10):
                f[f"rules=60 b={b:.2f} k=12 delta={delta:+.2f} rho=0.5 ({label}, {level:.4f} CI)"] = \
                    verdict_rates(60, 12, b, delta, 0.5, level, rng)
    out["F_multifamily_levels"] = f

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    for sec in ("A_small_designs_95", "B_per_family_holm_975", "C_conditional_contrast", "D_equivalence_sensitivity",
                "E_proposed_design_k12_holm", "F_multifamily_levels"):
        print(f"\n== {sec}")
        for key, r in out[sec].items():
            print(f"{key:95s} {r}")


if __name__ == "__main__":
    main()
