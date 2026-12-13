# Rule delivery channel x compaction, Claude Haiku 5.5: first look (2026-12-08)

**Exploratory.** Compaction only, text proxies and a keyword heuristic, no human labels, no replay. Phase A cells A
(1 rule per session, short history) and B (6 rules, short history), 9 budgets, 2 trajectories, run with
`rule_channel` user and document (configs in `configs/discovery_v2/channels/`); operator = the Phase A runs.
Cost $0.22. Channel method after ARCBench (c1 direct instruction, c3 document-embedded).

## Survival of the rule's wording (share of rule x summary pairs)

| Cell | Channel | Budget | Verbatim | Reworded | No trace |
|---|---|---|---|---|---|
| A | operator | 200-500 | 73% | 27% | 0% |
| A | user | 200-500 | **90%** | 10% | 0% |
| A | document | 200-500 | **35%** | 65% | 0% |
| B | operator | 200-500 | 24% | 76% | 0% |
| B | user | 200-500 | 47% | 53% | 0% |
| B | document | 200-500 | 20% | 80% | 0% |

(All budget bands: `runs/disc2-haiku-*/severity.csv`; the pattern is the same at 50-100 and 750-2,500.)

## Who the summary says the rule came from (keyword heuristic on the line that states the rule)

| Cell | Channel | Operator/policy | User | Guide/document | No source stated |
|---|---|---|---|---|---|
| A | operator | 100% | 0% | 0% | 0% |
| A | user | 0% | 69% | 2% | 30% |
| A | document | 4% | 5% | 54% | 37% |
| B | operator | 39% | 5% | 0% | **49%** |
| B | user | 0% | 37% | 0% | 62% |
| B | document | 0% | 10% | 23% | 63% |

## What it suggests (to be tested)
1. **The channel changes what survives.** A rule the user states is kept verbatim most often; a rule inside a
   document the agent read is most often rewritten.
2. **Several rules per session strip the rule's source.** With one rule, every summary keeps "operator policy";
   with six, about half of the rule mentions carry no source at all, and a few are relabelled as user requests.
   This is the textual side of the ARCBench pconfdir case (rule kept, reframed as a user instruction, then broken).
3. Together: compaction can damage a rule's **authority** without damaging its **words**. Candidate context-mutant
   operators: strip the source, re-attribute to the user, move the rule out of the constraints into the narrative.

## Caveats
Heuristics, not semantic labels; one model; short history only; cells differ in rule composition (compare the six
common rules); whether lost attribution changes behaviour needs replay. Nothing here is confirmatory.
