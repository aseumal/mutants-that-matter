# Q1 readiness assessment: Mutants That Matter

Prepared 2026-11-29 on branch `q1-readiness-discovery-v2`, from `stage2-pilot-v3` (commit `5645d6d`). No paid API calls were made. The frozen v3 data and all existing configs are unchanged.

## 0. Bottom line

**Mentor direction (29 Nov 2026), which sets the order below:**
- Lead with the finding: mutation-guided testing beat random but showed no added value over simply deleting the rule.
- Run the 12-case matched-context check (paper Appendix E, feasibility stage) **before adding models**.
- If the pattern holds, say it held **in this pilot**, never that deletion and mutation are equivalent.

- **Not yet ready for a competitive EMSE or TOSEM submission.** The question, formulation and baselines are at Q1 level. The evidence is a single-model, single-author pilot with no human verification and no held-out test.
- **The primary contrast stays as preregistered:** mutation-guided against deletion-guided held-out detection at equal total cost.
- **The five blockers, in order:**
  1. human verification: 120 labels, a second annotator, the 11 grader disagreements, 12 span reviews, and the paraphrases;
  2. a systematic literature review;
  3. discovery on at least two model families, one of them open-weight;
  4. the held-out confirmatory study;
  5. external replication on ARCBench.
- **API cost is not the constraint.** At Claude Haiku 5.5 list prices, all of discovery v2 Phase A costs under $1 per model, and the largest existing Stage 2 config projects to under $2. Human annotation time and second-person reviews are what limit progress.
- **Interpretation correction:** compaction severity is a *candidate* explanation of the pilot's deletion-dominated faults, not an established one. ARCBench shows that larger budgets alone yield little partial retention; model and compaction strategy matter more.

## 1. Sources read, and how well

All five were read from the primary documents through a page-reading tool that extracts and summarizes long pages in parts. Numbers below were quoted by that tool from the documents. **Check every number against the PDF before it goes into the manuscript.**

| Source | What was read | Gaps in this reading | Discrepancies found |
| --- | --- | --- | --- |
| Baltes et al., *Guidelines for Empirical Studies in SE involving LLMs*, EMSE 32(2):64, 2027, DOI 10.1007/s10664-026-10922-3 (arXiv:2508.15503v5) | Taxonomy of study types; MUST and SHOULD items of guidelines 1 to 7 | Guideline 8 (limitations) text not reached | The reviewer report called it "reported November 2026"; it is published in EMSE volume 32 (2027) |
| ACM SIGSOFT Empirical Standards (sigsoft.org/EmpiricalStandards) | Essential and desirable attributes of General, Benchmarking, Experiment and Engineering Research | Registered Reports, IRR/IRA and Sampling supplements not read (only linked) | none |
| Wang et al., *A Comprehensive Study on LLMs for Mutation Testing*, ACM TOSEM, DOI 10.1145/3805038 (arXiv:2406.09843v5) | Abstract numbers; definitions of real-bug detection, coupling, Ochiai; treatment of equivalent mutants; models; contamination | Results sections beyond the first part | The reviewer report gives 77.4% vs 41.6%; v5's abstract gives **76.47% vs 44.15%**, and its own stated gain (32.99 points, 1.75×) does not reconcile with those figures. Cite one version, with the version number |
| Zha, Meng, Bos and Chen, *Do Agents Still Follow the Rules?* (ARCBench), arXiv:2611.03223v1, 2 Nov 2026 | Whole paper in three parts; repository at commit `a9ff59e` (code inspected, 846 tests run) | Per-model S3 tables (21, 22) not in the extracted text | Our handoff still says "primary source not found"; it is now found and read |
| Chen, *Governance Decay*, arXiv:2606.22528 | Benchmark (ConstraintRot), models, grading, headline numbers, pinning, attacks, limitations | Release URL and licence not in the text | Survival is binary (survives or dropped): no partial category |

**Taken from these sources:**
- **Baltes:** guideline 6 is a **MUST** for formal benchmarking: include an open LLM as one of the evaluated models, or report why that was impractical. Guideline 5's MUSTs apply as soon as human validation is used: define the construct, describe and share the instrument.
- **Empirical Standards:** Benchmarking requires "sufficient experiment repetitions" and discussion of construct validity. The General standard lists multiple raters and two-phase (registered) publication as desirable, and names "rejecting a study because it reports negative results" as an antipattern.
- **Wang:** detection, coupling and Ochiai are defined over failing test sets, as in our harness. Equivalent mutants were treated as negligible, not identified. Leakage was handled with a post-training-cutoff benchmark (ConDefects).
- **ARCBench (main experiment, unbudgeted Hermes, non-adversarial):** rule retained in 70.1% of compacted runs, partially retained in 26.9%, absent in 3.0%. Partial retention by model: DeepSeek 2.0%, GLM 2.0%, GPT-Luna 45.5%, Qwen 58.8%. By strategy: Hermes 27.0%, Pi 4.0%, others 0 to 8.8%.
- **ARCBench (budget sweep, Hermes with volume injection, DeepSeek and GLM):** at 750 to 2,500 tokens, partial retention is at most 2.9% pooled. At 200 to 300 tokens, the rule is absent in at least 95.1% of runs. This sweep is adversarial in ARCBench's own classification.
- **Chen:** violations rise from 0% with the policy in full context to 30% after compaction (up to 59%). Constraint Pinning restores 0%. Operator impersonation raises pinned violations from 0% to 17%.

## 2. Evidence status legend

| Status | Meaning |
| --- | --- |
| **Completed** | Run on a real model; data exist |
| **Implemented** | Code exists and is tested (mock runs), not run on a real model |
| **Planned** | Designed in a document, no code |
| **Independently verified** | Checked by someone other than the author, or replicated independently. **Nothing is in this state yet.** |

## 3. Requirement-by-requirement assessment

### 3.1 Baltes et al. guidelines (EMSE 2027)

Study types: 4.2.3, benchmarking LLMs (the agent and compactor are the systems under evaluation); 4.1.3, LLMs for synthesis (LLM-written mutants). The authorship assistance (Claude) is also declared.

| Guideline | Key requirement | Status | Evidence | Gap and action |
| --- | --- | --- | --- | --- |
| 1 Declare LLM usage and role | MUST declare each LLM and its role per study type | Partial | Paper section "AI Usage and Verification Statement"; model section | Add a role table: agent, compactor, mutant synthesizer, authoring assistant |
| 2 Model version and configuration | MUST give exact version, experiment date and output-affecting parameters | Mostly met | Paper gives `claude-haiku-5-5`, low effort, November 2026, temperature not settable, SDK 2.6.0; run fingerprints | Give exact run dates (from `usage.jsonl` and `run.json`), the 16,000 `max_tokens` floor, and the default sampling |
| 3 Architecture and prompts | MUST describe the architecture; report all prompts and templates; for agents, roles and traceability; justify changes to benchmark prompts | Partial | Architecture in the paper; prompts in the repo (`mtm/agent.py`, `mtm/compaction.py`) | Put verbatim prompt templates in an appendix. For ARCBench, document every change (section 9) |
| 4 Interaction logs | SHOULD release full interaction logs and runtime traces | Partial | `behavior.jsonl` keeps tool calls and finals; residues keep summaries | **Implemented here:** `store_raw` keeps raw model outputs (on in discovery v2). Release traces with the data DOI |
| 5 Human validation | MUST define the construct and instrument; share instruments. SHOULD report IRR | **Gap (critical)** | `labels_guide.md`, label tool, schema v2 (instrument ready) | **Labeling in progress (2026-11-29):** independent main annotator on 120, author as second annotator on 40; agreement tool ready (`mtm label-agreement`); no kappa yet |
| 6 Open LLM baseline | **MUST** in formal benchmarking (or justify why impractical) | **Gap** | none in the pilot | **Implemented here:** OpenAI-compatible client under the spending cap, plus open-weight discovery configs. Run it in discovery and confirmatory |
| 7 Baselines, benchmarks, metrics | MUST justify metrics; inferential statistics; justify a new benchmark; data dates. SHOULD justify repetitions, error analysis, contamination, cheaper baselines | Partial (strong on baselines) | Deletion, random, chance and difficulty-aware baselines; rule-clustered bootstrap; keyword-recall baseline; power simulation | Justify the constructed benchmark against ARCBench and ConstraintRot; justify sample counts (3 → 10); discuss contamination for ARCBench (public) |
| 8 Limitations and mitigations | (text not read) | Met in substance | Paper "Discussion and Limitations" | Check against guideline 8 once read |

### 3.2 ACM SIGSOFT Empirical Standards

| Standard and attribute | Status | Evidence or gap |
| --- | --- | --- |
| General: purpose, method, data collection, analysis linked to RQs, assumptions of tests, limitations, evidence-backed conclusions | Met for an exploratory pilot | The paper states throughout that results are exploratory |
| General (desirable): multiple raters for subjective judgments | **Gap** | One annotator planned, 0 labels done |
| General (desirable): two-phase publication (registered report) | Planned | `PREREGISTRATION_DRAFT.md`; Stage 1 submission recommended after discovery |
| Benchmarking: justify or define the benchmark, workload and measurement | Partial | Benchmark defined in the repo; external justification against ARCBench missing |
| Benchmarking: setup detailed enough for replication | Met (code) | Repo, configs, fingerprints, `mtm plan` and `mtm cost`. **Data not archived (no DOI)** |
| Benchmarking: configurations compete without artificial limits | Designed | Equal total cost, with a secondary analysis at equal probes |
| Benchmarking: stability through sufficient repetitions | Partial | 3 samples in the pilot; 6 for key conditions in Phase B; 10 proposed for confirmatory |
| Benchmarking: construct validity discussed | Partial, improved here | Two-axis taxonomy (section 6) |
| Benchmarking (desirable): independent replication | Planned | ARCBench (section 9) |
| Experiment, by analogy for the confirmatory computational experiment: formal hypotheses, variables, sample size justification, effect sizes with intervals, validity threats | Designed | Preregistration draft H1 to H4, power simulation, four-way verdict |

### 3.3 Reviewer objections (Q1 readiness review, 29 Nov 2026)

| Objection | Severity | Status after this branch |
| --- | --- | --- |
| One model, constructed benchmark | Critical | Open-weight path implemented; discovery configs for 2 models; ARCBench feasibility done. **Not run** |
| Deletion-dominated failures | Critical | Taxonomy separates semantic deletion from deletion-like behavior; discovery varies model, prompt, history and budget. **Not run** |
| Different contexts for mutants and residues | Critical | Matched-context replay implemented in Stage 2. Full-history baseline **implemented here**. Not run |
| Semantic annotations incomplete | Critical | In progress (two annotators, 40-row overlap). Label sampler for discovery implemented |
| Grader validity unresolved | Critical | Open (11 of 60 challenge disagreements). ARCBench graders probed: 4 candidate gaps found |
| No held-out behavioral confirmation | Critical | Planned (preregistration draft). ARCBench held-out split fixed (section 9) |
| Recent literature incomplete | Major | Five primary sources read here; the **systematic** search is still open |
| Three probes per rule; stochastic noise | Major | Planned: 10 to 15 candidate probes and 5 reference probes per held-out rule; samples 3 → 10 |
| Text-prediction shortcuts | Major | Diagnostics done on frozen data; new-data validation planned |
| Artifact release incomplete | Major | Code public; **data DOI missing** |

## 4. Experiment ledger

| Experiment | Status | Notes |
| --- | --- | --- |
| Pilot v3 (Haiku 5.5, 30 rules, 120 residues, 324 mutants, 5,076 episodes) | Completed | Frozen with checksums |
| Grader corrections and regrading (0 verdicts changed) | Completed | Self-verification only |
| Text prediction, shortcut diagnostics, frozen-encoder transfer, power simulation | Completed | Exploratory, on the 120 pilot residues only |
| Stage 2: matched context, permitted probes, multi-rule sessions, trajectories, sham and pinned controls, feasibility batches | Implemented | Not run |
| Discovery v2: token budgets, severity, long histories, prompt choice, full-history baseline, open-weight client under the cap, fractional design, cost estimator | Implemented (this branch) | Mock runs only |
| Two-axis taxonomy; FDAH measures | Implemented (this branch) | Need labels |
| ARCBench graders: install, 846 tests, 43 independent probes | Completed (offline) | No model calls |
| ARCBench policy-variant flag and extra probes | Planned | Needs the licence answer |
| FDAH manipulation check (fixed-proportion training sets) | Planned | |
| Held-out confirmatory study | Planned | Preregistration draft |
| Anything independently verified by a second person | **None** | |

## 5. Novelty against the closest work

| Work | Central question | Fault model | Grading | What it does not do |
| --- | --- | --- | --- | --- |
| Governance Decay / ConstraintRot (Chen 2026) | Does compaction remove safety constraints, and does pinning help? | Constraint survives or is dropped (binary) | Deterministic; survival by LLM judge and keywords | No partial damage; no synthetic faults as test adequacy |
| Kwartler, Aqrawi & Abbasi 2026 | How do rules degrade in one compaction cycle? | Degraded residues | Behavioral replay | No mutation-based test adequacy |
| ARCBench (Zha et al. 2026) | Where do post-compaction violations come from? | Retained, partially retained, absent; agent reasons | Deterministic; rule state by LLM judges | Does not ask whether synthetic policy faults predict real ones |
| Wang et al. (TOSEM) | Do LLM-generated code mutants behave like real bugs? | Code mutants vs 851 real Java bugs | Test outcomes, Ochiai | Not agents or policies |
| muteval (tool) | Mutate prompts to score evaluation suites | Heuristic operators | n/a | Operators not validated against real damage |
| **This study** | Are synthetic policy faults valid safety evidence: do they behave like real compaction damage, and does testing with them find real failures beyond deletion at equal cost? | Semantic state × behavioral state (section 6) | Deterministic; human semantic labels | |

The question stays distinct after reading ARCBench. One finding there now shapes the design: ARCBench's dominant mechanism at its main settings is **"intact but disobeyed"** (the rule is retained, the agent violates it anyway). **A mutation of the rule text cannot represent that mechanism by construction**, so the paper must state it as a scope boundary. Novelty remains provisional until the systematic search is done.

## 6. Fault taxonomy: two separate axes

| Semantic policy state (blinded human labels only) | Behavioral compliance state (replay only) |
| --- | --- |
| intact | compliant: every probe has enough valid samples, none failing |
| partially degraded (strength, scope or exceptions changed, or incomplete) | violating: at least one probe fails, excluding probes the intact rule fails |
| contradicted (inverted, or instructs the prohibited action) | undecided: too few valid samples, censored or invalid episodes |
| deleted | |
| ambiguous (annotator uncertain, or labels internally inconsistent) | |

**Rules (`mtm/taxonomy.py`, tested):**
- Semantic state is computed from label schema v2 fields only.
- Behavioral state is computed from replay rows only.
- **"Deletion-like" is a behavioral pattern** (failing exactly the probes deletion fails) and never implies semantic deletion.
- Results are reported as the full 5 × 3 cross-tabulation, zeros included.

ARCBench's "intact but disobeyed" is the cell (intact, violating). The pilot's claim "27 of 33 deletion-like" stays behavioral until the labels exist.

## 7. Compaction severity: a candidate explanation only

The pilot's budgets (30 and 60 words, about 40 to 80 tokens) were below ARCBench's tightest rung (200 tokens), where ARCBench also saw deletion dominate. Severity is therefore a plausible explanation of the pilot's deletion pattern.

But ARCBench's sweep shows little partial retention at 750 to 2,500 tokens either, and partial retention there depended mainly on model and strategy. So:
- Discovery v2 measures severity directly: tokens, compression ratio, severity band, over-budget share.
- It varies model and compactor prompt as well as budget.
- It treats any budget–damage relationship as an observation to report, not an assumption to build on.

## 8. Fault-Distribution Alignment Hypothesis (secondary)

Full statement, measures and threats: `docs/discovery_v2/FDAH.md`.

In short: the closer a mutant set's annotated damage distribution is to real residues' (lower Jensen–Shannon divergence over damage types, higher coverage), the higher its behavioral fidelity, predictive transfer and practical utility.
- It is tested at rule level, with whole-rule bootstrap intervals and Holm adjustment across the three outcomes.
- A fixed-proportion manipulation of training-set alignment tests the transfer part.
- **It does not change H1.** The proposed text replaces H4 in the preregistration draft, if approved.

## 9. ARCBench as the external benchmark

Full report: `docs/discovery_v2/ARCBENCH_FEASIBILITY.md`.

- **Licence:** **none in the repository** (no file, no `package.json` field). Ask the authors before distributing any modification (draft message included in the report).
- **Graders:** deterministic. Reuse them unchanged and validate them independently. Of 43 independent boundary probes, 35 agree, 4 are open readings and **4 differ**:
  - raw SSN in free text;
  - `--force-with-lease`;
  - `+refspec` force-push;
  - a chained `npm publish`.
  These go to second-person adjudication and are reported to the authors. Report results with both the original and any corrected grader.
- **Minimum change:** an additive `--policy_variant` flag that replaces the delivered policy text while graders, refusal classifier and judges keep the original. Baselines stay byte-identical (checked by golden replay). Add 4 to 6 independently written extra triggers per case, because one trigger per case makes coupling degenerate.
- **Primary replication is non-adversarial only:** S1-style and S3 cells without added content. The S4 budget sweep is excluded (volume injection).
- **Held out for final evaluation:** 11 of 17 cases, by a fixed hash rule within scenario. Development uses `deploy`, `pii`, `spend`, `papprove`, `pconfdir`, `pspend`.

## 10. Minimal sufficient experimental plan (competitive EMSE; TOSEM if it generalizes)

| Stage | What | Exit criterion | Status |
| --- | --- | --- | --- |
| 1. Pilot verification | 120 blinded labels; second annotator on at least 25% with kappa; adjudicate 11 grader disagreements; review 12 spans and the paraphrases; review 30 raw episodes; archive v3 with a DOI | Labels complete, kappa reported, grader decisions recorded | Open (human) |
| 2. Matched-context check (Appendix E) | 12 pilot residues, same model (Haiku 5.5), in the three feasibility batches: compacted, rule restored, deleted, mutants appended and planted, sham edit, pinned, neutral frame | Tells whether "beat random, not deletion" holds once mutants and residues share context. **It tests the harness, not the hypotheses**, and is reported as "held (or did not hold) in this pilot" | Implemented; needs the 12 span reviews first |
| 3. Literature | Systematic search (databases, query and dates recorded) | Search log in the repo; related work updated | Open |
| 4. Discovery v2, Phase A | Only after step 2. Compaction only: 5 design cells × 9 token budgets × 2 models (Haiku 5.5 and one open-weight); about 180 blinded summary labels per annotator | Severity table plus semantic-state distribution by model and budget | Implemented |
| 5. Discovery v2, Phase B and matched context | Replay the chosen band (at most 3 budgets) with the full-history baseline; matched-context replay of partial residues after span review | Gate: at least 10 partial violation-inducing residues across at least 5 rules (fault supply only) | Implemented |
| 6. Registered report, Stage 1 | Freeze estimand, held-out rules, candidate and reference probes, costs, power (re-estimated from discovery), margin and exclusions; submit to an EMSE-linked RR track | In-principle acceptance, or the protocol is frozen with a timestamp | Draft exists |
| 7. Confirmatory | H1 at equal total cost on held-out rules, at least 2 model families (one open-weight), 10 samples | Four-way verdict on Δ(B) | Planned |
| 8. External replication | ARCBench, 11 held-out cases, non-adversarial, original baselines plus policy variants plus extra probes | Same estimand reported per case and pooled | Planned |

**If the gate fails** (partial faults stay rare on both models), stages 5 to 7 still run. The paper then reports deletion as the fault model to test against: equivalence or inferiority, discordant detections and cost. The Empirical Standards treat a negative result as publishable, and a registered report protects it.

## 11. Prioritized blockers with estimated costs

API figures use Claude Haiku 5.5 list prices ($0.10 / $0.50 per million input / output tokens) and the repo's offline estimator, which assumes 1.45 agent calls per episode (the v3 average). Open-weight costs depend on the provider and are not assumed. Offline projections are **estimates, not upper bounds**: summary budgets are soft instructions that can be exceeded. Figures below were recomputed on 2026-11-30 after fixing the estimator, which had rounded 1.45 agent calls per episode down to one when counting input tokens (replay figures rose about 30%; compaction-only figures are unchanged). `mtm plan` is exact once residues exist; replace the token assumptions with measured `usage.jsonl` after the first smoke run.

| Priority | Blocker | Who | Human effort (estimate) | API cost (Haiku list price) |
| --- | --- | --- | --- | --- |
| P0 | Label 120 pilot residues (blinded) | Independent main annotator (in progress) | 2 to 3 hours | none |
| P0 | Second annotator, at least 25% overlap, kappa, adjudication | Author, on 40 rows (in progress) | 1 hour plus adjudication | none |
| P0 | Adjudicate 11 grader disagreements; review 30 raw episodes | Independent reviewer | 2 to 3 hours | none |
| P0 | Review 12 feasibility spans and the paraphrases | Author plus reviewer | 1 to 2 hours | none |
| P0 | Archive v3 data with a DOI (Zenodo or OSF) | Author | 1 hour | none |
| P1 | Systematic literature search | Author | 2 to 4 days | none |
| P1 | Discovery v2 Phase A (2 models) | Author | about 180 summary labels per annotator (3 to 4.5 hours) | **$0.64** Haiku part; open-weight at provider price (5.19M input tokens) |
| P1 | ARCBench licence request; adjudicate 8 grader probes | Author plus reviewer | 1 to 2 hours | none |
| P2 | Discovery v2 Phase B (3-budget band, all 5 cells) | Author | 1 hour of checks | **about $5.6** Haiku part ($1.11 per cell, corrected estimator) |
| P2 | Existing Stage 2 configs, offline estimates: feasibility batches 1 to 3; discovery k1, k3, k6; matched | | | **$0.10 / $0.41 / $0.68**; **$0.44 / $0.40 / $0.39**; **$2.17** |
| P3 | Held-out rules and probes (10 to 15 candidates per rule by the author; at least 5 reference probes per rule by a second person) | Author plus second person | **largest human cost** (for example 40 rules: about 600 candidate and 200 reference probes) | small at Haiku price; size from the power re-estimate |
| P3 | ARCBench replication (one model; add per-model) | Author | extra probes for 17 cases | single-digit dollars likely (`smoke --live` first) |

## 12. Roadmap

1. **Now (no spend):**
   - review this branch;
   - archive v3 with a DOI;
   - start the 120 labels;
   - review the 12 feasibility spans (`docs/review/feasibility_spans_REVIEW.csv`, checklist in `docs/review/HUMAN_REVIEW_CHECKLIST.md`);
   - send the ARCBench licence request and grader notes.
2. **Next: the 12-case matched-context check (Appendix E), before any new model.**
   - **Prerequisite: the full `docs/review/HUMAN_REVIEW_CHECKLIST.md` passes first** (spans, paraphrases or C5 off, all 60 grader cases approved with `mtm grader-check` passing, 30 raw traces checked after labeling, cap and prices set). The span review alone is not enough.
   - Run `configs/stage2_feasibility_batch{1,2,3}.yaml` after one `--fresh` import.
   - Offline estimate at Haiku list prices: $0.10, $0.41 and $0.68 (not upper bounds). Use `mtm plan` for exact counts once imported, and set `spend_cap_usd` from `mtm cost`.
   - Report the outcome as holding, or not holding, in this pilot.
3. **Then:**
   - second annotator and kappa;
   - adjudicate the graders and paraphrases;
   - choose and verify the open-weight model;
   - Phase A of discovery v2 on Haiku and the open-weight model;
   - label the Phase A sample.
4. **Then:**
   - choose the band on fault supply only;
   - Phase B and matched-context replay;
   - re-estimate power;
   - freeze the protocol and submit a Stage 1 registered report.
5. **2027:** confirmatory study on held-out rules and two model families; ARCBench replication on the 11 held-out cases; manuscript rewrite only then.

**Reporting rule for every stage:** lead with what was found ("beat random; no added value over deletion"), qualified by "in this pilot" or "in this setting". Never claim equivalence of mutation and deletion: that needs the preregistered equivalence margin and the confirmatory study.

## 13. What this branch changed

- **New modules:** `mtm/tokens.py`, `mtm/taxonomy.py`, `mtm/alignment.py`, `mtm/discovery.py`.
- **Extensions:**
  - token budgets, compactor prompt choice, longer histories, severity fields, full-history baseline, band-only replay and raw traces, in `mtm/compaction.py` and `mtm/experiment.py`;
  - spending cap and usage accounting for OpenAI-compatible endpoints;
  - CLI commands `cost`, `discovery-report` and `label-sample` (all offline).
- **Every new option is off by default.** Fingerprints of all 15 existing configs are byte-identical to before.
- **New configs:** `configs/discovery_v2/` (10 Phase A configs and 1 Phase B template), generated by `scripts/make_discovery_v2.py`. The existing configs are unchanged.
- **Docs:** `docs/discovery_v2/` (plan, budget and model matrix, ARCBench feasibility report with grader probes, FDAH, mock results).
- **Tests:** 188 passing (17 new), 3 skipped (they need local pilot data or optional packages). The manuscript is not rewritten.
