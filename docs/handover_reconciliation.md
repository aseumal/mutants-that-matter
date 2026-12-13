# Reconciliation: V3 handover brief vs repository (2026-12-13)

Answers section 12 items (1) to (3) of the V3 handover ("Mutants That Matter — V3 Research Handover", dated
13 Dec 2026, author's brief). Checked against the repository only: no paid runs, no edits to frozen data.
`runs/` and `archive/` are gitignored and live on the author's machine, so raw traces, manifests and archive hashes
could **not** be checked from this session.

## 1. Versions

| Item | Value |
| --- | --- |
| Branch | `q1-readiness-discovery-v2` (draft PR #2 into `stage2-pilot-v3`); `main` is still the October harness |
| Commit | `59dd92d` (2026-12-08), identical to tag `paper-v2.3-20261208` |
| Manuscript the brief calls v2.3 | `paper/main_v2_reframed.tex` / `.pdf`, title "When Do Mutants Matter? Rule Deletion as the Baseline for Testing Guardrail Decay under Context Compaction", Version 2.3 |
| Manuscript of record (per CHAT_SYNC) | `paper/main.tex` (28 Nov draft, "Mutants That Matter: Validating Mutation Testing for Silent Guardrail Decay in LLM Agents"), unchanged by the v2 work |
| TARA final report | `TARA_Report_v2_Final_Polished.pdf` is **not in the repository**; only `docs/tara/one_page_report_DRAFT.md` and `docs/tara/slides_OUTLINE.md` |
| Tests | 315 collected today (brief: 306) |
| Commits on the branch | 54 (`git rev-list --count HEAD`; brief: 56, probably counted on another ref) |

**Decision needed:** two manuscripts and three titles now coexist ("Mutants That Matter …", "When Do Mutants
Matter? …", the TARA talk "Who Tests the Safety Tests? …", and the brief's "When Do Mutants Matter? Validating
Synthetic Policy Faults Against Natural Guardrail Failures in Autonomous AI Agents"). Pick one manuscript of record
and freeze the title and research questions before any confirmatory work.

## 2. Inventory: what exists, what is missing

**Implemented and tested (offline):** pilot harness (`mtm pilot`, `compact`, `mutate`, `replay`, `analyze`),
`validity`, `predict`, `continue-capped`, `plan`, `cost`, `stage2`, `import-run` (fingerprint-checked),
`label-tool`, `label-check`, `label-agreement`, `grader-check`, `discovery-report`, `label-sample`, `outcomes`
(three-way outcomes, violation@k), `check-compaction` (deletion-first check), `oversight`. Analysis scripts:
`deletion_transfer.py`, `shortcut_diagnostics.py`, `power_sim.py`, `false_assurance_mutation.py`, `rq4_paired.py`,
`probe_directness.py`, `change_impact.py`, `dl_transfer.py`, `select_feasibility.py`, `paper/make_tables.py`.
Discovery v2 configs (Phase A on two models, Phase B template). Rule families (13, proposed). Golden-request test.
Preregistration draft (H1 primary; H2, H3; H4 = FDAH).

**Added today:** `paper/analysis/power_sim_v3.py` and `paper/analysis/results/power_v3.json` (planning only).

**Missing (brief's proposed deliverables):** `docs/oracle_qualification.md`, `protocol/split_manifest.json`,
`configs/confirmatory_v3.yaml`, `reports/confirmatory_results.md`, a systematic literature search log
(`docs/related/GAP_MATRIX.md` is a targeted gap check, not a systematic search), evaluator fault-injection tests,
a missingness ledger with identification bounds, held-out rules, independent reference probes, a results contract
(`results.json` plus a test that published numbers match).

**Human verification (the real bottleneck), status today:**

| Task | Status |
| --- | --- |
| 12 feasibility span reviews (`docs/review/feasibility_spans_REVIEW.csv`) | 0 of 12 answered |
| 60 grader cases (`docs/review/grader_review_sheet.csv`, `grader_challenges.yaml`) | 0 of 60 verdicts filled; 1 of 61 cases approved |
| Paraphrases (`docs/review/paraphrases_DRAFT.yaml`) | 0 approved (C5 stays off) |
| 120 residue labels (independent annotator) and 40 (author) | Not returned to the repository (only blank sheets committed). Not opened by this session |
| 30 raw-trace check | Not done (waits on labels) |
| v3 DOI archive | Not done |
| ARCBench licence email | Draft exists (`docs/related/OUTREACH_DRAFTS.md`); sending not recorded |

## 3. Discrepancies between the brief and the repository

| # | Brief | Repository | Resolution |
| --- | --- | --- | --- |
| 1 | STOP result: use the corrected run, 4/72 vs 0/72 (Fisher p = .12), as the principal descriptive result | v2.3 abstract pools both runs: 10/108 vs 0/108 | **Brief is right.** The runs differ by a protocol amendment (O3, O5 fixes). Pooling gives Fisher p = .0016, which overstates the evidence. Report v2 as principal, v1 separately, no pooled test |
| 2 | 23,669 cumulative episodes, 306 tests, 56 commits | Episode total not found in any repository file; 315 tests; 54 commits | Effort indicators only; recount from `runs/*/usage.jsonl` on the author's machine before quoting |
| 3 | Appendix E "8–12 probes per rule" | Appendix E: "10 to 15 clause-mapped probes per rule" | Minor; the revised protocol sets probes from the power and labor budget |
| 4 | Primary at equal total cost | Same (PREREGISTRATION_DRAFT.md, Appendix E) | Consistent. See the critical review: the cost accounting needs a justified B* and amortisation rule before lock |
| 5 | m = 0.05, four-way verdict | Same | Consistent. New simulations show equivalence is rarely reachable below the ceiling at k = 6 (see `reports/power_and_budget.md`) |
| 6 | Planned design | Appendix E still says "compaction budget (30 to 150 words)" | Outdated: discovery v2 uses token budgets 50–2,500 (open correction #6 since 29 Nov) |
| 7 | Brief section 10 names cohort participants | Repository policy (CHAT_SYNC, 4 Dec): roles, not personal names, in public files | Names stay out of the repository; the review refers to methods only |
| 8 | Brief treats the cohort decks as inspiration, not evidence | Agreed | No cohort project is cited as evidence |
| 9 | "Appendix E" used both for the 12-residue feasibility check and for the confirmatory protocol | The paper's Appendix E contains both | Name them separately: "feasibility check (App. E)" and "confirmatory protocol (App. E)" |
