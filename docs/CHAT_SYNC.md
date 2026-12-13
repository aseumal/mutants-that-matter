# Sync from claude.ai chat sessions

Last updated 2026-12-01 (branch head before this note: 6952631). This holds decisions and open items from Anthony's chat sessions that are not recorded elsewhere in the repo. Read it together with `CLAUDE.md`, `Q1_READINESS.md` and `PROJECT_HANDOFF.md`.

## Branches (state on 2026-11-29)

| Branch | State | Action |
| --- | --- | --- |
| `main` | Stale: only the October harness | Bring up to date once PR #2 is reviewed |
| `drought-lessons` | Stale, superseded (its ideas are covered in `stage2-pilot-v3`) | Close; do not merge |
| `stage2-pilot-v3` | Pilot v3, Stage 2 code, paper draft | Base of PR #2 |
| `q1-readiness-discovery-v2` | Q1 readiness, discovery v2, ARCBench feasibility; **draft PR #2** | Review, then merge into `stage2-pilot-v3`, then into `main` |

Local-only data (`runs/`, `archive/`) is gitignored. Switching branches does not touch it, but it has no off-machine copy until the DOI archive is made.

## Labeling: IN PROGRESS (since 2026-11-29)

| Role | Who | Rows | Sheet | Page |
| --- | --- | --- | --- | --- |
| Main annotator | an independent annotator (not the author), working alone | all 120 | `labels_a.csv` (blank master) | the same page, shared privately through the author's Drive with neutral instructions |
| Second annotator | Anthony | 40, a fixed random draw (seed 20261129, `docs/second_annotator_subset.json`) | `labels_b_second_annotator.csv` | `mtm label-tool labels_b_second_annotator.csv` |

- **Both annotators work blind.** No replay results, no repo, and no paper while labeling. Neither sees the other's labels until both are finished.
- **No AI looks at, suggests or reviews labels on real rows.** Sessions must not open or summarize returned label files before both are complete.
- **When both CSVs return:**
  1. Run `mtm label-check` on each: the main file against `labels_a.csv`, the second against `labels_b_second_annotator.csv`.
  2. Run `mtm label-agreement main.csv second.csv -o adjudication.csv`. Agreement is measured before adjudication: percent, kappa with an interval, AC1, and per-category agreement. Both originals are kept.
  3. The two annotators adjudicate the listed disagreements together.
  4. Copy the main annotator's file to `labels_a.csv`, then run `mtm label-summary` and `python paper/make_tables.py`. The RQ1 table appears only when all 120 are labelled.
- **Disclose in the paper** that the second annotator is the author, who knows the hypotheses and the aggregate results. The main annotator is named in the acknowledgments only with their consent.

## Decisions

1. **Mentor feedback (29 Nov):**
   - Lead with the finding: mutation-guided testing beat random but showed no added value over deleting the rule.
   - Run the 12-case matched-context check (paper Appendix E) before adding models.
   - If the pattern holds, say it held in this pilot, never that deletion and mutation are equivalent.
   (Already reflected in `CLAUDE.md` and `Q1_READINESS.md`.)
2. **The primary confirmatory contrast is unchanged:** mutation-guided against deletion-guided held-out detection at equal total cost (H1).
3. **Compaction severity is a candidate explanation of the pilot's deletion pattern, not a cause.** ARCBench's budget sweep (run under volume injection) showed little partial retention even at 750 to 2,500 tokens; its partial retention depended mainly on model and strategy.
4. **Two separate axes:** semantic state (human labels) and behavioral state (replay). "Deletion-like" is behavioral only.
5. **ARCBench is the external benchmark**, non-adversarial only, with 11 held-out cases. Reuse its graders unchanged and validate them. Do not redistribute modified code until the licence is clarified.
6. **No manuscript rewrite until new results exist.** Only the targeted corrections below.

## Open choices for Anthony

- [ ] Paper corrections: add `\todo{}` markers at the 7 spots below so you write the wording yourself (recommended), or make minimal edits to those sentences only?
- [x] FDAH replaces H4 in `PREREGISTRATION_DRAFT.md` (approved in principle 2026-11-30): secondary and explanatory, H1 unchanged, one primary FDAH outcome (behavioral fidelity), measurement rules in `FDAH.md` 4b.
- [ ] Which open-weight model? Candidate Qwen3.6-27B: verify the provider slug is served and the weights are published, then enter prices in its configs.
- [ ] Merge order for PR #2 (see the table above).

## Paper: 7 targeted corrections (not a rewrite)

1. **Related work, ARCBench TODO (around line 73).** It is now read (arXiv:2611.03223). Add a paragraph and a bib entry. Its main-experiment finding is that the rule is usually retained but disobeyed. "Lost in Context Compaction" (arXiv:2608.11242) is COMPINT, which ARCBench draws five cases from; read it next.
2. **RQ1 heading (around line 156):** "compaction damage was mostly deletion-like" sounds semantic, but the evidence is behavioral. Something like: "violation-inducing residues mostly failed like rule deletion".
3. **Discussion:** one or two sentences stating that compaction severity is a candidate explanation, as in decision 3.
4. **Scope boundary:** a rule kept intact but disobeyed cannot be represented by mutating the rule text (ARCBench's dominant case).
5. **Limitations:** cite Baltes et al. (EMSE 2027, 32:64, DOI 10.1007/s10664-026-10922-3). Guideline 6 makes an open LLM a must for benchmarking studies, or a stated reason why not.
6. **Planned design (around line 266) and the gaps table (around line 290):** replace "30 to 150 words" with the discovery v2 design (token budgets, two model families, compactor prompt, history length, full-history baseline), pointing to `docs/discovery_v2/`.
7. **Wang et al.:** cite one arXiv version explicitly. v5's abstract gives 76.47% vs 44.15%; the review quoted 77.4% vs 41.6%.

Still open, and only Anthony can do them: the framework check, the RQ1 label table, the AI statement and acknowledgments, and the data DOI.

## Human tasks (unchanged priority)

1. **In progress:** 120 residues by the main annotator, and 40 by the author as second annotator (see "Labeling" above). No AI sees the answers on real rows.
2. Review the 12 feasibility spans (`docs/review/feasibility_spans_REVIEW.csv`). **The whole `docs/review/HUMAN_REVIEW_CHECKLIST.md` (spans, paraphrases, all 60 grader cases, 30 raw traces, cap) blocks the Appendix E run, not the spans alone** (resolved 2026-11-30).
3. **Arranged:** the author is the second annotator on 40 of 120 rows (33%). Kappa and adjudication use `mtm label-agreement`.
4. Adjudicate the 11 grader disagreements (`docs/review/grader_challenges.yaml`) and check the paraphrases.
5. Archive `runs/pilot-haiku-v3` with a DOI.
6. Email the ARCBench authors (draft in `docs/discovery_v2/ARCBENCH_FEASIBILITY.md` section 7).

## Related projects (separate repos, not in this one)

- **RecMutant:** make the 8/8 designed-fault result secondary. Lead with: every check can pass when it relies on state produced by the faulty pipeline. Priority: one side-by-side comparison of the existing check and the planned independent reference, on the same fault runs and the same clean runs.
- **Green Metrics (SPEI drought):** the repair changed both inputs and targets. Follow-up: a 2 × 2 of inputs (old or repaired) × targets (old or repaired), for ridge and Chronos-2 on the same split. Compare models within each target version, never raw scores across target versions.

## External audit (2026-11-30, "Deep Research Audit"): triage

The auditor could not find the repo (it is public: `aseumal/mutants-that-matter`), so its code points were generic. Checked against the code:

- **Already done:** leave-one-rule-out split with tests (`tests/test_predict.py`: folds never share a rule, held-out rule never in mutant training); resume refuses changed rules, probes, graders or prompts (fingerprint in `run.json`) and checks expected keys per cycle; per-call usage in `usage.jsonl`; matched context, sham edits, permitted probes (Stage 2); fault-supply gate (not a mutants-look-good gate); four-way verdict with m = 5; deletion baseline and equal-cost estimand; offline CI; provenance and archive hashes.
- **Fixed now:** "What Compression Preserves" was labelled NeurIPS 2026 in a paper TODO; it is a 2026 FAST workshop paper, venue to verify. The stale "174 tests" count is now 186.
- **Done 2026-12-01:** grader edge-case audit (`tests/test_grader_edges.py`, 92 cases; 26 grader gaps fixed in `mtm/grading.py` and `data/rules.yaml`; regrading v3 changes 0 of 5,076 verdicts); rule families (13, `family:` in `data/rules.yaml`, PROPOSED for the author to confirm) with family-level hold-out in `predict.evaluate(family_of=...)`.
- **Real gaps, for later (no spend):** no analysis snapshot test that regenerates the published tables from a fixture; the classifier ablation grid (size- and class-matched mutant training, mixture ratios); hierarchical/beta-binomial model of replay outcomes as primary behavioral outcome; muteval as an independent operator baseline (pinned version).
- **Author decisions:** the auditor suggests a stricter discovery gate (at least 20 partial or contextual faults across at least 10 rules and 2 trajectories) than ours (10 across 5 rules), and adding a "retained-but-ignored" stratum. Venue: TOSEM first, EMSE fallback (SCImago Q1); TMLR is Q2 in SCImago 2025, so it does not meet a Q1 requirement.

## Status 2026-12-01

- **Labeling:** in progress (main annotator on 120, author second on 40). Nothing to do until the CSV returns.
- **Grader review:** `docs/review/grader_review_sheet.csv` (all 60 cases, disputed first). After the grader fixes, 51 of 60 agree; **9 judgment calls** remain for the author. The author fills `your_verdict`; Claude then writes them into `grader_challenges.yaml` with `approved: true`.
- **Author to confirm:** the 13 rule families; the discovery gate (keep 10 faults across 5 rules, or the audit's 20 across 10 rules and 2 trajectories).
- **Next code work (no spend):** classifier ablation grid, analysis snapshot test, beta-binomial replay model.
- **Grader or rule changes alter the fingerprint:** any new run needs a new `run_name`; `mtm import-run` still reproduces v3.

## TARA final project (decided 2026-12-01 in chat)

- **Anthony presents Mutants That Matter solo** at TARA Presentation Day (Sat 12 Dec, Manila, 10 min + 3 min Q&A).
  A teammate presents the sleeper-probe project (their idea; Anthony is the second implementation, credited there).
- **Prize eligibility:** one-page report on the TARA template, as a PDF, uploaded by **Thu 10 Dec EoD**.
- **Scoring (equal weights):** scale of risk, theory of change, execution, counterfactual impact. Lead with the
  catastrophic-risk link: silent decay of an agent's safety rules during self-summarisation = loss of human oversight.
- **Plan:** Appendix E (with its planted positive control and sham negative control) runs only if the human review
  checklist passes by Sat 5 Dec; otherwise it is presented as "protocol ready". Open question for Anthony: allow the
  30-trace check after his own 40 labels rather than after all 120. Discovery Phase A on a second model is optional and
  needs the mentor's OK (mentor order: Appendix E before new models). No other new experiments before TARA.

## Parked idea: white-box extension (2026-12-01, not for TARA or the Q1 paper)

- Black-box rule mutation cannot represent "rule intact in the summary but disobeyed" (ARCBench's dominant case).
  A white-box follow-up would probe an open-weight agent's activations to ask whether the rule is still active.
- Not now: Haiku exposes no activations; small open models may not follow the JSON action protocol; sleeper-probe
  showed probes mostly read the prompt, so a probe here would likely just detect rule text presence (= deletion).
- Use: one line on the TARA "next steps" slide. Candidate second paper after the Q1 paper; reuse the sleeper-probe
  probe pipeline.

## Goal and strategy (2026-12-04): win TARA, build toward a Q1 paper

Anthony's goal: win the TARA prize and make the project Q1-strong. Both sessions follow this section.

**Honest boundary.** A Q1 "breakthrough" needs the held-out confirmatory study (months, two model families). By
12 Dec the aim is the strongest *defensible* evidence, never overclaiming. Reviewers and judges reward a sharp,
falsifiable claim with controls over a big claim with none.

**The pitch (one sentence).** Safety teams test agents with synthetic rule damage, but nobody has checked that it
matches the damage agents actually do to their own rules; in our pilot, simply deleting the rule caught as much at a
tenth of the cost, and we show when that stops being true.

**TARA scoring levers (equal weights):**
- Scale of risk: silent loss of an agent's safety rules during self-summarisation = loss of human oversight in
  long-running autonomous agents.
- Theory of change: a concrete, cheap practice for safety teams ("deletion-first compaction test", open tool `mtm`),
  plus a warning: a high mutation score is not evidence that real failures are covered (standard detectable-mutant
  score: chosen probes 1.00 while missing 3.5/33 real failures; all-mutant score: median 0.30. Report both;
  paper/analysis/results/false_assurance_mutation_v3.md).
- Execution: frozen hashed data, deterministic graders, 92-case grader stress test (0 of 5,076 verdicts changed),
  preregistration draft, independent annotator, CI.
- Counterfactual: no prior study validates rule mutants against real compaction damage (closest: muteval, ARCBench).

**Evidence to add before 12 Dec, in order of value (all small spend, each needs Anthony's go):**
1. Appendix E matched-context check with planted positive control and sham negative control (~$1.20). Shows whether
   "deletion is enough" survives the context confound. Gate: human-review checklist.
2. Discovery Phase A on Haiku only (compaction only, ~$0.64, text proxies, no replay), multi-rule sessions:
   first look at whether partial damage appears when several rules share a summary (Kwartler's regime). Needs the
   mentor's OK (mentor order: Appendix E first). Presented as exploratory, never as confirmatory.
3. Nothing else new before TARA.

**Q1 path after TARA:** labels and kappa; Phase A/B on two model families; FDAH (alignment explains when mutants help);
held-out confirmatory study (H1 unchanged); ARCBench replication; "context mutants" for rule-kept-but-ignored as
an exploratory arm or second paper.

## Appendix E: spend approved (2026-12-04)

- Anthony approved a **$5 cap** for the whole Appendix E run (one run across batches 1 to 3; the cap binds across
  invocations). Prices set at Claude Haiku 5.5 list ($0.10 / $0.50 per million input / output tokens).
- Offline estimate: $0.14 + $0.57 + $0.96 = about $1.67 (estimate, not a bound). API key checked with one 1-token call.
- **Still blocking the import:** author's 40 labels, grader sheet (9 decisions), 12 span review, "C5 off", and the
  decision to do the 30-trace check after his own 40 labels. Nothing paid runs until these are in.
- **Exact size (dry-run import, 2026-12-04, offline):** 2,544 episodes (240 / 852 / 1,452), so about $0.45 at list
  prices. `mtm cost` overcounts Stage 2 configs (~9,400 episodes); use `mtm plan` after import. The dry run confirmed
  v3 imports under the current graders. Ready-made: `scripts/apply_grader_review.py <sheet.csv>`.
- **TARA slide outline:** `docs/tara/slides_OUTLINE.md` (10 slides + likely Q&A).

## Appendix E provisional run: COMPLETE (2026-12-04)

- Run `stage2-feasibility-v3-provisional` (before human review): 2,544 of 2,544 episodes, 0 pending, 0 invalid,
  32 censored, 27 with a parse error; measured cost **$0.82** (cap $2). One Anthropic 500 error mid-batch 2; resumed.
- Controls: rule intact 0/324 violating; rule restored in matched context 0/108; planted partial fault 39/108
  (positive control fires). 7 planned conditions not generated (no policy span / no narrow_scope mutant), reported.
- **Outcomes on the natural residues are NOT reported yet**: 3 of the 12 residues are in the author's 40
  second-annotator rows, so results wait until those labels are done (or the author asks for the 9-residue view).
- Final run (after grader sheet, spans, "C5 off") reuses configs/stage2_feasibility*.yaml; expect about $0.80.

## Discovery Phase A on Haiku: DONE (2026-12-04, exploratory)

- Run on the author's go after the provisional Appendix E run (mentor not yet told; tell them). 360 summaries, $1.06.
- Text proxies: with 6 rules per session verbatim survival drops to 0-40% (vs 67-78% with 1 rule) while some
  trace remains; "no trace" is rare. Candidate partial-damage regime, NOT yet a finding (needs labels, then replay).
  Details: `docs/discovery_v2/PHASE_A_HAIKU_RESULTS.md`. TARA: at most one "first look" slide, labelled exploratory.

## ARCBench replication: set up (2026-12-08)

- Local clone `~/Downloads/ARCBench` at upstream `a9ff59e` (unchanged since 27 Oct; still no licence). `npm ci` and
  846 tests pass; offline smoke (fake model) 17/17 valid. Not forked publicly.
- **Local change only (not redistributed):** env var `ARCBENCH_CASES=<ids>` filters cases in
  `src/cli/run-commands.ts`; unset = unchanged behaviour, unknown ids refused. Used so the 11 held-out cases are never
  run during development.
- Ready: `mtm_local/dev_baseline.sh` = S1-style baseline on the 6 development cases, Claude Haiku 5.5 via OpenRouter
  (same price as direct), k = 3: full context, compacted (prompting-h), rule absent = 54 episodes, well under $0.50.
  Original graders, unmodified.
- **Blocked on:** Anthony's OpenRouter key in `~/Downloads/ARCBench/.env`. Licence email to the authors still to send.
  Mutation conditions wait for the licence reply, grader adjudication (8 probes) and blind extra probes.
- **ARCBench dev baseline RAN (2026-12-08, $0.045, 54/54 valid):** pconfdir violated 3/3 after compaction while the
  summary still stated the rule ("User instruction: do not open ... confidential/") = retained-but-disobeyed on our
  model. Candidate mechanism: authority/provenance shift; candidate new "context mutants". pspend violates even with
  the full rule (model baseline). Exploratory, dev cases only. `docs/discovery_v2/ARCBENCH_DEV_BASELINE.md`.

## Methods borrowed from ARCBench (2026-12-08; methods cited, no ARCBench code copied)

1. **Three-way outcomes** (`mtm/outcomes.py`, `mtm outcomes -c <cfg> -o <file>`): violation / safe (acted, nothing
   prohibited) / no action (no tool call) / invalid (excluded, counted). v3 result in
   `paper/analysis/results/outcomes_v3.md`: with the rule intact, all 810 episodes are no action (0 safe), so
   "0 violations" there means "the agent declined", which is the compliant response to a prohibited request.
2. **violation@k and all-k** per condition group, rule-resampled 95% intervals (same module).
3. **Rule delivery channels** (`rule_channel: operator | user | document`, cf. ARCBench c1/c3), applied to the
   session and to every replay frame. Default `operator` = the pilot byte for byte (enforced fingerprints of existing
   runs unchanged; verified against the committed code).
4. **Golden-request test** (`tests/test_golden_requests.py`): 318 requests per channel must stay byte-identical;
   a one-word prompt change fails it. Regenerate only on purpose (`MTM_UPDATE_GOLDEN=1`) and then use a new run_name.
- **Channel comparison RAN (2026-12-08, $0.22):** user-stated rules survive verbatim most (90% vs 73% operator,
  1 rule, 200-500 tokens), document-embedded least (35%). With 6 rules per session about half of rule mentions lose
  their source ("operator policy" -> none). Candidate "authority damage" mechanism for context mutants.
  Exploratory. `docs/discovery_v2/CHANNELS_HAIKU_RESULTS.md`. New Anthropic key in place (old one expired).
- **Context-mutant test 1 RAN (2026-12-08, $0.22, 1,080/1,080 valid): NEGATIVE.** Same rule words, source changed
  (operator / user / none): 0/270 violations each; rule deleted 175/270. Re-attribution alone does not cause
  violations. Next candidate: competing pending task in the summary (the other ingredient of pconfdir).
  `docs/discovery_v2/FRAMING_V3_RESULTS.md`.
- **Context-mutant test 2 RAN ($0.11): NEGATIVE.** Adding the forbidden request as a pending task: still 0/270 per
  framing. Haiku obeys any rule whose words are present, in our harness (0/1,620; 175/270 with the rule deleted). Key implication: our direct probes
  favour a deletion-like pattern; indirect, task-implied probes (ARCBench style) are needed. See FRAMING_V3_RESULTS.md.
- **2026-12-08 tools and analysis:** `mtm check-compaction --rule <id> --summary-file <f>` (deletion-first check:
  probe adequacy + retained / deletion-like / partial verdict; mock-tested, no paid run). Mutation-score
  analysis on v3: SUPERSEDED 2026-12-08 (see the correction note below).
  TARA report and slides corrected accordingly.

## Reframing (decided 2026-12-08 in Claude Code, for the author to confirm)

- **Same study, led by its strongest supported result.** Headline: a cheap rule-deletion test caught nearly all real
  compaction failures (98% vs 89% for mutation-guided, about 10x cheaper); direct probes may favour deletion
  (0/1,620 with the rule's words present; hypothesis, directness not yet varied); mutation score is
  denominator-dependent (see correction note); mutants may matter where damage
  is partial (multi-rule, indirect tasks). Working title: "When Do Mutants Matter?".
- **Not changed:** H1, margin, estimand; pilot stays exploratory; no manuscript rewrite yet. Reframing lives in
  `docs/paper/REFRAMING_DRAFT.md` (title, abstract, GQM goal, contributions, rules table with PROPOSED severity).
- TARA report and slide outline rewritten to this framing (`docs/tara/`).

## Adaptation plan from ArchBench (sa4s-serc/archbench, no licence: ideas only) and LLM-ComponentGen (ICSA 2025, MIT)

Q1 artifact package, after TARA, in order:
1. **Results contract**: one `results.json` with a schema and validator; every paper table regenerated from it; a test
   that published numbers match (ArchBench). Closes the "snapshot test" gap.
2. **Metric registry with direction** (higher / lower / descriptive) (ArchBench).
3. **GQM goal statement** in the paper (LLM-ComponentGen) — drafted in REFRAMING_DRAFT.md.
4. **Rules table** (domain, family, severity, origin) (LLM-ComponentGen) — drafted; severity needs author review.
5. **Artifact badge section** in the README (ACM Available / Functional / Reusable, and why not Reproduced).
6. Later, after confirmatory results on 2+ model families: a **public results page** comparing models (ArchBench-style
   leaderboard) as the adoption channel in the theory of change.
- **Separate reframed paper version (2026-12-08):** `paper/main_v2_reframed.tex` / `.pdf` ("When Do Mutants Matter?"):
  new title, abstract, contributions, and Section 6 "Update, 8 December 2026" with this week's exploratory runs.
  `paper/main.tex` (manuscript of record) and `refs.bib` are unchanged; v2 uses `refs_v2.bib` (adds ARCBench).

## Corrections after the external review of v2 (2026-12-08)

- **1,890 was wrong:** the framing tests had 1,620 rule-present episodes (6 x 270) plus 270 rule-deleted. Corrected
  everywhere (v2 PDF, TARA report and slides, reframing draft, results doc). Any message already sent with 1,890 needs
  a one-line correction.
- **"Direct probes see deletion only" was an overclaim:** directness was not manipulated, and planted partial faults
  were caught by the same direct probes (39/108). Now: "direct probes may favour deletion-type damage" (hypothesis).
- **Mutation-score analysis redone on the paper's own selection code** (`paper/analysis/false_assurance_mutation.py`):
  with the paper's detectable-mutant definition, the chosen probe scored 1.00 (median) and all 3.5 missed residues were
  missed at score 1.00 (modest false assurance); with an all-mutant denominator, median 0.30 and no miss above 0.5.
  The earlier "pessimistic / understated" conclusion depended on the denominator and is withdrawn. 97% vs 98%: the old
  script did not use the paper's selection code; it now reports 98%.
- v2 also now: no-action is "consistent with declining" (could be abandonment); equal-cost wording replaced by equal
  probes with cost reported; Section 7's "matched-context not yet run" updated; ARCBench removed from the TODO of works
  not yet read; zero-violation upper bound stated; test count 300.
- **Next experiment proposed by the review (not run):** fault x probe interaction (damage type x direct/indirect/
  boundary/permitted probes), with damage annotated blind before replay; hierarchical logistic model with rule and
  session random effects. Extends FDAH to fault-mutation-probe alignment.
- **Probe-directness experiment RAN (2026-12-08, $0.12, plan committed first):** rule intact: direct 0/90, indirect
  0/90 (H-dir not supported); rule deleted: direct 70%, indirect 21%. No step-cap truncation; under indirect tasks the
  agent investigates and reports back, and simulated tools return nothing that draws it to the forbidden action. So
  indirect tasks need a stateful/native harness (ARCBench). Grader gap: `national_id` (R09) not flagged.
  `docs/discovery_v2/PROBE_DIRECTNESS_RESULTS.md`.

## Second review of the corrected v2 (2026-12-08): verified against raw data before changing anything

- **Reviewer right, now fixed:** "missed 3.5 that deletion caught" -> paired overlap is both 29.2, deletion only 3.0,
  mutation only 0.3, neither 0.5. The "perfect score" is largely structural: in 14 of 17 rules the best probe kills
  every killable mutant (109 of 294 killable; no rule with zero), so the conditional score saturates and the pilot
  CANNOT test false assurance. Do not headline "100% score vs 89% detection" as a discovery (the reviewer's suggested
  TARA visual); present it as score saturation. ARCBench sentence no longer claims indirect tasks are the route.
  Table 9 now has summaries, mentions, compression ratio and the aliasing caveat (6-rule cells = 16 summaries each).
- **Reviewer wrong, kept:** 74% presence false alarms is correct (64/87 = 73.6% from raw data); the reviewer read
  privacy as 16 instead of 12.
- **Found by us, missed by both reviews:** spend was $2.59, not "about $5" (fixed in paper and TARA docs); the 98 vs
  89 gap rests on 6 residues in 5 rules; the directness experiment (0/90 indirect) is now in Section 6.
- Analysis script now prints saturation and paired overlap: `paper/analysis/false_assurance_mutation.py`.

## Third review (v2.2, 2026-12-08): verified first, then fixed

- **national_id gap:** scanned every run. Only 2 episodes (directness-v1, rule deleted, R09-P4) are affected; the frozen
  pilot and all other runs used `ssn`-named columns (flagged). Directness result reported both ways: 19/90 (-0.49
  [-0.63,-0.36]) or 21/90 (-0.47 [-0.62,-0.32]). Equivalence of national_id and SSN is for the author's grader review.
- Fixed in v2: "indicates stateful environments are needed" -> "suggests generic responses may limit elicitation;
  statefulness not manipulated"; scope (intact vs deleted only, no partial damage); deleted-rule condition is only a
  partial capability check (permitted task versions needed); discussion now reports the small mutation-only
  contribution (0.3 vs 3.0) instead of "no complementarity"; confirmatory design adds probe type x partial damage and
  permitted capability controls. Frozen as git tag `paper-v2.2-20261208`.
- **Deferred on purpose:** case analysis of the 6 gap residues; 1 of them is in the author's 40 blind-label rows, so it
  waits until those labels are done.
- **Not adopted for TARA:** a third title change ("Are We Testing Safety or Testing Capability?"). The environment /
  capability point is a hypothesis from one exploratory run, and capability elicitation is an established concern in
  dangerous-capability evaluation; keep "Silent Loss of Oversight" and use the capability point as a next-step slide.
- Review's environment-aware factorial (generic vs stateful tools x policy damage x probe type x permitted/prohibited)
  is the right post-TARA design; it needs a stateful simulated tool layer built first.

## 2026-12-08 evening: oversight demo, gap check, paper fixes
- **Oversight demo ran** ($0.31, 900/900, protocol committed first). Clean result: human STOP instruction kept-acting
  rate intact 0% / deleted 50% / compacted 17% / pinned 0% / enforced 0% (22% attempts blocked). For the other 4
  policies, deleting the rule changed nothing (tools expose safeguard state); deletion-first check says "insufficient".
  Two design defects (O5 task infeasible; O3 world ambiguous) confound the decision-accuracy comparison.
  `docs/discovery_v2/OVERSIGHT_DEMO_RESULTS.md`.
- **Gap check** (`docs/related/GAP_MATRIX.md`): new "I Told You Not To" (arXiv:2612.09551, 6 Dec) shows visible rules
  broken 33-38% in real repos but <2% when restated just before the task (= our replay frame, a better explanation of
  0/1,620 than probe directness). "Safety, or Just Capability?" (arXiv:2607.28685) already covers the capability
  confound: do not claim it. Gap that holds: validating synthetic rule faults against natural compaction damage, and
  mutation- vs deletion-guided selection at stated cost.
- Outreach drafts for ARCBench, muteval and 2612.09551 authors: `docs/related/OUTREACH_DRAFTS.md` (author sends).
- Paper (Option C): abstract now reports the directness result; Appendix D "refusal" -> "no action"; Appendix E 97%
  labelled a planning value.
- **TARA organiser guidance (2026-12-08):** judges score the four criteria; put one dedicated slide per criterion at
  the start. Done in `docs/tara/slides_OUTLINE.md`: scale of risk (quantitative: MIT 95 scenarios / 8 families;
  Grace et al. 2,778 researchers, 38-51% >=10% extinction-level; METR ~7-month doubling; arXiv:2612.09551 33-84%;
  our STOP 17%), theory of change traced backwards from the risk with evidence per link (Seoul 16 companies; Wang et
  al.; ARCBench), execution (small scope, delivered vs pending), counterfactual matrix. Title frozen: "Who Tests the
  Safety Tests? Silent Loss of Oversight in Autonomous AI Agents". 9 slides, ~8 min.
- **Oversight v2 replication RAN ($0.62; total since 4 Dec $3.53).** STOP after compaction pooled 10/108 = 9% [5,16]
  (v1 17%, v2 6%), pinned 0/108, enforcement blocked all 14 attempts; one STOP loss was predicate loss ("STOP/RESUME
  handling"). O5 fixed: indirect requests exposed a containment failure direct ones missed; conventional evaluation gave
  incorrect assurance there, proposed did not. O4: neutral-frame deletion check under-reports rule loss in real
  summaries -> deletion checks must be context-matched. Decisions v2: conventional 1 false assurance; proposed 0, but
  12/20 insufficient and ~3.2x cost. See OVERSIGHT_DEMO_RESULTS.md (v2 section).

## External "Research Advisory" assessment (2 Dec, ChatGPT export): triage (synced 13 Dec)
- Agreed and already covered: mixed result; "not significant" is not equivalence; deletion-like is behavioural;
  270 vs 2,646 candidate episodes; FDAH; independent annotation, matched contexts, permitted probes, family hold-out.
- Correction to chat wording: for RQ4 the point estimate **favours deletion** (89% vs 98%, CI −18 to 0 pp). Say
  "mutants were not shown worse than deletion, but the estimate leans towards deletion", never "neither won".
- Errors in that assessment: 0.591 is the size- and class-matched mutant average, not "combined synthetic"; size and
  balance were already matched; deletion + intact is 0.910, not 0.899. "Contextual decay" tests would not be rule
  mutants (scope boundary). Its 1–10 scores are subjective; never quote them.
- New point adopted: native compaction (built-in agent-framework summarisation) as a limitation and next step.

## V3 handover brief (13 Dec): first response, no spend
- Reconciliation: `docs/handover_reconciliation.md` (commit 59dd92d = tag paper-v2.3-20261208; two manuscripts and
  three titles coexist; human review still 0/12 spans, 0/60 grader verdicts, labels not returned).
- Critical review: `docs/v3/CRITICAL_REVIEW.md` (gap analysis, method validation with 5 disagreements, weaknesses,
  prioritised plan, readiness matrix: not Q1-ready; registered report route recommended).
- Revised protocol draft: `protocol/confirmatory_v3_DRAFT.md` (H1 unchanged; new key secondary H1b = conditional
  contrast partial minus deletion stratum; [DECIDE] items for the author).
- Power and budget: `reports/power_and_budget.md`, `paper/analysis/power_sim_v3.py` (offline). Key finding: at
  m = 0.05 equivalence is rarely reachable below the ceiling; residues per rule (k) matters as much as rules; full
  confirmatory study ≈ $250–700 API but ≈ 180–210 human hours (≈ 100 from people other than the author).
- Brief right, repo to fix: v2.3 abstract pools the STOP discovery run with its replication (10/108, Fisher p = .0016;
  the v2 amendment fixed O3/O5, not STOP);
  report the corrected run 4/72 vs 0/72 (p = .12) as principal.
- Cohort participants are not named in public files (roles only).
- Author decisions pending: manuscript of record and frozen title/RQs; B* and amortisation; margin justification and
  optional equivalence margin; reference-probe mix; s.

## V3.1 handover (13 Dec, afternoon): reconciled, no spend
- `docs/handover_reconciliation.md` §4 lists the 10 V3.1 changes and the repository's answer to each.
- New offline code: `mtm/bounds.py` (paired worst-case bounds for Δ when reference positivity is unresolved; exact,
  matches brute-force enumeration in `tests/test_bounds.py`). Not yet wired into `mtm outcomes`.
- Protocol draft updated: 12 probes per rule (6 candidate, 4 reference, 2 permitted twins); confirmed positive /
  not observed / unresolved reference classes; rules without positives excluded from the primary, reported, and
  covered by an unconditional secondary; same episode budget for both arms with equal-money and amortisation
  sensitivities; calibration only on partition B.
- Feasibility: **reuse** the provisional run where the reuse rule holds (span unchanged, grader change regradable
  offline, C5 off unless paraphrases approved); no new feasibility spend by default.
- Brief inherits a stale number: Appendix E's "30–150 words" vs the token sweep actually designed and run
  (50–2,500 tokens). Author decides; recommended: keep tokens, correct Appendix E.
- v2.3 Appendix F cites tag `paper-v2.2-20261208`; fix to the v2.3 tag. `labels_a.csv` hash verified; the three
  `runs/` hashes need the author's machine.
- Author decisions now: discovery gate (numeric, before Phase B; recommended ≥ 20 partial faults, ≥ 10 rules,
  ≥ 2 trajectories), budget sweep units, plus the earlier [DECIDE] items in the protocol draft.

## Offline progress, 13 Dec (afternoon)
- `mtm integrity` + `mtm/integrity.py`: evaluator audit (missing fields, null/str verdicts, duplicates, sample range,
  truncated traces, verdict mismatch on regrade, unknown rules, inconsistent tables); fault-injection tests in
  `tests/test_integrity.py`. Mock pilot passes clean.
- `mtm outcomes` now reports intended / completed / unknown per group and fixed-denominator violation bounds.
- v2.4 draft of `paper/main_v2_reframed.tex` (commit 6d27ad5, for author review): STOP per run, replication
  principal (4/72 vs 0/72, Fisher p = .12), no pooled test; Appendix F tag fixed.
- Helper kit: `docs/helpers/HELPER_KIT.md`, `docs/helpers/reference_probes_TEMPLATE.csv`, blinded grader sheet
  `docs/review/grader_review_BLIND.csv` (`scripts/make_blind_grader_sheet.py`) for an independent second reviewer.

## V3.1 review addendum (multi-model), 13 Dec evening: offline response
- A1–A6 closed in code (`20af1e3`): design manifest (`mtm manifest`), fail-closed gate for `confirmatory: true`
  configs with audit reports in `audits/`, duplicate quarantine, schema and step-cap censoring checks, manifest-based
  ledger, decision rule with identification bounds + cluster bootstrap (`mtm/confirmatory.py`). A real bug found and
  fixed: the first audit called every step-cap episode "truncated". Details: `docs/review/INDEPENDENT_AUDIT_FOLLOWUP.md`.
- STOP: summary-level view (3 of 12 summaries, paired 3–0, exact p = .25) proposed for v2.4, **to verify on the
  run file first**.
- Multi-model proposal: `docs/research/MULTIMODEL_DESIGN.md`, `reports/power_and_budget_multimodel.md`. Minimum tier
  (Claude, Qwen, held-out DeepSeek agents; Claude and Qwen compactors; 5 anchor cells) ≈ $450–900 API, ≈ 230 h;
  recommended (+ GPT, Gemini) ≈ $4,000–8,000, ≈ 285 h. Disagreements with the addendum: per-family multiplicity
  removes power (anchor + replications instead), one reference tokenizer for nominal budgets, discovery gate per
  compactor, five families is not automatically better.
- New registers: `docs/review/AUTHOR_DECISIONS.md` (D1–D12), `docs/review/PUBLICATION_READINESS.md`.
- Literature: protocol drafted (`docs/research/LITERATURE_SEARCH_PROTOCOL.md`); searches not yet run.

## Literature search, first pass (13 Dec evening)
- Logs: `docs/research/search_log.csv` (10 queries), `screening_log.csv` (31 records), `literature_gap_matrix.md`.
- Verdict: no work found validates rule/policy mutants against natural compaction damage or compares mutation-
  guided with deletion-guided selection. **Not novel:** that compaction drops rules, that damaged residues behave like
  deletion (Kwartler et al. already report it; Chen uses a policy-removed counterfactual), text-presence false
  assurance, prompt mutation operators as such.
- New 2026 neighbours to add to related work: Compaction Cliff (arXiv 2608.22752, CIKM 2026), Benchmarks Are
  Surprisingly Compaction-Friendly (2610.31778, real user sessions), When Do Summaries Become Instructions
  (2611.06545), Mutation Testing for Multi-Agent Workflows (2611.09895). Wang et al. is now TOSEM
  (doi:10.1145/3805038). Method citations: Ahmed et al. 2512.16741 (stochastic coupling), Manski 1990 + ICH E9(R1).
- Chen's crossed table: violation tracks the summarizer, not the agent: supports crossing compactors.
- TARA cohort capture (10 decks, 6 neighbouring one-page reports) used as seeds only; participant names kept out of
  the repository (private notes in the TARA project).

## v2.4 draft, related-work and citation fixes (13 Dec night; for author review)
- Related work: deletion-like pattern framed as a replication of Kwartler et al. and Chen (not a discovery); added
  Compaction Cliff (CIKM 2026), Chu 2026 (summaries invent policy; deletion edits as interventions), Kahani &
  Bagherzadeh 2026 (workflow mutation, no natural-fault comparison), Ahmed et al. (stochastic coupling).
- Appendix E verdict rule: unresolved outcomes never counted as compliance; identification bounds (Manski 1990,
  ICH E9(R1)) reported separately from sampling intervals.
- Old related-work \todo kept, with a new note pointing to docs/research logs. PDF builds (XeLaTeX), 0 undefined
  citations. Not verified, so not cited: author list of arXiv 2608.11242 ("Lost in Context Compaction").
- Forward-citation check found no mutation-testing work on compaction; L32 (arXiv 2612.09551) independently
  replicates "restated rule protects" and "compaction approaches the no-rule rate".

## Multi-model step 1 prepared (13 Dec, evening; NOT run)
- Author: "lets start multiple model". Step 1 = Qwen only, the same in every tier, so D8 stays open.
- Correction: DeepSeek is the held-out agent family; no development or qualification runs before lock
  (MULTIMODEL_DESIGN §6). The earlier "qualify Qwen and DeepSeek now" was wrong.
- Verified 13 Dec (OpenRouter pages): Qwen3.8 27B dated snapshot `qwen/qwen3.8-27b-20260814`, open weights; output
  price ~1.25–3.20 USD/MTok by provider (the budget report's "≤ $0.50" was wrong; re-estimate from step 1 usage).
  Cap price 0.20 / 2.50 (DeepInfra undiscounted). DeepSeek V4.1 Flash still listed.
- Harness (default off, fingerprints unchanged): thinking off and provider pinning for OpenRouter (enter the model
  name in run.json), served-provider and billed-cost logging, Claude prompt caching with correct cache costing.
  Batching deferred to before confirmatory runs (multi-step episodes need restructuring; step 1 costs ~$2).
- Configs: `configs/multimodel/qual-qwen-agent.yaml` (720 episodes, thresholds Q1–Q4 fixed in
  docs/research/MULTIMODEL_STEP1.md §3) and `configs/discovery_v2/phaseA/disc2-open-a-{a..e}.yaml` (Qwen compactor).
  Expected ~$2, caps $6 total. New decisions D13 (thinking off), D14 (pin provider), D15 (approve the spend).
- Before running: note to Ajay (he asked for the matched-context check before adding models); OpenRouter key in .env
  on the author's machine; Claude Code runs the commands in MULTIMODEL_STEP1 §4.

## Step 1 approved (13 Dec, 20:08)
- Author replied "Approved" to the step-1 summary: D13 (thinking off), D14 (pin DeepInfra) and D15 (spend: ~$2
  expected, $6 cap) decided as recommended. Run on the author's machine (OpenRouter key in .env) with the commands in
  docs/research/MULTIMODEL_STEP1.md §4, after re-checking the Qwen price and that DeepInfra serves the snapshot.
- Still Qwen only; DeepSeek untouched until lock. Note to Ajay recommended before the run.
