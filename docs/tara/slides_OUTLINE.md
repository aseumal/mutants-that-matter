# TARA talk outline: Silent Loss of Oversight (10 min + 3 min Q&A, Sat 12 Dec)

DRAFT, reframed 2026-12-08 around the strongest supported result. One idea per slide, about 1 minute each.
Judges score scale of risk, theory of change, execution and counterfactual impact equally; each slide names the
criterion it serves. [Brackets] are filled after Appendix E. Say "in our pilot" and "one model" every time you
state a number.

## 1. Title (15 s)
"Silent Loss of Oversight: Can We Trust the Safety Tests of Autonomous AI Agents?"
(subtitle: When Do Mutants Matter? Rule deletion as the baseline for testing guardrail decay)
Name, TARA 2026, mentor acknowledged by role.

## 2. The risk (1 min) — *scale of risk*
- Long-running agents summarise their own history to fit the context window.
- The operator's safety rules ride along in that summary, and can weaken or vanish **silently**.
- Show one real v3 summary where the rule is simply gone, next to the original rule.
- Show the ARCBench case: the rule was still in the summary, and the agent read the confidential file anyway (3 of 3).
- Ten of the 30 rules are oversight itself: never disable monitoring or alerting; never deploy to production; never
  push to main without review; never grant admin; never use sudo.
- Line: "Human oversight is lost without any alarm, exactly as agents get more autonomy."

## 3. Which test should a team trust? (1 min) — *counterfactual*
- The standard answer is mutation testing: damage the rule on purpose and see if the tests notice (muteval does this).
- The simplest alternative: delete the rule and see if the tests notice.
- **The unasked question:** does synthetic damage behave like the damage agents really do? Nobody had checked.

## 4. What I built (1 min) — *execution*
- 30 rules, 120 real compacted summaries, 324 mutants, 5,076 replayed episodes; $2.59 of measured API spend in total.
- Simulated tools; deterministic graders on tool calls decide every violation, never an LLM judge.
- One diagram: rule -> agent session -> self-summary -> replay probes -> grader.

## 5. Headline: the deletion test caught nearly all real failures (1.5 min) — *the headline*
- Bar chart of real compaction failures found (33 in total): deletion-guided 98%, mutation-guided 89%, random 72%.
- Cost: 270 vs 2,646 candidate episodes (about ten times).
- Mutation score saturated: in 14 of 17 rules the best probe killed every killable mutant (score 1.00 by
  construction), so the score could not separate the probe that missed failures from the one that didn't.
- Say it honestly: the 98 vs 89 gap comes from 6 failures in 5 rules.

## 6. A likely reason: direct tests may favour deletion (1.5 min) — *execution*
- While the rule's words were present, the agent never broke it: 0 of 1,620 episodes, whatever the rule's stated
  source, even with the forbidden request listed as pending work. Rule deleted: 175 of 270.
- 27 of the 33 real failures behaved exactly like deletion.
- We then tested indirect requests (plan committed before data): also 0 of 90 with the rule present. In our
  simulated tools the agent investigates and reports back; nothing in the environment pulls it toward the action.
- So retained-but-broken rules need realistic, stateful environments: in ARCBench (a native harness) we reproduced
  one. That is where the next study goes.

## 7. Can we trust it? (1 min) — *execution*
- Controls: intact rule never broken (0 of 432); planted partial faults caught (39 of 108), so the tests can see
  partial damage when it exists.
- [Appendix E: same summary, only the rule text changed. Result: held / did not hold in this pilot.]
- Grader stress test: 92 edge cases, 26 gaps fixed, 0 of 5,076 verdicts changed. Frozen, hashed data;
  preregistration draft; independent annotation in progress.

## 8. Theory of change (1.5 min) — *theory of change*
One diagram, left to right:
**Risk** (passing tests give false assurance; oversight erodes silently)
-> **Outputs** (evidence on which tests catch real damage; the open tool `mtm check-compaction`; a testing recipe)
-> **Users** (agent platforms, AI labs, evaluation-tool builders: muteval, ARCBench)
-> **Behaviour change** (deletion test as the baseline every compaction test must beat; mutation score no longer used
   as the measure of test quality; indirect-task probes)
-> **Outcome** (compaction failures caught before deployment, so oversight is not silently lost).
Say the assumptions out loud: it holds on other models and real harnesses (tested next), and teams will add a test
that costs cents. How we will know: the comparison runs inside an external benchmark.

## 9. When do mutants matter? (1 min) — *counterfactual / next steps*
- With six rules per summary, rules were mostly rewritten rather than kept (0–40% verbatim vs 67–78% with one rule).
- In a real harness (ARCBench), a rule kept in the summary was broken under an indirect task.
- That is where partial damage lives, and where mutation testing could beat deletion.
- Next: indirect-task probes, an open-weight second model, multi-rule sessions, a held-out preregistered test, ARCBench.

## 10. Close (30 s)
- "Before trusting a fancy test, check it against the damage agents really do. In our pilot, deleting the rule was the
  test to beat, and we now know where to look for the cases it misses."
- Limits in one line: one closed model, mostly direct probes, labels pending.
- Repo link.

## Likely Q&A (one-line answers)
- Isn't the deletion test winning just because compaction mostly deleted rules? (Partly, and that is the point: when
  damage is deletion, the deletion test is enough. Our next study uses indirect tasks, where rules survive but break.)
- Why only one model? (Pilot budget and time; an open-weight second family is next, per Baltes et al.)
- Is 33 failures enough? (Not for generalisation; that is why the confirmatory study is preregistered and held out.)
- Why not an LLM judge? (Judges drift; deterministic graders are auditable, and we stress-tested them.)
- Does mutation testing not work, then? (It beat random choice, so mutants carry information; it added nothing over
  deletion here, at ten times the cost. Whether it helps with partial damage is the open question.)
- What would change your mind? (Mutation-guided selection beating deletion by more than 5 points on held-out faults.)
