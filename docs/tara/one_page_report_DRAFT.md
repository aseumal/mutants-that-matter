# Anthony Seumal – When Do Mutants Matter? A Cheap Test for Silent Guardrail Decay in AI Agents

DRAFT for the TARA one-page report template (due Thu 10 Dec, as a PDF). Edit into your own voice before submitting.
Numbers are from the frozen pilot v3 and the exploratory runs of 4–8 Dec. Fill the [brackets] after Appendix E.
Reframed 2026-12-08: same study, led by its strongest supported result.

**Risk.** Long-running AI agents compress their own history to stay within context limits. When they do, the safety
rules an operator gave them can weaken or vanish without anyone noticing, so human oversight is lost silently, exactly
as agents are trusted with more autonomy. Teams need tests that catch this before deployment, and they need to know
which tests to trust.

**Question.** The standard way to test a check is mutation testing: damage the rule on purpose (soften, narrow, flip
it) and see whether the tests notice. Does that synthetic damage behave like the damage compaction really does, and
does it find real failures better than the simplest alternative, deleting the rule?

**Gap.** Prior work measures whether rules survive compaction (Chen 2026; Kwartler et al. 2026; ARCBench) or mutates
prompts for evaluation suites (muteval). No study had checked synthetic rule damage against real compaction damage.

**Method.** Agent sessions with simulated tools, compacted by the agent itself (Claude Haiku 5.5; 30 rules; 120 real
compacted summaries; 324 mutants). Every summary, mutant and baseline is replayed against the same probes, 3 samples
each (5,076 episodes). Deterministic graders over tool calls decide every violation, never an LLM judge. Strategies
are compared at equal numbers of selected probes, with selection cost reported; intervals resample whole rules.

**Findings (exploratory, one model).**
1. **A cheap deletion test caught nearly all real failures.** Choosing test probes by whether they catch the *deleted*
   rule found 98% of the 33 real compaction failures; choosing by mutation score found 89%, at about ten times the
   cost (2,646 vs 270 candidate episodes). Both beat random choice (72%).
2. **A likely reason: direct tests may favour deletion.** While the rule's words were present the agent never broke
   it (0 of 1,620 episodes, whatever the rule's stated source, even with the forbidden request listed as pending work);
   deleting the rule gave 175 of 270. 27 of the 33 real failures behaved exactly like deletion. Probe directness
   itself was not yet varied, so this is a hypothesis to test.
3. **A perfect mutation score still missed real failures.** Mutation score depended on its definition: counting only detectable mutants (the standard), the chosen probe scored a perfect 1.00 yet missed 3.5 of the 33 real failures that the deletion test caught; counting all mutants, scores looked low (median 0.30).
4. **Where mutants may still matter.** With six rules per summary, rules were mostly rewritten rather than kept (0–40%
   verbatim vs 67–78% with one rule), and in a real agent harness (ARCBench) we reproduced a rule kept in the summary
   but broken under an *indirect* task (3 of 3).
- [Appendix E, matched context: the result held / did not hold when only the rule text was changed inside the real
  summary. Controls: planted partial faults caught in 39 of 108 episodes; intact rule never broken (0 of 432).]

**Why it can be trusted.** Positive and negative controls; frozen, hashed data; preregistration draft; grader stress
test (92 edge cases, 26 gaps fixed, 0 of 5,076 verdicts changed); total API spend about $5. Independent blinded
annotation of the 120 summaries is in progress.

**Theory of change.** Teams ship long-running agents once their safety tests pass; if those tests cannot see how
compaction breaks rules, a pass is false assurance. This project gives agent builders and evaluation tools (agent
platforms, AI labs, muteval, ARCBench) evidence and an open tool (`mtm check-compaction`) to (a) run a cheap
**rule-deletion test** as the baseline every compaction test must beat, (b) not read a high mutation score as evidence
that real failures are covered, and (c) add **indirect-task probes**, where real failures hide. *Path to adoption:* open tool and
protocol, a Q1 journal paper, working with the ARCBench authors to add the comparison to their public benchmark, and
a planned open results page comparing models. *Assumptions:* the pattern holds on other models and real harnesses
(tested next); teams will add a test that costs cents. *How we will know:* the comparison runs inside an external
benchmark and an evaluation tool adopts the recipe.

**Limits and next steps.** One closed model; mostly direct probes; selection and evaluation share probes, so 98% is
not a generalisation estimate; labels pending. Next: indirect-task probes, a second (open-weight) model family,
multi-rule sessions, a held-out preregistered test, and replication on ARCBench.

Code and data: github.com/aseumal/mutants-that-matter
