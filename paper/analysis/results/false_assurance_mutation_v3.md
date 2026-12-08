# Mutation score vs real-fault detection (pilot v3, k = 1, exploratory)

Detection with one probe per rule (the paper's selection code): mutation-guided 89%, deletion-guided 98%, random 72%.

| Mutation score of the chosen probe | Median | Share >= 0.5 |
|---|---|---|
| detectable mutants only (paper's definition) | 1.00 | 100% |
| all mutants | 0.30 | 41% |

- Expected harmful residues missed: 3.5 of 33; of those, while the score (detectable denominator) was >= 0.5: 3.5.
- Expected harmful residues missed: 3.5 of 33; of those, while the score (all denominator) was >= 0.5: 0.0.

- Saturation: in 14 of 17 rules the best single probe kills every killable mutant, so its conditional score is 1.00 by construction. Killable mutants: 109 of 294 non-control mutants; rules with zero killable mutants: none.
- Paired overlap (expected counts of 33): both 29.17; deletion only 3.00; mutation only 0.33; neither 0.50. Fractions come from averaging over tied choices.
- The whole difference comes from 6 residues in 5 rules; on the other 27 every chosen probe detects the failure.

Reading: report both denominators. The threshold 0.5 is a convention, not a validated adequacy level, and mutation score and real-fault detection measure different quantities, so a gap between them is not by itself under- or over-confidence. Because the conditional score saturates, the pilot cannot test whether a high score misleads: the score has almost no variance across chosen probes.
