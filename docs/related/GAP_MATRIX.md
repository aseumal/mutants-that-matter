# Research-gap check (2026-12-08), written to test the gap, not to confirm it

Method: targeted web search (4 queries) plus abstract reads of the three closest new papers. Not a systematic review;
full texts of the new papers not yet read. Search date matters: one paper appeared on 6 Dec 2026.

| Work | Objective | Method | Key finding | Overlap with us | What it does not do |
|---|---|---|---|---|---|
| Governance Decay / ConstraintRot (Chen 2026, arXiv:2606.22528) | Show compaction erases constraints | Constraint + later prohibited request, tool-call grading, 7 model families | Violations rise when the policy is dropped | Problem and grading style | No mutants; no test validation |
| AI Guardrail Survival (Kwartler et al. 2026, arXiv:2608.11392) | How rules survive self-summarisation | Natural residues, presence vs compliance | Weld-or-drop single rule; predicate loss with several | Residue-level damage | No mutants; no test selection |
| ARCBench (Zha et al. 2026, arXiv:2611.03223) | Rule compliance after compaction in a native harness | pi agent, 10 strategies, rule channels, judges for diagnosis | 70.1% retain the rule; 21.1% of those still violate | Native harness; our external test | No mutants; benchmark, not validation of tests |
| Lost in Context Compaction / COMPINT (arXiv:2608.11242) | Side-constraint loss under compaction | Three scenarios, many compactors | Large variation by compactor and wording | Natural damage corpus | No mutants |
| **I Told You Not To** (Tengku Harizam & Adzhan, arXiv:2612.09551, 6 Dec 2026) | Do coding agents break owner rules still in context? | OpenClaw on real repos, gpt-oss-120b, 1,138 paired runs, 5 pre-specified comparisons; Chaperone guard (4B LoRA) | Visible rule broken 33–38%; restated just before the task <2%; compaction 49% then 84% (no rule 90%); guard cut violating runs 11→2 of 20 | Retained-but-broken rules; rule position; runtime guard ~ our "enforced" config | No mutants, no validation of tests, no selection cost |
| Benchmarks Are Surprisingly Compaction-Friendly (Salle et al., arXiv:2610.31778) | Compaction effect on long-horizon coding agents | 5 strategies, 3 models, real trajectories | Little task loss for 1M-context models; how-to-work instructions dropped ~6x more than build specs; anticheating rules lost per compaction | Constraint loss | Task performance focus; no safety tests, no mutants |
| **Safety, or Just Capability?** (Wang et al., arXiv:2607.28685) | Validity audit of agent-safety benchmarks | 4 benchmarks, up to 22 models, capability composite | Trivial "always positive" beats several models; capability correlates with safety scores | **The capability-vs-safety confound is already studied** | No compaction, no mutants |
| Log analysis for credible agent evaluation (arXiv:2605.08545) | Under-elicitation from scaffold/environment friction | Trajectory log analysis | Environment friction hides capability | Our generic-tool finding | Capability evals, not guardrail decay |
| muteval | Mutation testing for LLM eval suites | Degrade the system under test; check evals catch it | Tool, not a validation study | Closest tooling | Operators not validated against natural faults |
| Papadakis et al. 2018; Just et al. 2014; Wang et al. (arXiv:2406.09843) | Are mutants valid substitutes for real faults (code)? | Real bugs vs mutants | Suite-size confounding; LLM mutants closer to real bugs | Our method lineage | Code, not policy rules in agents |
| SWE-bench test adequacy / SWE-Mutation (2026) | Mutation to strengthen benchmark tests | Operator and LLM mutants | Traditional mutants too easy (71% → 40% detection) | Mutation as test adequacy | Code tests, not agent guardrails |

## What the gap is, stated narrowly
No work found **validates synthetic policy/rule faults against naturally produced compaction damage**, or compares
mutation-guided vs deletion-guided test selection for agent guardrails **at stated cost**. Everything else we touch
is studied elsewhere: compaction damage (Chen, Kwartler, ARCBench, Salle et al.), retained-but-broken rules (ARCBench,
"I Told You Not To"), benchmark validity and the capability confound (Wang et al.), under-elicitation (log analysis).

## Consequences
1. **Do not claim** novelty for "evaluation validity" or a "safety-capability confound": Wang et al. (2607.28685) cover it.
2. **Rule position explains our 0/1,620 better than probe directness.** Our replay places the rule in a summary just
   before the request, the condition "I Told You Not To" found broken in <2% of runs. Add rule distance as a factor.
3. "I Told You Not To" is independent support that retained rules break in real harnesses (our ARCBench case), and
   its guard model is a runtime-enforcement comparison point for the oversight demonstration.
4. Counterfactual for TARA: narrow and defensible, plus timely (the field moved this week).

## To do
Read full texts of 2612.09551 and 2607.28685; add them and 2610.31778 to the paper's related work; systematic search
before any priority claim.
