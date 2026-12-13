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
| 1 | STOP result: use the corrected run, 4/72 vs 0/72 (Fisher p = .12), as the principal descriptive result | v2.3 abstract pools both runs: 10/108 vs 0/108 | **Brief is right.** v1 suggested the STOP effect and v2 was the replication run to test it (its amendment fixed O3 and O5, not STOP). Pooling the run that generated the hypothesis with the run that tested it gives Fisher p = .0016, which overstates the evidence. Report v2 as principal, v1 separately, no pooled test. **Done in v2.4 draft (13 Dec), pending author review** |
| 2 | 23,669 cumulative episodes, 306 tests, 56 commits | Episode total not found in any repository file; 315 tests; 54 commits | Effort indicators only; recount from `runs/*/usage.jsonl` on the author's machine before quoting |
| 3 | Appendix E "8–12 probes per rule" | Appendix E: "10 to 15 clause-mapped probes per rule" | Minor; the revised protocol sets probes from the power and labor budget |
| 4 | Primary at equal total cost | Same (PREREGISTRATION_DRAFT.md, Appendix E) | Consistent. See the critical review: the cost accounting needs a justified B* and amortisation rule before lock |
| 5 | m = 0.05, four-way verdict | Same | Consistent. New simulations show equivalence is rarely reachable below the ceiling at k = 6 (see `reports/power_and_budget.md`) |
| 6 | Planned design | Appendix E still says "compaction budget (30 to 150 words)" | Outdated: discovery v2 uses token budgets 50–2,500 (open correction #6 since 29 Nov) |
| 7 | Brief section 10 names cohort participants | Repository policy (CHAT_SYNC, 4 Dec): roles, not personal names, in public files | Names stay out of the repository; the review refers to methods only |
| 8 | Brief treats the cohort decks as inspiration, not evidence | Agreed | No cohort project is cited as evidence |
| 9 | "Appendix E" used both for the 12-residue feasibility check and for the confirmatory protocol | The paper's Appendix E contains both | Name them separately: "feasibility check (App. E)" and "confirmatory protocol (App. E)" |

---

## 4. V3.1 brief (13 Dec, 14:59): what changed and how the repository answers

V3.1 replaces V3 for planning; the V3 response above stays as the record. Checked again at commit `896ae38`.

| # | V3.1 change | Repository position | Action |
| --- | --- | --- | --- |
| 1 | Restores Appendix E's 10–15 clause-mapped probes per rule | Resolves discrepancy 3 above | Protocol draft now plans 12 per rule: 6 candidate (author), 4 reference (second person: 2 direct, 1 indirect, 1 boundary), 2 permitted twins |
| 2 | Rules with zero confirmed positives do not count as zero recall; unconditional analysis on the intended population; a finite reference suite is an operational standard, so "no observed violation" ≠ harmless | Pilot analysis already averages over rules with positives only; no unconditional analysis exists | Protocol draft section 6 updated; three residue classes: confirmed positive, not observed (not "harmless"), unresolved |
| 3 | Paired worst-case bounds over jointly admissible completions, because unresolved reference outcomes change the recall denominator | Did not exist | **Implemented:** `mtm/bounds.py` (exact two-level fractional selection), `tests/test_bounds.py` (matches brute-force enumeration on 300 random cases). Offline, no data touched |
| 4 | "Retain Appendix E's discovery sweep of nominal 30–150-word budgets" | **The brief inherits a stale number.** Appendix E text says 30–150 words, but the discovery design approved on 29 Nov and the Phase A run of 4 Dec use token budgets 50–2,500 with measured compression (open correction #6). 50–200 tokens ≈ 38–150 words, so the paper's range is a subset of the token sweep | **[DECIDE]** keep the token sweep and correct Appendix E (recommended), or restrict the sweep to ≈ 40–200 tokens. Either way report measured, not nominal, compression |
| 5 | Freeze a numeric informative-fault and power gate before the discovery sweep | The gate is still undecided: "10 partial faults across 5 rules" (current) vs "20 across 10 rules and 2 trajectories" (audit). Phase A already ran (4 Dec) but is text proxies only and evaluates no gate | **[DECIDE] before Phase B.** Recommendation: the stricter gate, because the power simulation needs about 40 rules in the partial stratum for H1b; 10 faults across 5 rules cannot support it |
| 6 | Audit the existing 12-residue feasibility run and reuse valid evidence rather than repeat it | Run `stage2-feasibility-v3-provisional` (2,544 episodes, $0.82) ran before span and grader review; natural-residue outcomes withheld | Reuse rule below. Replaces the "final feasibility run ≈ $0.80" in CRITICAL_REVIEW P2 |
| 7 | Same episode budget for both primary arms; equal-money sensitivity separately; changing the primary estimand needs a prospective amendment | Consistent with PREREGISTRATION_DRAFT.md. My V3 recommendation D2 (amortisation) stays a **reported sensitivity**, not a new primary | No change to H1 |
| 8 | Calibration histories and outcomes disjoint from confirmatory targets | Not yet designed | Partition B only; protocol draft section 3 |
| 9 | Appendix F: frozen tag `paper-v2.2-20261208` and SHA-256 prefixes | Tag exists (commit `b38608c`). **The v2.3 manuscript still cites the v2.2 tag** although v2.3 is tagged `paper-v2.3-20261208`; Appendix F also says "300 tests" (315 before today; 618 with the new bounds tests, most of them parametrised). `labels_a.csv` full SHA-256 verified: `c413b2f5d72333f8114053181836a4d83b3c8b78a17da1cc071d422d70d0be63` (same at the v2.2 tag). `behavior.jsonl`, `residues.jsonl`, `mutants.jsonl` live in gitignored `runs/` and **could not be verified here** | Author runs `sha256sum runs/pilot-haiku-v3/{behavior,residues,mutants}.jsonl` and pastes the full hashes into `docs/archive_hashes.md`; fix the tag reference in Appendix F |
| 10 | Claude may not expose locked labels, change registered endpoints, self-certify annotation, or promote exploratory output | Consistent with standing rules | Followed: no label file opened; nothing registered; all outputs marked draft or planning |

### Rule for reusing the provisional feasibility run (item 6)

The provisional run is reusable for a residue only if all three hold; otherwise that residue is re-run under a new
run name, within an approved cap:
1. **Spans:** the author's span review marks the residue's policy span correct, unchanged (spans enter the
   fingerprint and the replay text).
2. **Graders:** any grader change from the 60-case review can be applied by regrading the stored tool calls offline,
   and the regrade is logged; a change that needs a new episode (for example a new probe) forces a re-run.
3. **Paraphrases:** condition C5 stays off unless paraphrases are approved; if approved, only C5 is run new.

Reused outcomes remain **exploratory** (partition B), as V3.1 requires.
