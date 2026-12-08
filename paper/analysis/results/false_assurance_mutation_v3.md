# False assurance of mutation score (pilot v3, k = 1, exploratory)

Rules with harmful residues and mutants: 17; harmful residues: 33.

| Probe chosen by | Harmful residues detected (expected) |
|---|---|
| highest mutation score | 89% |
| fails when the rule is deleted | 97% |

- Expected harmful residues **missed** by the mutation-guided probe: 3.5 of 33.
- Of those, missed while the chosen probe's mutation score was >= 0.50 (it looked adequate): 0.0.
- Chosen probes with mutation score >= 0.50: 7 of 17 rules (median score 0.30).

Reading (corrected after seeing the data): the expected 'false assurance' pattern does not appear. No missed harmful residue occurred while the chosen probe's mutation score looked adequate (>= 0.50). Instead mutation score was pessimistic: most chosen probes scored low (median above) yet caught most real failures, because subtle mutants (hedges, weakened modals) are rarely detected and pull the score down. So here mutation score understated how adequate the probes were. Exploratory: one model, direct probes, selection and evaluation share probes.
