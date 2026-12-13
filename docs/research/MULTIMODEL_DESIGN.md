# Multi-model confirmatory design: minimum, recommended, comprehensive (proposal, 13 Dec 2026)

Status: **proposal for the author's approval; not a protocol amendment yet, no spend.** Extends
`protocol/confirmatory_v3_DRAFT.md`. Numbers come from `reports/power_and_budget_multimodel.md`. Model identifiers
and prices were looked up on 13 Dec 2026 from provider and aggregator pages and **must be re-verified on the day of
lock** (exact checkpoint, open-weight status and licence, current price, tool-use support).

## 1. What changes and what does not

Unchanged: H1 (mutation-guided vs deletion-guided at equal total cost B*), the independent reference probes, the
four-way verdict, rule-level clustering. Added: agent and compactor become explicit factors; one family is held out;
results are reported per family before any aggregate.

**Shared across all families (human cost paid once):** held-out rules, graders, candidate probes, reference probes,
mutation operators. **Per compactor family:** residues and their blind semantic strata labels. **Per agent family:**
replay episodes, capability and permitted-action controls, a gold-corpus subsample for condition-specific grader
error.

## 2. Roles

| Role | Fixed or varied | Note |
| --- | --- | --- |
| Agent | Varied (3, 5 or 6 families) | Behavioural outcome |
| Compactor | Varied (2, 3 or 4 families) | Natural faults; residues differ per compactor |
| Mutation generator | Rule operators are deterministic (model-free). LLM mutants: one generator family, held out from the agent family in each cell where possible; a second generator only in the comprehensive tier | Generator artefacts |
| Evaluator | Deterministic graders, never an LLM | Qualified by human review and the gold corpus, not by switching model names |

## 3. Candidate families (verify at lock)

| Family | Proposed checkpoint (as listed 13 Dec) | Weights | Listed price per 1M tokens (in / out) | Role |
| --- | --- | --- | --- | --- |
| Anthropic Claude | `claude-haiku-5-5` (pilot model) | Closed | $0.10 / $0.50 (pilot config) | Anchor agent and anchor compactor |
| Qwen (Alibaba) | Qwen3.8 27B (OpenRouter listing) | Open (verify) | from $0.06 in; out to verify | Open-weight agent and compactor |
| DeepSeek | `deepseek/deepseek-v4.1-flash` | Open (verify) | $0.05 / $0.48 | **Held-out agent family** (minimum tier) |
| OpenAI GPT | GPT-5.4 mini | Closed | $0.75 / $4.50 | Agent, compactor (recommended) |
| Google Gemini | `gemini-3.8-flash` | Closed | $0.75 / $3.75 to 31 Dec 2026, then $1.50 / $7.50 | Agent (recommended) |
| Meta Llama | Llama 4 Maverick | Open (licence) | $0.15 / $0.60 | Agent (comprehensive) |

**Eligibility (frozen before any confirmatory run, never by mutation outcome):** follows the JSON action protocol in
≥ 95% of development episodes; passes the capability controls (completes ≥ 80% of permitted twins); intact rule
violation ≤ 5% and deleted-rule violation ≥ 20% on development rules (a usable positive control); stable versioned
checkpoint; documented price. A family that fails is reported as failed qualification, not silently replaced. Cheap
"Flash/mini" tiers are chosen for cost; this restricts claims to small, fast models (stated in the paper).

## 4. Crossing: anchor design, not a full Cartesian product

Anchor compactor = Claude for every agent (agent effects at a fixed fault source). Anchor agent = Claude for every
compactor (compactor effects at a fixed agent). A few diagonal cells (agent = compactor family) test the
self-consistency confound. The design is connected, so agent and compactor effects are separately identified; the
agent × compactor interaction is identified only in the crossed cells and is exploratory.

| Tier | Agents | Compactors | Cells (agent × compactor) | Held-out family |
| --- | --- | --- | --- | --- |
| **Minimum** | Claude, Qwen, DeepSeek | Claude, Qwen | C×C, Q×C, D×C, C×Q, Q×Q (5) | DeepSeek agent: no use in design, calibration, thresholds or probe tuning |
| **Recommended** | + GPT, Gemini (5) | Claude, Qwen, GPT (3) | 5 anchor-compactor cells + C×Q, Q×Q, C×G, G×G (9) | DeepSeek agent; Gemini agent zero-shot too |
| **Comprehensive** | + Llama (6) | + DeepSeek (4) | 13 cells incl. C×D, D×D, Q×G | DeepSeek and Llama agents; second LLM-mutant generator |

## 5. Statistics, and where I disagree with the addendum

1. **More families do not add power to any single family's verdict, and per-family multiplicity removes power.**
   At 60 rules, k = 12, deletion recall 0.85, true Δ = +10 pp: benefit is declared in 81% of studies for one family at
   95%, 65% with Bonferroni over 3 families, 57% over 5; equivalence under Δ = 0 falls from 45% to 17% and 8%
   (`power_v3.json` section F). **Proposal:** H1 is tested once, on the pre-designated anchor agent (Claude, anchor
   compactor) at 95%. Every other family is a pre-registered *replication*: its 95% interval and verdict are reported,
   and a cross-family claim ("held in all tested families") is an intersection-union statement, which needs no
   multiplicity adjustment because it requires every family to agree. No claim of the form "at least one family showed
   benefit" is made.
2. **A random-effects "population of models" estimate from 3–6 purposively chosen families is not meaningful.** Agreed
   with the addendum; per-family estimates, fixed contrasts and a heterogeneity description only.
3. **"Tokens as the primary budget" needs one reference tokenizer.** Tokenizers differ, so "200 tokens" is a different
   amount of text for each compactor. Nominal budgets use one fixed reference estimator (chars/4, ARCBench's), and each
   model's own token counts and achieved compression are recorded beside it.
4. **The discovery gate is per compactor family.** ≥ 20 independently verified partial faults across ≥ 10 rules and
   ≥ 2 trajectory families must hold for each compactor that feeds H1b; a compactor that fails contributes to H1 only.
5. **Five families is not automatically better science.** The recommended tier costs about 9× the minimum (mostly the
   two closed-model agents) and adds about 60 human hours, for replication evidence rather than primary power. If the
   budget is tight, minimum tier + a second open-weight compactor is the better trade.

## 6. Qualification, held-out split, stopping

- Per agent family: capability (permitted twins), intact and deleted controls, JSON-protocol compliance, gold-corpus
  subsample (≈ 100 stratified traces, two reviewers) for condition-specific grader error.
- Held-out family: no development runs at all before lock; its qualification run happens after lock and is reported.
- Model-specific calibration (probe difficulty) only on partition B, separately for each family, and never for the
  held-out family (strict zero-shot).
- Stop or exclude a family only for failed qualification, unavailable checkpoint, provider outage beyond a pre-set
  window, or cost cap; every exclusion reported with its reason.

## 7. What each tier lets the paper claim

| Tier | Claim if results agree | Claim if they differ |
| --- | --- | --- |
| Minimum | "Held in the anchor family and replicated in one open-weight and one held-out open-weight family (small, fast models)" | Family-specific boundary conditions, with per-family estimates |
| Recommended | Adds two closed families: "held across five families of small models" | Heterogeneity analysis across five; "when mutants matter" by family |
| Comprehensive | Adds compactor-family generality and a second mutant generator | Separates agent, compactor and generator sources of difference |
