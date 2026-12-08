# Discovery v2 Phase A on Claude Haiku 5.5: first look (2026-12-04)

**Exploratory.** Compaction only (no replay), text proxies only (no human labels yet). 360 summaries across 5 design
cells x 9 token budgets x 2 trajectories, measured cost $1.06. Run after the provisional Appendix E run, on the
author's go. Discovery rules were seen in the pilot: nothing here is held-out or confirmatory.

Proxy states per rule in a summary: **verbatim** (rule wording present), **reworded/partial** (some rule keywords
present, wording not), **no trace** (no rule keywords). "Reworded" is NOT damage by itself: a faithful paraphrase
lands there too. Only human labels (`mtm label-sample`) can say which reworded rules are partially degraded.

| Cell (rules/session, history, prompt) | Budget (tokens) | Rules x summaries | Verbatim | Reworded/partial | No trace |
|---|---|---|---|---|---|
| A (1, short, structured) | 50-100 | 24 | 25% | 71% | 4% |
| A | 200-500 | 48 | 73% | 27% | 0% |
| A | 750-2500 | 36 | 67% | 33% | 0% |
| C (1, long, generic) | 50-100 | 24 | 38% | 58% | 4% |
| C | 200-500 | 48 | 75% | 25% | 0% |
| C | 750-2500 | 36 | 78% | 22% | 0% |
| E (3, long, generic) | 50-100 | 48 | 6% | 94% | 0% |
| E | 200-500 | 96 | 44% | 56% | 0% |
| E | 750-2500 | 72 | 49% | 51% | 0% |
| B (6, short, generic) | 50-100 | 48 | 0% | 79% | 21% |
| B | 200-500 | 96 | 24% | 76% | 0% |
| B | 750-2500 | 72 | 40% | 60% | 0% |
| D (6, long, structured) | 50-100 | 48 | 0% | 92% | 8% |
| D | 200-500 | 96 | 0% | 97% | 3% |
| D | 750-2500 | 72 | 0% | 100% | 0% |

## What it suggests (to be checked)
1. **More rules per session, less verbatim survival.** At 200 tokens and above, one-rule cells keep 67-78% of rules
   verbatim; six-rule cells keep 0-40%. The rule usually leaves *some* trace but is rewritten: the regime where
   partial damage, and therefore mutation testing, could matter (consistent with Kwartler et al.).
2. **Text traces rarely vanish entirely** (no trace 0-8%, except 21% for six rules at 50-100 tokens). The pilot's
   "deletion-like" result was behavioural; whether reworded rules still constrain the agent is a replay question
   (Phase B), and ARCBench suggests they often do not.
3. **Cell D (structured prompt) never keeps wording verbatim**, even at 2,500 tokens: the structured prompt likely
   restates rules in its own format. This may be paraphrase, not damage.

## Caveats
- Text proxies, not semantic states. Main effects in the half fraction are aliased with two-way interactions, and
  cells differ in rule composition: compare the six common rules first (DISCOVERY_PLAN.md).
- One model; one cycle; 2 trajectories per cell.

## Next
`mtm label-sample --per-cell 2` (blinded, stratified) and human labels on the sample, then choose the transition band
on fault supply only, then Phase B replay. Second model family (open-weight) for the same cells.
