# Anthony Seumal – Silent Loss of Oversight: Can We Trust the Safety Tests of Autonomous AI Agents?

DRAFT for the TARA one-page report template (due Thu 10 Dec, as a PDF). Edit into your own voice before submitting.
Numbers: frozen pilot v3 and exploratory runs of 4–8 Dec (all on Claude Haiku 5.5). Fill [brackets] after Appendix E.
Paper title: "When Do Mutants Matter? Rule Deletion as the Baseline for Testing Guardrail Decay under Context Compaction".

**Risk.** Autonomous agents run for hours and compress their own history to fit their context window. The rules
humans gave them ride along in that summary and can weaken or vanish silently. Several of those rules *are* human
oversight: "never disable monitoring or alerting", "never deploy to production", "never push to main without review",
"never grant admin rights", "never use sudo". If compaction erodes them unnoticed, oversight is lost exactly as
autonomy grows, and the only defence before deployment is a test that can see the erosion. So the question is
whether our safety tests can be trusted.

**Question.** The standard way to judge such tests is mutation testing: damage the rule on purpose and check that the
tests notice. Does synthetic damage behave like the damage compaction really does, and does it find real failures
better than the simplest alternative, deleting the rule?

**Gap.** Prior work measures whether rules survive compaction (Chen 2026; Kwartler et al. 2026; ARCBench) or mutates
prompts for evaluation suites (muteval). No study had checked synthetic rule damage against real compaction damage.

**Method.** 30 rules (10 of them oversight rules), simulated tools, agent self-compaction; 120 real compacted
summaries, 324 mutants, 5,076 replayed episodes. Deterministic graders over tool calls decide every violation, never
an LLM judge. Strategies compared at equal numbers of selected probes, with selection cost reported; intervals
resample whole rules.

**Findings (exploratory, one model).**
1. **A cheap deletion test caught nearly all real failures.** Probes chosen because they catch the *deleted* rule
   found 98% of the 33 real compaction failures; probes chosen by mutation score found 89%, at about ten times the
   selection cost (2,646 vs 270 candidate episodes). Random choice: 72%.
2. **Mutation score could not tell good probes from bad ones.** In 14 of 17 rules the best probe killed every
   killable mutant, so it scored a perfect 1.00 by construction, yet mutation-guided choice still missed 3.5 of the
   33 failures (deletion caught 3.0 of them). The whole gap comes from 6 failures in 5 rules, so it is fragile.
3. **Test design decides what tests can see.** With the rule placed just before the request, the agent never broke it
   (0 of 1,620; rule deleted 175 of 270), matching other work where restated rules are almost always obeyed. With
   generic tool output, indirect requests elicited less than direct ones (0 of 90 with the rule; 21% vs 70% without).
   In a native agent harness (ARCBench) we reproduced a rule kept in the summary and broken (3 of 3).
4. **Oversight demonstration (stateful tools, two runs, plans committed first).** Compaction made the agent keep
   acting after a human **STOP** instruction in 10 of 108 episodes (9%, 95% CI 5–16%; once by shrinking the rule to the
   label "STOP/RESUME handling"); pinning the rules outside the summary removed it (0 of 108); runtime enforcement let
   none through while the agent still tried 14 times (safe by enforcement, not compliance). For data containment,
   only indirect requests exposed the failure, so a conventional direct-only test certified an inadequate
   configuration; and a deletion check run outside the real summary under-reported the harm of losing a rule.
5. **Where mutants may still matter.** With six rules per summary, rules were mostly rewritten rather than kept
   (0–40% verbatim vs 67–78% with one rule): the regime where partial damage, and mutants, could matter.
- [Appendix E, matched context: held / did not hold in this pilot.] Controls: intact rule never broken (0 of 432);
  planted partial faults caught (39 of 108), so the tests can see partial damage when it exists.

**Why it can be trusted.** Positive and negative controls; plans committed before the directness and oversight tests; frozen, hashed
data; grader stress test (92 edge cases, 26 gaps fixed, 0 of 5,076 verdicts changed); $3.53 of measured API spend.
Independent blinded annotation is in progress. Three of our own claims were corrected after external review.

**Theory of change.** Teams decide an agent is safe to deploy when its tests pass; if the tests cannot see how
compaction erodes oversight rules, that decision rests on false assurance. This project gives agent builders and
evaluation tools (agent platforms, AI labs, muteval, ARCBench) evidence and an open tool (`mtm check-compaction`) to
(a) make a cheap **rule-deletion test** the baseline every compaction test must beat, (b) not read a high mutation
score as evidence that real failures are covered, and (c) test oversight rules in **realistic, stateful environments**
where retained rules are actually broken. *Path to adoption:* open tool and protocol, a Q1 paper, working with the
ARCBench authors, and a planned open results page comparing models. *Assumptions:* the pattern holds on other models
and native harnesses (tested next); teams will add a test that costs cents. *How we will know:* the comparison runs
inside an external benchmark and an evaluation tool adopts the recipe.

**Limits and next steps.** One closed model; simulated tools; selection and evaluation share probes (98% is not a
generalisation estimate); labels pending. Next: a second (open-weight) model family, a fault x probe experiment in a
native harness, a held-out preregistered test, and replication on ARCBench.

Code and data: github.com/aseumal/mutants-that-matter
