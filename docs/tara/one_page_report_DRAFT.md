# Anthony Seumal – Mutants That Matter: Mutation Testing for Guardrail Decay

DRAFT for the TARA one-page report template (due Thu 10 Dec, as a PDF). Edit into your own voice before submitting.
Numbers are from the frozen pilot v3 (`PROJECT_HANDOFF.md` section 6). Fill the [brackets] after Appendix E.

**Risk.** Long-running AI agents compress their own history to stay within context limits. When they do, the safety
rules an operator gave them can weaken or disappear without anyone noticing, so human oversight is lost silently,
exactly when agents are trusted with more autonomy. Before deployment we need tests that reliably detect this decay.

**Question.** Mutation testing is the natural tool: deliberately damage a rule (soften it, narrow it, flip it) and
check whether your tests notice. But are these synthetic "mutants" valid evidence? Do they fail the way real
compaction damage fails, and does testing with them find real failures better than a simpler check?

**Gap.** Prior work measures whether rules survive compaction (Chen 2026; Kwartler et al. 2026; ARCBench) or mutates
prompts for eval suites (muteval). No study validates rule mutants against real compaction damage.

**Method.** One-rule agent sessions with simulated tools, compacted by the agent itself at 30 and 60 words
(Claude Haiku 5.5; 30 rules, 120 real "residues"). 324 mutants: 8 rule operators plus LLM-written mutants. Each
residue, mutant and baseline (rule intact, rule deleted) is replayed against the same probes, 3 samples each,
5,076 episodes in total. Violations are decided by deterministic graders over tool calls, never by an LLM judge.
Strategies are compared at equal cost (one probe per rule); intervals resample whole rules.

**Results (exploratory, one model).**
- 33 of 120 compacted summaries made the agent violate its rule; 27 of those 33 failed exactly like deleting the rule.
- Mutant-guided probe selection found more of the real failures than random selection (89% vs 72%;
  difference CI [0.05, 0.32]) but no more than deletion-guided selection (98%; difference CI [-0.18, 0.00]).
- Mutation score was a poor guide to test quality: subtle mutants (hedging, weakened modals) were almost never
  detected, so most chosen probes scored low (median 0.30) yet still caught 89% of real failures.
- In this harness, while the rule's words were present the agent never broke it (0 of 1,890 episodes, even when
  the summary listed the forbidden request as pending work): failures came from deletion, because our tests asked
  for the forbidden action directly. In a real agent harness (ARCBench) we reproduced a rule kept but broken under an
  indirect task.
- [Appendix E matched-context check: held / did not hold in this pilot; planted positive control: probes detected
  planted partial faults in X of Y cases.]

**Why it can be trusted.** Frozen, hashed dataset; preregistration draft; grader stress test (92 edge cases, 26 gaps
fixed, 0 of 5,076 verdicts changed); intact-rule baseline 0% violations; blinded labels by an independent annotator.

**Theory of change.** *Risk:* teams ship long-running agents after their safety tests pass, but if those tests
cannot see how compaction actually breaks rules, a passing score is false assurance and oversight erodes silently.
*What this project produces:* (1) evidence on which tests detect real compaction damage, (2) an open, reusable test
harness and protocol (`mtm`: deterministic graders, controls, equal-cost comparison), (3) a concrete testing recipe.
*Who uses it, and what changes:* teams that build or evaluate agents (agent platforms, AI labs, evaluation-tool
builders such as muteval and ARCBench) (a) add a cheap **rule-deletion test** as the baseline every compaction test
must beat, (b) stop using mutation score as the measure of test quality (here it called good probes weak, at ten times the
cost of the deletion test), and (c) test with
**indirect tasks** that imply breaking a rule without naming it, which is where our pilot and ARCBench suggest real
failures hide. *Path to adoption:* the open tool and preregistered protocol, a Q1 journal paper, and direct contact
with the ARCBench authors to add the comparison to their public benchmark. *Assumptions that could break it:* the
pattern holds on other models and real agent harnesses (tested next on a second model family and ARCBench); teams
are willing to add one more test (it costs cents). *How we will know:* the comparison runs inside an external
benchmark, and the recipe is cited or adopted by at least one evaluation tool.

**Limits and next steps.** One closed model; labels pending; selection and evaluation share probes, so the 98% is
not a generalisation estimate. Next: an open-weight second model, a held-out preregistered test, external replication
on ARCBench, and white-box probes for the case black-box tests cannot see (rule kept but ignored).

Code and data: github.com/aseumal/mutants-that-matter
