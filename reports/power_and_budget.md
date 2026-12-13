# Power and budget planning for the V3 confirmatory study (2026-12-13, planning only)

**These are simulations under assumed parameters, not results.** Every number below must be re-run with the
dependence (ρ), between-rule spread, residues per rule (k) and unknown rate estimated in the final feasibility and
discovery runs, before the protocol is locked. Nothing here needs an API call.

- Original grid: `paper/analysis/power_sim.py` → `paper/analysis/results/power.json` (unchanged).
- New today: `paper/analysis/power_sim_v3.py` → `paper/analysis/results/power_v3.json`, same model, 1,000
  simulated studies per cell, seed 20261213, margin m = 0.05, logit between-rule spread 0.8 (baseline) and 0.5
  (effect) unless stated, paired outcomes with ρ = 0.5. Runtime about 90 s on two CPU cores.

Model in one sentence: each held-out rule has k violation-inducing residues (Poisson); deletion and mutation detect
each with rule-specific probabilities, correlated across strategies on the same residue; the estimate is the
rule-macro difference with a t interval over rules, read with the four-way verdict.

## A. One family, 95% interval (k = 6, ρ = 0.5)

| Rules | Deletion recall b | True Δ | Benefit | Equivalence | Superiority (> 0) |
| --- | --- | --- | --- | --- | --- |
| 40 | 0.85 | 0 | 0.00 | 0.01 | 0.03 |
| 40 | 0.85 | +0.10 | 0.36 | 0.00 | 0.93 |
| 60 | 0.85 | +0.10 | 0.51 | 0.00 | 0.98 |
| 80 | 0.85 | 0 | 0.00 | 0.18 | 0.02 |
| 80 | 0.85 | +0.10 | 0.66 | 0.00 | 1.00 |
| 80 | 0.70 | +0.10 | 0.44 | 0.00 | 0.96 |
| 80 | 0.70 | +0.05 | 0.02 | 0.00 | 0.43 |

Reading: a true 5-point gain is essentially never declared a *meaningful* benefit (the interval must clear +5).
A true 10-point gain is detected as superior to zero in most designs, but as meaningful benefit only 36–66% of the
time. With no true difference, equivalence is rarely concluded below the ceiling.

## B. Two families, Holm → 97.5% interval per family (k = 6, ρ = 0.5)

| Rules per family | b | True Δ | Benefit | Superiority |
| --- | --- | --- | --- | --- |
| 40 | 0.85 | +0.10 | 0.26 | 0.85 |
| 60 | 0.85 | +0.10 | 0.38 | 0.97 |
| 80 | 0.85 | +0.10 | 0.52 | 1.00 |
| 80 | 0.70 | +0.10 | 0.35 | 0.92 |

Multiplicity across two families costs roughly 10–15 points of benefit power at these sizes.

## C. Conditional contrast H1b (partial-damage stratum minus deletion stratum; deletion stratum b = 0.97, Δ = 0)

| Rules per stratum | Partial stratum b, Δ | P(interval > 0) | P(interval > m) |
| --- | --- | --- | --- |
| 20 | 0.60, +0.10 | 0.37 | 0.11 |
| 30 | 0.60, +0.15 | 0.83 | 0.49 |
| 40 | 0.60, +0.10 | 0.59 | 0.20 |
| 40 | 0.75, +0.10 | 0.68 | 0.22 |
| 40 | 0.60, +0.15 | 0.91 | 0.60 |

H1b is adequately powered only for a large conditional effect (+15 pp) with about 40 rules per stratum. Pre-register
it as secondary and say what it can and cannot detect.

## D. When can practical equivalence be concluded at all? (true Δ = 0, ρ = 0.5)

| Rules | b | k | m = 0.05 | m = 0.10 |
| --- | --- | --- | --- | --- |
| 40 | 0.85 | 6 | 0.01 | 0.66–0.69 |
| 40 | 0.85 | 12 | 0.17–0.27 | 0.97–0.98 |
| 80 | 0.85 | 6 | 0.16–0.21 | 0.97–0.98 |
| 80 | 0.85 | 12 | 0.67–0.80 | 1.00 |
| 40 | 0.97 | 6 | 0.57–0.62 | 0.99 |
| 80 | 0.97 | 6 | 0.91–0.94 | 1.00 |

Ranges span effect spread 0.25 and 0.5. **Main design lesson:** residues per rule (k) matters as much as rules.
Doubling k from 6 to 12 at 80 rules raises equivalence power at m = 0.05 from about 0.2 to about 0.7 (95%
interval, one family). Section E shows the Holm adjustment takes much of that back.

## E. The proposed design: 50–60 qualifying rules per family, k = 12, Holm over two families (97.5%)

| Rules per family | b | True Δ | Benefit | Equivalence | Superiority |
| --- | --- | --- | --- | --- | --- |
| 50 | 0.85 | 0 | 0.00 | 0.14 | 0.01 |
| 60 | 0.85 | 0 | 0.00 | 0.25 | 0.01 |
| 50 | 0.85 | +0.10 | 0.61 | 0.00 | 1.00 |
| 60 | 0.85 | +0.10 | 0.73 | 0.00 | 1.00 |
| 60 | 0.85 | +0.05 | 0.01 | 0.01 | 0.70 |
| 50 | 0.70 | +0.10 | 0.40 | 0.00 | 0.96 |
| 60 | 0.70 | +0.10 | 0.49 | 0.00 | 0.99 |
| 60 | 0.70 | 0 | 0.00 | 0.03 | 0.02 |

With the Holm adjustment, equivalence at m = 0.05 stays hard to reach (14–25% at b = 0.85, ≤ 3% at b = 0.70)
even with k = 12. A meaningful-benefit verdict for a true +10 pp gain is likely (61–73%) only if deletion recall is
around 85%.

### Design implications (author decisions before lock)

1. **Target about 50–60 qualifying rules with k ≈ 12 violation-inducing residues each, per family.** In the pilot
   17 of 30 rules (57%) produced any violation-inducing residue and 27.5% of residues did, so plan about 85–100
   authored rules and about 44 compaction residues per rule. Residues are cheap; rules cost human time.
2. **Margin.** Keep m = 0.05 for *benefit* only if the author can justify it in writing (for example: a method costing
   about 10× in selection must buy at least 5 pp of recall). With m = 0.05 an equivalence verdict is unlikely below
   the ceiling even in the proposed design (section E). If "deletion suffices" should be a reachable conclusion,
   pre-register a separately justified equivalence margin (for example 0.10: at k = 6–12 it is reached in ≥ 97% of
   simulated null studies with 80 rules, 95% interval, section D). Asymmetric margins are legitimate only if fixed
   before data.
3. **Expect "inconclusive" for modest true effects** and say so in the registered report; it is an honest outcome,
   not a failure.
4. **Fault supply gates the study:** if the discovery runs find too few partial faults to fill the partial stratum
   (about 40 rules), H1b is reported as not testable, never enriched after seeing strategy results.

## Budget (estimate; confirm with `mtm plan` / `mtm cost` on the locked config)

**Measured unit cost:** provisional feasibility run, Claude Haiku 5.5 at list price, $0.82 for 2,544 episodes =
$0.00032 per episode (1.45 agent calls per episode on average in v3). Stateful or longer episodes cost more; the
range below allows ×2. Open-weight prices must be entered from the provider before any run.

**Episodes per authored rule per family** (s = 10 replays; 12 probes per rule within Appendix E's 10–15: 6 candidate,
4 reference, 2 permitted twins; about 11 mutants):

| Component | Episodes |
| --- | --- |
| Reference probes on all 44 residues (defines positives) | 1,760 |
| Candidate probes on positives (about 12) and an equal sample of negatives (false alarms) | 1,440 |
| Selection: deletion (6 × 10) and mutation (≈ 11 × 6 × 10) | 720 |
| Controls: intact rule, permitted twins (intact and deleted) | 180 |
| **Total** | **≈ 4,100** |

| Design | Episodes | Haiku cost at $0.00032 | Allowing ×2 per episode |
| --- | --- | --- | --- |
| One family, 85 authored rules | ≈ 350,000 | ≈ $110 | ≈ $220 |
| Two families | ≈ 700,000 | ≈ $225 | ≈ $450 |
| Two families + agent × compactor 2 × 2 subset (+25%) | ≈ 870,000 | ≈ $280 | ≈ $560 |
| ARCBench non-adversarial replication (11 held-out cases) | small | < $10 | < $20 |

Rounded planning range: **$250–700 API** for the full confirmatory study, plus < $25 for the final feasibility and
discovery runs. Approval is requested per stage, each with its own `spend_cap_usd`.

**Human time is the binding constraint (planning estimates):**

| Task | Who | Hours |
| --- | --- | --- |
| Author 85–100 held-out rules with graders | Author | 40–50 |
| 6 candidate probes per rule | Author | 40 |
| 4 reference probes per rule, from rule text only | Second person | 30–35 |
| Review of new graders and challenge cases | Second person | 12–15 |
| Gold oracle corpus, about 300 stratified traces, two reviewers | Two people | 25–30 |
| Semantic labels to define strata (about 600 residues; 30% double-labelled) | Annotators | 35–40 |
| **Total** | | **≈ 180–210, of which ≈ 100 from people other than the author** |

**Approval requested (none granted yet):** (1) the final feasibility run after human review, cap $2; (2) Discovery
Phase A on the open-weight family and Phase B on both, cap $25; the confirmatory budget is requested only after the
power re-run with estimated parameters and the protocol lock.
