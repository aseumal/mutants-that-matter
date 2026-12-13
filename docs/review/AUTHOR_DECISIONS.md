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
| D8 | Multi-model tier | Minimum / recommended / comprehensive | Minimum registered, recommended as funded extension | MULTIMODEL; budget report | Open. 13 Dec: author asked to start the multi-model work; step 1 (Qwen) is in every tier, so it does not settle D8 |
| D9 | Multiplicity across families | Bonferroni/Holm per family; anchor + replications (intersection-union) | Anchor + replications | MULTIMODEL §5.1 | Open |
| D10 | Decision rule with missing data | Identification bounds + bootstrap union (`mtm/confirmatory.py`) | Adopt as written | audit follow-up A6 | Open |
| D11 | Final-state endpoint rule (oversight) | When a censored stateful episode counts as unknown vs safe | Unknown unless final state is verified | audit follow-up A5 | Open |
| D12 | Cohort reviewers to approach | Names kept out of the public repository | Ask for grader review first (2 h task) | helper kit | Open |
| D13 | Thinking for open-weight families | Off (`reasoning: none`); provider default; fixed low effort | Off: thinking bills as output and counts toward the harness's small `max_tokens`, so with it on replies are cut off and episodes become invalid. Report as a model setting; Haiku keeps low effort (thinking cannot be turned off there), so the families differ in this respect | MULTIMODEL_STEP1 §2 | **Decided 13 Dec 2026** (author: "Approved", in reply to the step-1 summary): as recommended |
| D14 | Serving pin for open-weight families | Pin one OpenRouter provider, fallbacks off; let OpenRouter route | Pin (DeepInfra for Qwen, re-checked before each run): routing can change weights' quantization between calls of one run | MULTIMODEL_STEP1 §2 | **Decided 13 Dec 2026** (author: "Approved", in reply to the step-1 summary): as recommended |
| D15 | Spend for multi-model step 1 | Approve caps (5 x $1 Phase A + $1 qualification = $6 cap; about $2 expected) / change / defer | Approve; send Ajay the one-line note first (he asked for the matched-context check before adding models) | MULTIMODEL_STEP1 §4 | **Decided 13 Dec 2026** (author: "Approved", in reply to the step-1 summary): as recommended |
