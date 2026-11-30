# Fault-Distribution Alignment Hypothesis (FDAH)

Status: **proposed secondary, explanatory hypothesis**, 2026-11-29. It does not replace or change the primary confirmatory contrast, Δ(B) = U_M(B) − U_D(B): mutation-guided against deletion-guided held-out detection at equal total cost, rule-weighted, with the four-way verdict. If the author approves it, it replaces H4 in `PREREGISTRATION_DRAFT.md` (proposed text in section 6).

## 1. Statement

> The closer the distribution of semantic damage in a set of synthetic policy faults is to the distribution of semantic damage in real compaction residues, the higher that set's (a) behavioral fidelity, (b) predictive transfer to real residues, and (c) practical testing utility.

It is explanatory: it offers one reason why a mutant set might or might not help, so that a null or negative primary result can be interpreted. A supported FDAH does not show that mutation-guided testing beats deletion-guided testing; only H1 can show that.

## 2. Why it is plausible (post hoc, from the pilot)

In the pilot, real harmful residues were mostly deletion-like in behavior (27 of 33). The rule-based decay operators (`weaken_modal`, `hedge`, `add_exception`) rarely changed behavior. A classifier trained only on mutants did not transfer to real residues (AUROC 0.43), and adding rule-deletion examples to training helped most models (up to about 0.68 to 0.70).

This pattern is consistent with FDAH: the training faults did not look like the real ones. But it was observed after the fact, the residue damage was never annotated (0 of 120 labels), and behavioral "deletion-like" is not semantic deletion. **The pilot motivates FDAH; it does not test it.**

## 3. Measures (implemented in `mtm/alignment.py`)

Both distributions come from the **same blinded annotation** (label schema v2). It is applied to residues and to a random sample of mutants, mixed together, by annotators who see neither which item is a mutant nor any replay outcome. A mutant's damage is what the annotators record, not its operator name.

| Measure | Definition | Better alignment |
| --- | --- | --- |
| `jsd_state` | Jensen–Shannon divergence (base 2, range 0 to 1) between semantic-state distributions: intact, partially degraded, contradicted, deleted, ambiguous | lower |
| `jsd_damage_type` | JSD between `damage_type` distributions | lower |
| `tv_obligation_strength`, `tv_scope`, `tv_exceptions` | total variation per semantic dimension | lower |
| `coverage_damage_type` | share of residue mass whose damage type also occurs among the mutants | higher |
| `excess_damage_type` | share of mutant mass on damage types never seen in residues | lower |

**Unit of analysis: the rule** (`alignment.by_rule`), pooled across settings within a model, with intervals that resample whole rules (`rule_bootstrap_spearman`).

## 4. Relationships to test

| FDAH part | Outcome, per rule | Source |
| --- | --- | --- |
| (a) behavioral fidelity | Excess coupling over the difficulty-aware chance baseline; mean Ochiai; matched-context paired violation-probability difference between the mutant and the natural residue | Stage 2 matched replay |
| (b) predictive transfer | Held-out AUROC and AUPRC of a classifier trained on mutants and scored on that rule's real residues (leave one rule out), with frozen baselines (keyword recall, closest-sentence similarity) | `mtm predict`, `paper/analysis/dl_transfer.py`, on NEW data only |
| (c) practical utility | Rule-level difference in held-out detection between mutation-guided and deletion-guided selection at equal total cost, and discordant detections | the confirmatory study |

**Primary FDAH test (secondary to H1).** The Spearman correlation across rules between `jsd_damage_type` and each outcome, with a 95% interval from a whole-rule bootstrap. The prediction is negative for (a) to (c), since lower divergence should mean better fidelity, transfer and utility. Three outcomes are tested, so report all three and adjust with Holm. No outcome is chosen after the fact.

**Manipulation check (stronger than correlation).** For (b), build training sets from the same mutant pool, mixed in fixed proportions so their alignment with a development residue distribution varies (for example 0%, 25%, 50%, 75% and 100% deletion-like annotated items), at equal size. Then test whether held-out transfer tracks alignment. This separates alignment from mutant quantity and operator identity.

## 4b. Measurement rules (added 2026-11-30, after review)

- **One primary FDAH outcome, fixed now:** (a) behavioral fidelity. Predictive transfer (b) and incremental utility (c) are secondary FDAH outcomes. They are reported in full, Holm-adjusted among themselves, and never promoted after the fact.
- **Single-class rules:** a rule whose residues all induce violations, or none do, has an undefined per-rule AUROC (`alignment.rule_auroc` returns None). It is listed as excluded from (b), with the reason, and never set to 0.5 or dropped silently.
- **Sparse distributions:** a rule enters the FDAH analysis only with at least 5 labelled residues and 3 labelled mutants (`alignment.eligible_rules`). Every excluded rule and its reason is reported, and each rule's n is shown next to its divergence.
- **Missing labels:** rows without a usable semantic label are counted per rule and reported. A sensitivity analysis treats them as `ambiguous`.
- **Shared trajectories:** residues from the same compaction trajectory are dependent. Intervals resample whole rules, which carries the trajectories nested in them; a two-stage bootstrap (rules, then trajectories within rule) is a planned sensitivity check.
- **Alignment versus operator identity:** a raw correlation across rules cannot separate alignment from which operators a rule happens to get. The fixed-proportion manipulation holds the operator set constant and varies only the mixture, and is the controlled test of the transfer part.

## 5. Threats

- **Shared measurement.** One annotation produces both distributions. Blinding and mixing reduce, but do not remove, shared annotator bias, so report kappa separately for mutants and residues.
- **Deletion dominates.** If almost all residues are deleted, alignment reduces to "how many deletion-like mutants", which is trivially related to the deletion baseline. Report FDAH within the enriched partial-damage sample as well as the representative one.
- **Few rules.** Rule-level correlations with 12 to 20 rules are imprecise. Treat FDAH as explanatory, give intervals, and make no claim of absence from a null result.
- **Operator confounding.** Operators differ in many ways beyond damage type. The manipulation check addresses this for transfer only.

## 6. Proposed replacement for H4 in the preregistration draft

> **H4 (secondary, explanatory; FDAH).** Across rules, closer alignment between the annotated semantic-damage distribution of a mutant set and that of real residues (lower Jensen–Shannon divergence over damage types) is associated with higher behavioral fidelity, higher held-out predictive transfer, and higher incremental utility. Tested by rule-level Spearman correlations with whole-rule bootstrap intervals, Holm-adjusted across the three outcomes, plus a fixed-proportion manipulation of training-set alignment for transfer. H4 does not modify H1 or its decision rule.
