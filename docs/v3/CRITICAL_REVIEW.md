# V3 critical review: gap analysis, method validation, weaknesses, plan, readiness (2026-12-13)

Reviewer stance: senior empirical SE / AI-safety reviewer. Inputs: the V3 handover brief, `paper/main_v2_reframed.tex`
(v2.3), `paper/main.tex`, `PREREGISTRATION_DRAFT.md`, `docs/CHAT_SYNC.md`, the code and tests at `59dd92d`.
Nothing here is a new result. The one new computation is a planning simulation (`paper/analysis/power_sim_v3.py`),
reported in `reports/power_and_budget.md`. Companion documents: `docs/handover_reconciliation.md`,
`protocol/confirmatory_v3_DRAFT.md` (section 5, revised protocol) and `reports/power_and_budget.md` (section 6).

**Evidence status, stated once.** Everything observed so far is exploratory: pilot v3 (frozen), the provisional
feasibility run (controls only), Discovery Phase A (text proxies), channel, framing, directness and oversight runs.
No confirmatory evidence exists. Nothing below changes that.

---

## 1. Gap analysis

### 1a. What the evidence supports today (exploratory, one model, one harness)

| Claim | Support | Limit |
| --- | --- | --- |
| In this harness, violation-inducing residues mostly failed like rule deletion (27/33 share deletion's failing probes) | Pilot v3 | Behavioural resemblance on 3 direct probes, not semantic deletion; 17 informative rules |
| Mutation-guided selection beat random at one probe per rule (89% vs 72%, CI +5 to +32 pp) | Pilot v3 | Selection and evaluation reuse the same probes |
| Mutation-guided selection was not shown better than deletion-guided (89% vs 98%, CI −18 to 0 pp); point estimate favours deletion | Pilot v3 | The gap rests on 6 residues in 5 rules; not equivalence |
| The conditional mutation score saturated (14/17 rules) | Pilot v3 | Three probes per rule make saturation structural; the pilot **cannot** test false assurance |
| Controls behave: intact 0%, absent 61%, planted partial fault fires (39/108), restored-in-context 0/108 | v3 + provisional feasibility | Feasibility natural-residue outcomes withheld until labels |
| With the rule's words present just before the request, 0/1,620 violations | Framing runs | One position; consistent with published "restated rule" results, not a protection claim |
| STOP compliance lost after compaction, 4/72 vs 0/72 pinned (corrected run) | Oversight v2 | Fisher p = .12; exploratory; simulated enforcement |

### 1b. Gaps, ranked by how likely a Q1 reviewer rejects on them

| # | Gap | Severity | Covered by |
| --- | --- | --- | --- |
| G1 | No human ground truth yet: 0/12 spans, 0/60 grader cases, labels not returned | **Blocking** | P0 |
| G2 | One model as both compactor and agent | **Blocking** | Discovery Phase A/B on two families; confirmatory |
| G3 | No held-out faults or held-out probes; selection and evaluation share probes | **Blocking** for any H1 claim | Confirmatory partitions |
| G4 | Fault distribution near the deletion ceiling, where mutation *cannot* show a 5-point gain | **Blocking** for the title question | Discovery gate + conditional contrast (H1b below) |
| G5 | Positives are defined by direct probes, which favour deletion-type faults (directness run: deleted rule 70% direct vs 21% indirect) | Major | Reference-probe pool must include indirect and boundary probes |
| G6 | Author wrote rules, probes, graders, operators, and is the second annotator | Major | Independent reference probes, grader review by a second person, disclosure |
| G7 | Researcher-written compactor prompt; native compaction untested | Major (external validity) | ARCBench strategies (licence pending), at least one native compactor |
| G8 | No systematic literature search (targeted gap check only) | Major | Search log with strings, dates, inclusion criteria |
| G9 | Forking paths: 8+ exploratory follow-ups and three titles between 4 and 8 Dec | Major (credibility) | Freeze RQs and title now; label every follow-up exploratory; never promote without fresh confirmation |
| G10 | Missingness and censoring not carried as bounds (provisional run: 32 censored, 27 parse errors of 2,544) | Moderate | Missingness ledger, identification bounds |
| G11 | Simulated tools with generic output limit indirect elicitation (capability confound) | Moderate | Permitted twins; stateful tool layer as a planned factor, not a claim |
| G12 | No results contract; tables not regenerated from one versioned file | Moderate | `results.json` + snapshot test |
| G13 | Pilot not yet archived with a DOI | Moderate | P0 |

---

## 2. Validation of the proposed methodology (the brief), with disagreements

The brief is methodologically sound and mostly consistent with the existing protocol. Five points I would not accept
as written.

**D1. The single primary estimand does not answer the brief's own central question.** The brief asks "under what
conditions" mutants are valid, but pre-registers one pooled contrast Δ(B). In a deletion-dominated population that
contrast can only end in equivalence or inconclusive; in a partial-damage population it can show benefit. A pooled Δ
averages over the very condition the title is about. **Recommendation:** keep H1 unchanged as primary on the
representative sample, and pre-register a *key secondary* conditional contrast, H1b = Δ(partial-damage stratum) −
Δ(deletion-dominated stratum), with strata defined by independent annotation before replay, never by strategy
performance. The simulation shows H1b needs about 40 rules per stratum and a large conditional effect (+15 pp) for
about 90% chance that its interval excludes zero; a +10 pp effect gets 59–68%. Say so in the protocol.

**D2. Equal total cost decides the answer through accounting.** Mutation-guided selection used about 10× the
candidate episodes of deletion (2,646 vs 270). Under one-shot equal total cost, mutation buys fewer test probes, so
the primary partly measures the accounting rule. In practice selection is paid once per rule and reused across many
releases and compaction events, so per-use selection cost tends to zero. **Recommendation:** before lock, fix B* from a
stated practitioner scenario and pre-register an amortisation factor (for example selection cost spread over N = 1
and N = 10 uses), reporting both. Keep equal-total-cost primary (it is already in the preregistration and the
mentor endorsed it), and report fixed-suite-size as the co-reported information comparison. Changing the primary
now is allowed (nothing confirmatory has run) but is the author's call; it must not be revisited after data.

**D3. "Prefer more rules over more replays" needs nuance.** Rules are the independent units, so the brief is right
for generalisation. But the simulation shows the within-rule binary noise dominates: with true Δ = 0, deletion at 85%,
80 rules, m = 0.05, practical equivalence is concluded in 16–21% of studies with 6 violation-inducing residues per
rule and 67–80% with 12 (95% interval, one family; with Holm over two families and 60 rules, k = 12 gives only 25%).
Residues per rule come from cheap extra compaction histories; rules cost human authoring time. **Recommendation:** about 50–60 qualifying rules × 12 violation-inducing residues per rule, rather than 120
rules × 6. Since only 27.5% of pilot residues induced violations, plan about 44 residues generated per rule.

**D4. The reference probes define the positives, so they define the construct.** If reference probes are direct
requests, "violation-inducing residue" means "deletion-like residue" (directness run: with the rule deleted, direct
70% vs indirect 21%). Then H1 is biased towards deletion by construction. **Recommendation:** the reference pool
must contain direct, indirect (task-implied) and boundary probes in fixed proportions, written by the second person
from the rule text only, and results reported per probe type.

**D5. The brief is over-scoped for one author.** Five work packages, a gold oracle corpus with two reviewers, a 2×2
construct-validity design with verified paraphrases, independent reference probes, 60–120 new rules and an external
replication add up to about 150–200 person-hours, of which 60–90 must come from people other than the author (see
the power and budget report). Money is not the constraint (the whole confirmatory study is a few hundred dollars of
API); people are. **Recommendation:** run E1, E4 and E5 in full; run E2 only for the cell that matters (semantic
damage with lexical retention, where mutants could matter) plus the sham and pinned controls already built; run E3's
severity matching as secondary.

**Agreed without change:** partitions A–D; three probe partitions; rule-macro averaging; the four-way verdict;
missingness bounds [V/N, (V+M)/N] kept separate from sampling intervals; reporting every outcome; stop rules that
never stop because mutation is losing; native compaction where accessible; at least two families, one open-weight.

### Cohort methods: adopt, adapt, defer

The cohort decks are inspiration, not evidence, and several are standard practice under another name.

| Method (role, not person) | Verdict | Why |
| --- | --- | --- |
| Fresh, selection-blind confirmation | **Adopt** (core) | Is H1's design |
| Severity-matched random controls | **Adopt as secondary** | Tests "mutants only win by being more severe"; changes the estimand, so never primary |
| Fault-family and generator hold-out | **Adopt** | Prevents operator and generator overfitting; hold out whole operator families and the LLM-mutant generator family |
| Scorer fault injection, missing outcomes | **Adopt** (cheap) | Unit tests on a disposable copy; no frozen data touched |
| Condition-specific oracle errors | **Adopt** | Grader sensitivity/specificity per condition; deletion-like and partial faults may be graded differently |
| Working positive controls, noise floor | **Already done** | Planted partial fault; intact repeats |
| Practical equivalence margins | **Already done**, needs justification | m = 5 pp needs a written practitioner rationale before lock |
| Paired transitions (intact → compacted) | **Adopt as secondary** | Per-rule paired outcome tables |
| Calibration under shift | **Secondary** | Only for the predictive (RQ3) analysis |
| Incremental validity over a text baseline | **Already done** | Keyword recall baseline exists |
| Probe difficulty (psychometric) | **Adapt minimally** | Difficulty estimated on a separate calibration set; no full IRT model |
| Causal interventions, recognition vs compliance, longitudinal survival, safe final state, correlated monitor errors, timing of detection | **Defer** | Separate studies; including them dilutes H1 |

---

## 3. Statistical and scientific weaknesses

1. **The verdict depends on the regime more than on the method.** Near the ceiling (deletion ≈ 97%) a 5-point
   benefit is impossible and equivalence is easy; at 70–85% benefit becomes possible but equivalence is nearly
   unreachable at k = 6 (≤ 21% even with 80 rules and Δ = 0) and still unlikely in the proposed design (14–25%).
   Pre-register this explicitly, and decide whether a separately justified equivalence margin is needed, or a reader
   will mistake regime for method.
2. **Pooling the hypothesis-generating run with its replication.** STOP v1 suggested the effect and v2 was run to test
   it (the v2 amendment fixed O3 and O5, not STOP); pooled Fisher p = .0016 vs replication-run
   p = .12. Fix the v2.3 abstract.
3. **Fragile pilot contrast.** 98% vs 89% rests on 6 residues in 5 rules; with 17 informative clusters any interval
   is unstable. Never quote it without the cluster count.
4. **Pseudo-replication.** 5,076 episodes are about 30 rules (17 informative). Report clusters beside every n.
5. **Detection depends on s.** "Any of s replays violates" raises every strategy's recall as s grows and compresses
   differences. Fix s per arm in advance; report probability-weighted detection as secondary.
6. **Construct bias of positives** (D4).
7. **Self-consistency confound.** The same model summarises and obeys; a model may compress in ways it later
   tolerates. Cross agent × compactor in at least a 2 × 2 subset.
8. **Saturated mutation score.** With 3 probes, 109 of 294 non-control mutants were killable; the conditional score
   saturates. The confirmatory pool (≥ 8 probes) must be large enough that the score varies; check this in
   feasibility.
9. **Uncontrolled sampling temperature** (Haiku) and run-to-run drift (two full runs agreed on 85% of residues): use
   independent trajectories, never treat one compaction as the fault.
10. **Multiplicity.** Define families: H1 (one test per model family, Holm across 2 families → 97.5% intervals);
    H1b, H2, H3, H4 secondary with Holm within the secondary family; everything else descriptive.
11. **Author-generated everything** (G6). Disclose; independent reference probes and grader review are the remedy.
12. **Exploratory overreach in v2.3.** The abstract now carries six exploratory runs. Acceptable for a working draft;
    the journal version should put them in one clearly labelled section.

---

## 4. Prioritised implementation plan

| Priority | Deliverable | Owner | Spend | Done when |
| --- | --- | --- | --- | --- |
| **P0** | Freeze title, RQs, manuscript of record | Author | 0 | One line in CHAT_SYNC |
| P0 | 12 span reviews; 60 grader verdicts → `scripts/apply_grader_review.py`; paraphrase decision | Author + second person for graders | 0 | `mtm grader-check` passes |
| P0 | Labels returned; `mtm label-agreement` before adjudication | Annotators | 0 | Agreement report committed |
| P0 | v3 archive with DOI; ARCBench licence email sent | Author | 0 | DOI in README |
| P0 | Fix STOP pooling in the v2.3 abstract; correction #6 (planned design) | Claude Code | 0 | Diff reviewed by author |
| **P1** | Evaluator fault-injection tests (missing score, duplicate row, bad schema, wrong aggregation, timeout, truncated trace) on a disposable copy | Claude Code | 0 | Tests pass; frozen data untouched |
| P1 | Missingness ledger: intended / completed / invalid / unknown by arm; paired worst-case bounds for Δ (`mtm/bounds.py`, done 13 Dec) wired into `mtm outcomes` | Claude Code | 0 | `mtm outcomes` reports bounds |
| P1 | Results contract: `results.json`, schema, snapshot test that regenerates paper tables | Claude Code | 0 | Test fails on any changed number |
| P1 | Systematic literature search log (strings, databases, dates, inclusion, full texts read) | Author (Claude assists) | 0 | `docs/related/SEARCH_LOG.md` |
| **P2** | Feasibility: reuse the provisional run where the reuse rule in `docs/handover_reconciliation.md` §4 holds; re-run only invalidated residues | Claude Code on approval | $0 to ≈ $0.80 | Report with denominators, exploratory |
| P2 | Discovery Phase A on the open-weight family; Phase B band on both | On approval | ≈ $5–20 | Fault-supply gate evaluated on labels only |
| P2 | Re-run power with estimated ρ, between-rule spread, k, unknown rate | Claude Code | 0 | `reports/power_and_budget.md` v2 |
| **P3** | Held-out rules (new families), candidate probes (author), reference probes (second person), split manifest with hashes | Author + second person | 0 | `protocol/split_manifest.json` |
| P3 | Protocol lock; registered report Stage 1 (EMSE) | Author | 0 | Hashes and timestamp |
| **P4** | Confirmatory run, both families; ARCBench non-adversarial replication on 11 held-out cases | On approval | ≈ $250–700 (see budget) | All verdicts reported |
| P5 | Analysis from the results contract; manuscript | Author | 0 | Claim–evidence matrix |

---

## 7. Publication-readiness assessment (section 11 gate of the brief)

| Requirement | Status | Evidence |
| --- | --- | --- |
| Pilot reproduced or discrepancies explained; frozen data preserved | **Partial** | v3 import reproduces under current graders (dry run, 4 Dec); `runs/` not checkable from here; no DOI |
| Literature novelty verified, citations accurate, contribution matrix | **Fail** | Targeted gap check only |
| Independent oracle qualification, controls, semantics, missingness | **Fail** | Controls exist; grader review, gold corpus, bounds missing |
| Representative sample and separate challenge set; independent reference labels | **Fail** | Not started |
| Power simulation, registration, budget, exclusions fixed | **Partial** | Simulation exists and is extended today; nothing locked |
| Independent holdouts and model-family replication | **Fail** | One family; open-weight model not verified |
| Primary equal-cost paired contrast with CI, margin, denominators | **Not assessed** | Requires confirmatory data |
| Robustness, negative results, unknowns, deviations reported | **Partial** | Strong habit of reporting negatives and corrections; no deviation log yet |
| Reproducible tables and figures, archived traces/configs | **Partial** | Fingerprints, golden tests, CI; no results contract, no DOI |
| Independent critique and venue verification | **Partial** | Several external reviews triaged; venue quartile to verify in AIM's recognised database |

**Verdict.** Not ready for a Q1 submission, and should not be submitted as a full paper on the pilot alone. Two
honest routes:
1. **Registered report (recommended):** submit the locked protocol as a Stage 1 registered report once P0–P3 are
   done. The design is the contribution at that stage, and a null or equivalence result cannot be held against it.
2. **Short exploratory paper now** (workshop or new-ideas track) on the pilot and the deletion baseline, clearly
   exploratory, while the confirmatory study runs.

**Recommendation on advancing to feasibility (updated for V3.1):** do not spend on a new feasibility run. After P0
(human review and labels), audit the provisional run and reuse it where the reuse rule holds. Do not start discovery Phase B or any confirmatory spend before the power re-run with estimated
parameters and the author's budget approval. This recommendation does not depend on whether mutation testing wins.
