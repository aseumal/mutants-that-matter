# Power and budget for the multi-model design (planning only, 13 Dec 2026)

Simulations, not results. Same model and assumptions as `reports/power_and_budget.md`; new section F in
`paper/analysis/power_sim_v3.py` → `paper/analysis/results/power_v3.json`. Re-run with feasibility estimates before
lock. **No spend is requested by this document beyond the approval checkpoints in section 4.**

## 1. Power: multiplicity across agent families (60 qualifying rules, k = 12, ρ = 0.5)

| Testing scheme | Interval | b = 0.85, Δ = +0.10: benefit | b = 0.70, Δ = +0.10: benefit | b = 0.85, Δ = 0: equivalence |
| --- | --- | --- | --- | --- |
| Anchor family only (gatekeeping; others are replications) | 95% | 0.81 | 0.58 | 0.45 |
| Bonferroni over 3 families | 98.3% | 0.65 | 0.42 | 0.17 |
| Bonferroni over 5 families | 99% | 0.57 | 0.34 | 0.08 |

Superiority over zero stays ≥ 0.96 for Δ = +10 pp in every scheme. Under Δ = 0, false "superiority" stays ≤ 3%.
Equivalence at m = 0.05 remains hard below the ceiling in any multi-family scheme (see the margin decision).

## 2. Episodes and API cost per tier

Per cell (one agent × one compactor), the single-family design in `reports/power_and_budget.md`: about 85 authored
rules × 4,100 episodes ≈ 350,000 episodes. Per-episode cost scales the measured Haiku cost ($0.00032, provisional
feasibility run) by each model's listed price, assuming the same token mix (≈ 2,450 input and 150 output tokens per
episode, which reproduces the Haiku figure). Reasoning tokens bill as output, so closed "mini/Flash" models are run at
their lowest reasoning setting; the ×2 column allows for longer outputs and retries.

| Family (listed price, in / out per 1M) | Cost per episode |
| --- | --- |
| Claude Haiku 5.5 ($0.10 / $0.50) | $0.00032 |
| Qwen3.8 27B ($0.06 / ≤ $0.50, output price to verify) | ≈ $0.00022 |
| DeepSeek V4.1 Flash ($0.05 / $0.48) | ≈ $0.00020 |
| Llama 4 Maverick ($0.15 / $0.60) | ≈ $0.00046 |
| GPT-5.4 mini ($0.75 / $4.50) | ≈ $0.0025 |
| Gemini 3.8 Flash ($1.50 / $7.50 from 1 Jan 2027) | ≈ $0.0048 |

| Tier | Cells | Replay episodes | API estimate | Allowing ×2 |
| --- | --- | --- | --- | --- |
| Minimum | 5 | ≈ 1.75 M | ≈ $450 | ≈ $900 |
| Recommended | 9 | ≈ 3.15 M | ≈ $4,000 | ≈ $8,000 |
| Comprehensive | 13 | ≈ 4.55 M | ≈ $4,400 | ≈ $8,800 |

Compaction calls add < $20 per compactor family. Two closed-model agents (GPT, Gemini) are about 85% of the
recommended tier's cost. **Cost lever, not a default:** s = 5 instead of 10 replays in the closed-model cells halves
their cost but changes what "detected" means for those families; if used, it must be fixed before lock and recall
levels are then not comparable across families (within-family Δ still is).

## 3. Human hours (the binding constraint)

| Component | Scales with | Hours |
| --- | --- | --- |
| Held-out rules, graders, candidate probes, reference probes, grader review | Shared | ≈ 125–140 |
| Blind semantic strata labels (≈ 600 residues, 30% double) | Per compactor family | ≈ 35–40 each |
| Gold-corpus subsample (≈ 100 traces, two reviewers) | Per agent family | ≈ 8–10 each |

| Tier | Total | Of which people other than the author |
| --- | --- | --- |
| Minimum (2 compactors, 3 agents) | ≈ 230 | ≈ 120 |
| Recommended (3 compactors, 5 agents) | ≈ 285 | ≈ 160 |
| Comprehensive (4 compactors, 6 agents) | ≈ 330 | ≈ 195 |

## 4. Approval checkpoints (each needs the author's explicit yes and a `spend_cap_usd`)

1. **Qualification runs** on development rules, non-held-out families only (≈ 2,000 episodes per family): cap $5 for
   Claude, Qwen; $15 each for GPT, Gemini if the recommended tier is chosen.
2. **Discovery Phase A/B** per compactor family, gate evaluated on blind labels: cap $25 per compactor.
3. **Confirmatory**, after lock and registration: tier chosen by the author; cap set per cell; held-out family run last.
4. **ARCBench replication**: cap $20, after the licence is clarified.

## 5. Recommendation

Approve the **minimum tier** as the registered design, with GPT and Gemini as a pre-registered, separately funded
extension (recommended tier) that runs only if the minimum tier's labour is in place. It meets the addendum's
three-family requirement (closed and open weights, a held-out family, two compactors) for about $450–900 of API and
about 230 human hours, and keeps the primary test at full power.
