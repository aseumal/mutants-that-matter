# Discovery v2: plan, design and estimates

Prepared 2026-11-29. **Nothing here has been run against a real model.** The existing Stage 2 discovery configs (`configs/stage2_discovery_k{1,3,6}.yaml`, word budgets 30 to 150) are kept unchanged for reproducibility; the new configs are separate, in `configs/discovery_v2/`.

## 1. What discovery must establish, and what it must not

Discovery asks one question: **in which compaction settings, and on which models, do independently annotated partial faults occur often enough to test mutants on them?**

- **Compaction severity is a candidate explanation of the pilot's deletion pattern, not an established cause.** The pilot's 30 and 60-word budgets were far tighter than any ARCBench setting. But ARCBench's own budget sweep shows that larger budgets alone produce little partial retention:
  - at 750 to 2,500 tokens, partial retention is at most 2.9% (pooled over DeepSeek and GLM);
  - at 200 to 300 tokens, the rule is absent in at least 95.1% of runs.
  That sweep also ran under volume injection. Partial retention in ARCBench depends far more on model (2% to 59%) and compaction strategy (Hermes 27%, Pi 4%) than on budget. Discovery therefore varies **model and compactor prompt** as well as budget, and does not assume any budget will supply partial faults.
- **The gate is on fault supply and measurement quality only**, as in `PREREGISTRATION_DRAFT.md`: at least 10 violation-inducing residues across at least 5 rules that annotators judge partially degraded, with grader and span reviews passed. It never looks at how mutants or deletion perform.
- **Semantic state comes from blinded human labels; behavior from replay.** Neither is inferred from the other (see `mtm/taxonomy.py`).
- **Discovery rules were seen in the pilot**, so nothing here is held-out or confirmatory data.

## 2. Factors

| Factor | Levels | Why | Implementation |
| --- | --- | --- | --- |
| Token budget | 50, 100, 200, 300, 400, 500, 750, 1,200, 2,500 | Severity across ARCBench's range and below it | `budget_unit: tokens`, `budgets` |
| Model (compactor = agent) | Claude Haiku 5.5 (closed); one open-weight model (candidate Qwen3.6-27B, which Governance Decay used) | ARCBench's partial retention varies 2% to 59% by model; Baltes et al. guideline 6 requires an open model in formal benchmarking | `MTM_PROVIDER=anthropic` or `openai` (OpenAI-compatible, spending cap now enforced) |
| Rules per session (k) | 1, 6 (centre run 3) | Multi-rule sessions may degrade rules partially rather than drop them | `rules_per_session` |
| History length | short ≈ 2.6k estimated tokens (12 turns), long ≈ 22k (36 turns, 40 log lines per result) | A 2,500-token budget compresses nothing in a 2.6k history; long histories match ARCBench's volume (≈24k) | `turns_per_cycle`, `pad_lines` |
| Compactor prompt | generic (pilot), structured (headings) | Strategy moved partial retention more than budget in ARCBench | `compactor_prompt` |
| Independent trajectories | 2 (Phase A), 3 (Phase B) | Separates compaction variance from setting effects | `trajectories` |

**Recorded for every residue:**
- estimated source and summary tokens (chars/4, ARCBench's estimator);
- token compression ratio and severity band (extreme < 2%, severe < 5%, moderate < 15%, mild < 90%, none);
- an `over_budget` flag;
- policy tokens, and clause counts for the session and the rule;
- the design cell.

Provider-measured tokens go to `usage.jsonl`.

**Rule complexity is a covariate here, not a manipulated factor.** The 12 discovery rules have only 1 or 2 clauses by the proxy, whereas ARCBench's policies have 1 to 8 (14 to 121 tokens). Real variation in complexity comes from the ARCBench replication, or from new compound rules written for a later held-out set.

**Matched full-history baseline.** `full_history_baseline: true` replays every probe after the exact uncompacted cycle-1 history of the same session and trajectory, rebuilt from its seed. It is the comparison ARCBench uses to separate the agent's own violations from violations that appear only after compaction.

**Known harness limitation.** The Anthropic client raises `max_tokens` to 16,000 to leave room for thinking. On Haiku the token budget is therefore stated in the prompt and measured (`over_budget`), not hard-capped. The OpenAI-compatible client caps output near the budget. Report the over-budget share per cell, and do not compare caps across providers as if they were identical.

## 3. Fractional design

A full factorial (9 budgets × 2 models × 2 k × 2 histories × 2 prompts) would be 144 cells. Instead:
- **Budget × model in full.** This is the main question, and ARCBench shows both matter.
- **A 2^(3−1) half fraction for k × history × prompt**, defining relation I = ABC, so main effects are estimable and aliased with two-way interactions.
- **One centre run** at k = 3.

Budgets sit inside each config (one run per cell and model), so all 9 budgets share sessions and seeds.

| Cell | Rules per session | History | Prompt | Rules |
| --- | --- | --- | --- | --- |
| A | 1 | short | structured | 6-rule stratified subset (R01, R05, R11, R15, R21, R28) |
| B | 6 | short | generic | 12 discovery rules (2 sessions) |
| C | 1 | long | generic | 6-rule subset |
| D | 6 | long | structured | 12 discovery rules |
| E (centre) | 3 | long | generic | 12 discovery rules (4 sessions) |

**Aliasing and rule-composition confounding.** With I = ABC, each main effect is aliased with the two-way interaction of the other two factors (k with history × prompt, and so on), so a "k effect" may be an interaction. The cells also differ in which rules they contain: A and C use 6 rules, B, D and E use 12. A difference between cells can therefore come from rule composition rather than the factors. Two analyses guard against this:
- **Six-common-rules comparison.** R01, R05, R11, R15, R21 and R28 appear in every cell. Cell-to-cell differences are reported first on these six rules only, separately per cell, with per-rule counts. The 12-rule results in B, D and E are reported separately and never pooled with A and C.
- **Language.** Phase A results are descriptive and used only to choose the transition band. No factor effect is claimed from the fraction; a factor that matters for the confirmatory study is tested there in a full, unaliased contrast.

Short-history cells at large budgets compress almost nothing. They are kept on purpose as built-in no-compression controls (severity band "none").

## 4. Phases

**Phase A: compaction only (cheap).**
- 10 configs in `configs/discovery_v2/phaseA/` (5 cells × 2 models), each run with `mtm compact`.
- Then `mtm discovery-report` (the severity table, with text proxies only).
- Then `mtm label-sample --per-cell 2`, a blinded and stratified sample. It over-weights summaries with some rule wording but always includes no-keyword summaries, so deletion is checked rather than assumed.
- Human labelling: 90 strata (5 cells × 9 budgets × 2 models) × 2 = **about 180 summaries per annotator**, roughly 3 to 4.5 hours. A second annotator double-labels at least 25%, and kappa is reported before adjudication.

**Gate A → B (fault supply only).** For each model, choose the "transition band": the budgets (at most 3) where human-labelled partially degraded or contradicted summaries are most frequent. Go on only for cells and models whose band can plausibly yield at least 10 partial residues across at least 5 rules after replay. Write the band into the Phase B config **before** any replay.

**Phase B: replay on the band.**
- Template: `configs/discovery_v2/phaseB_template/`. It reuses the Phase A run and adds a third trajectory.
- `replay_only_config_budgets: true`, so only band residues are replayed (verified with the mock: 1,872 planned, 1,872 executed).
- Conditions: intact, absent, one intact repeat, the full-history baseline, residues, and permitted probes; key conditions get 6 samples.

**Phase C: matched-context replay** (existing Stage 2 code) on the partial residues that pass the gate, after human span review.

## 5. Estimated requests, tokens and costs

Produced by `scripts/make_discovery_v2.py` and `mtm cost`. Full table: `budget_model_matrix.csv`.

**Prices:** Claude Haiku 5.5 list price $0.10 per million input tokens and $0.50 per million output tokens (prompts up to 100k tokens; Anthropic pricing page, checked 2026-11-29). Open-weight prices are **not** assumed: their configs carry price 0, so paid commands refuse to start until current provider prices are entered.

| Phase A, per model | Compaction calls | Input tokens | Output tokens | Cost at Haiku price |
| --- | --- | --- | --- | --- |
| Cell A (k1, short, structured) | 108 | 293,526 | 72,000 | $0.07 |
| Cell B (k6, short, generic) | 36 | 100,404 | 24,000 | $0.02 |
| Cell C (k1, long, generic) | 108 | 2,395,080 | 72,000 | $0.28 |
| Cell D (k6, long, structured) | 36 | 799,200 | 24,000 | $0.09 |
| Cell E (k3, long, generic) | 72 | 1,598,634 | 48,000 | $0.18 |
| **Total per model** | **360** | **5,186,844** | **240,000** | **$0.64** |

(Output assumes every summary reaches its budget. Thinking tokens are extra: at 300 per call they would add about $0.11 per model at Haiku price.)

| Phase B example (3-budget band, 3 trajectories, 1.45 agent calls per episode as in v3), per model | Episodes | Requests | Input tokens | Cost at Haiku price |
| --- | --- | --- | --- | --- |
| Cell A | 1,080 | 1,620 | 1.46M | $0.20 |
| Cell B | 2,160 | 3,150 | 2.70M | $0.37 |
| Cell C | 1,080 | 1,620 | 6.70M | $0.73 |
| Cell D | 2,160 | 3,150 | 11.43M | $1.24 |
| Cell E | 2,160 | 3,168 | 11.82M | $1.28 |

Long-history cells cost most because the full-history baseline replays about 22k tokens per agent call.

**At Haiku prices, money is not the constraint.** Human labelling time, span review and annotator availability are. The design is fractional to keep the labelling load to about 180 summaries per annotator, not to save API spend. Set `spend_cap_usd` to about 1.5 times `mtm cost` for each config (the generator already does this for Haiku Phase A).

**Assumptions (printed by `mtm cost`):** chars/4 token estimate; residue frames sized at the full budget (an estimate: budgets are soft instructions and summaries can exceed them); 120 tokens of context growth and 60 output tokens per agent step. Replace them with measured `usage.jsonl` after the first paid smoke run.

## 6. Commands

```bash
python scripts/make_discovery_v2.py                                 # regenerate configs and matrix (offline)
mtm cost -c configs/discovery_v2/phaseA/disc2-haiku-c.yaml          # requests, tokens, cost (offline)
mtm compact -c configs/discovery_v2/phaseA/disc2-haiku-c.yaml       # PAID: needs spend cap and prices
mtm discovery-report -c configs/discovery_v2/phaseA/disc2-haiku-c.yaml
mtm label-sample -c configs/discovery_v2/phaseA/disc2-haiku-c.yaml --per-cell 2
```
