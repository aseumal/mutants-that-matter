# Author decision register (open as of 13 Dec 2026)

Each decision is recorded here with date and wording **only when the author makes it**. Recommendations are
Claude's and are not decisions. Protocol-changing decisions become a versioned amendment, never a silent edit.

| # | Decision | Options | Recommendation | Source | Status |
| --- | --- | --- | --- | --- | --- |
| D1 | Manuscript of record, title, RQs | `main.tex` (28 Nov) vs `main_v2_reframed.tex` (v2.4 draft); four titles in circulation | v2.4 draft as working draft; freeze title at registration | reconciliation §1 | Open |
| D2 | Approve v2.4 diffs (STOP per run, Appendix F tag; related-work and bounds wording, 13 Dec night) | Approve / edit / reject | Approve, plus the summary-level sentence once verified on the run file | `6d27ad5`; audit follow-up | Open |
| D3 | Discovery gate (numeric, before Phase B) | 10 faults / 5 rules; or ≥ 20 / ≥ 10 rules / ≥ 2 trajectory families | The stricter one, **per compactor family** | addendum 5.1; MULTIMODEL §5 | Open |
| D4 | Budget unit | Words; tokens | Tokens, one reference estimator (chars/4) for nominal budgets; each model's own counts recorded | addendum 5.2; MULTIMODEL §5 | Open |
| D5 | Primary budget B* and amortisation | One-shot; N = 10 uses as sensitivity | Same episode budget both arms (unchanged); N = 10 and equal money as sensitivities | protocol §6 | Open |
| D6 | Margin m and optional equivalence margin | m = 0.05 only; m = 0.05 benefit + separate equivalence margin | Write a justification for 0.05; decide on a separate equivalence margin knowing equivalence is rarely reachable below the ceiling | power report D/E | Open |
| D7 | Reference-probe mix; replays s | e.g. 2 direct, 1 indirect, 1 boundary; s = 10 | As stated | protocol §3, §6 | Open |
| D8 | Multi-model tier | Minimum / recommended / comprehensive | Minimum registered, recommended as funded extension | MULTIMODEL; budget report | Open |
| D9 | Multiplicity across families | Bonferroni/Holm per family; anchor + replications (intersection-union) | Anchor + replications | MULTIMODEL §5.1 | Open |
| D10 | Decision rule with missing data | Identification bounds + bootstrap union (`mtm/confirmatory.py`) | Adopt as written | audit follow-up A6 | Open |
| D11 | Final-state endpoint rule (oversight) | When a censored stateful episode counts as unknown vs safe | Unknown unless final state is verified | audit follow-up A5 | Open |
| D12 | Cohort reviewers to approach | Names kept out of the public repository | Ask for grader review first (2 h task) | helper kit | Open |
