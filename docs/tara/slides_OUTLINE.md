# TARA talk outline: Mutants That Matter (10 min + 3 min Q&A, Sat 12 Dec)

DRAFT. One idea per slide, about 1 minute each. Numbers from the frozen pilot v3; [brackets] are filled after
Appendix E. Judges score scale of risk, theory of change, execution and counterfactual impact equally, so each
slide notes which criterion it serves.

## 1. Title (15 s)
"Mutants That Matter: Do our safety tests catch an agent forgetting its own rules?"
Name, TARA 2026, mentor acknowledged by role.

## 2. The risk (1 min) — *scale of risk*
- Long-running agents summarise their own history to fit the context window.
- The operator's safety rules ride along in that summary, and can weaken or vanish **silently**.
- Show one real residue from v3: original rule vs what survived (pick one where the rule is simply gone).
- Line: "Human oversight is lost without any alarm, exactly as agents get more autonomy."

## 3. How teams would test this (1 min) — *counterfactual*
- Mutation testing: damage the rule on purpose (soften it, narrow it, flip it) and see if the tests notice.
- muteval and similar tools already do this for LLM evals.
- **The unasked question:** does synthetic damage look like the damage agents actually do? Nobody has checked.

## 4. What I built (1 min) — *execution*
- 30 rules, 120 real compaction residues, 324 mutants (8 operators + LLM-written), 5,076 replayed episodes.
- Simulated tools; violations decided by deterministic graders on tool calls, never an LLM judge.
- One diagram: rule -> agent session -> self-summary -> replay probes -> grader.

## 5. Finding 1: real damage is mostly deletion (1 min)
- 33 of 120 summaries made the agent break its rule.
- 27 of those 33 failed exactly like deleting the rule.
- Rule intact: 0 violations in 810 episodes (the baseline is clean).

## 6. Finding 2: deleting the rule tests as well, at a tenth of the cost (1.5 min) — *the headline*
- Bar chart: share of real failures found — deletion-guided 98%, mutant-guided 89%, random 72%.
- Cost: 270 vs 2,646 candidate episodes.
- Mutants beat random (CI [0.05, 0.32]) but not deletion (CI [-0.18, 0.00]).
- Mutation score misjudged the tests: subtle mutants were almost never detected, so probes scored low (median 0.30)
  yet caught 89% of real failures. It understated quality, and cost ten times more.

## 7. Is that just an artefact? (1.5 min) — *execution*
- The obvious objection: residues and mutants were replayed in different contexts.
- Appendix E removes it: same summary, only the rule span changed; planted partial faults as a positive control,
  a sham edit as a negative control.
- [Result: held / did not hold in this pilot; positive control detected in X of Y; sham changed nothing.]
- Also: grader stress test, 92 edge cases, 26 gaps fixed, 0 of 5,076 verdicts changed. Frozen, hashed data.

## 8. Theory of change (1.5 min) — *theory of change*
One diagram, left to right:
**Risk** (passing tests give false assurance; oversight erodes silently)
-> **Outputs** (evidence on which tests catch real damage; open `mtm` harness and protocol; a testing recipe)
-> **Users** (agent platforms, AI labs, evaluation-tool builders: muteval, ARCBench)
-> **Behaviour change** (deletion test as the baseline every compaction test must beat; mutation score no longer
   read as coverage; indirect-task probes)
-> **Outcome** (compaction failures caught before deployment, so oversight is not silently lost).
Say the two assumptions out loud: it holds on other models and real harnesses (next: second model family, ARCBench),
and teams will add a test that costs cents. Say how you will know: the comparison runs inside an external benchmark.

## 9. When does this stop being true? (1 min) — *counterfactual / next steps*
- ARCBench (Nov 2026): in a real agent harness, rules are often **kept but ignored**. Kwartler et al.: several rules
  in one summary produce partial damage.
- Hypothesis: mutants help only when they match the real damage pattern (fault-distribution alignment).
- Next: second model family incl. open-weight, multi-rule sessions, held-out preregistered test, ARCBench replication.

## 10. Close (30 s)
- One sentence: "Before trusting synthetic damage as evidence of safety, check it against the damage agents really do;
  in our pilot, the simplest test won."
- Limits in one line: one closed model, one rule per session, labels pending.
- Repo link.

## Likely Q&A (prepare one-line answers)
- Why only one model? (Cost and time for the pilot; second family is the next step; Baltes et al. guideline.)
- Is 33 failures enough? (No for generalisation; that is why the confirmatory study is preregistered and held out.)
- Why not an LLM judge? (Judges drift; deterministic graders are auditable, and we stress-tested them.)
- Isn't "deletion wins" just because you compacted one rule at a time? (Yes, possibly; that is exactly what the
  multi-rule and ARCBench follow-ups test.)
- What would change your mind? (Mutant-guided selection beating deletion by more than 5 points on held-out faults.)
