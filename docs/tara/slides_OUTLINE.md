# TARA talk outline: Who Tests the Safety Tests? (10 min + 3 min Q&A, Sat 12 Dec)

DRAFT, reframed 2026-12-08 around the strongest supported result. One idea per slide, about 1 minute each.
Judges score scale of risk, theory of change, execution and counterfactual impact equally; each slide names the
criterion it serves. [Brackets] are filled after Appendix E. Say "in our pilot" and "one model" every time you
state a number.

## 1. Title (15 s)
"Who Tests the Safety Tests? Silent Loss of Oversight in Autonomous AI Agents"
(final, frozen 2026-12-08)
Name, TARA 2026, mentor acknowledged by role.

## 2. SCALE OF RISK (1 min) — criterion slide
*How likely is it that the threat this project addresses could contribute to a catastrophic outcome?*
- **The threat:** autonomous agents silently lose the human-imposed limits on their actions (stop, approval, least
  privilege) when they compress their own memory, and our safety tests do not notice.
- **Where it sits among catastrophic risks:** the MIT AI Risk Initiative review (Save et al. 2026) finds 95 published
  existential-risk scenarios in 8 families; the literature concentrates on *Unilateral Takeover* and *Incremental
  Handover* ("humans irrevocably delegate authority to AI systems"). Silent loss of oversight constraints is a
  mechanism inside the handover path. [airisk.mit.edu/existential-risks]
- **Expert estimates:** of 2,778 AI researchers surveyed, 38–51% gave at least a 10% chance that advanced AI leads to
  outcomes as bad as human extinction; median about 5% (Grace et al., JAIR 2025, arXiv:2401.02843).
- **The exposure is growing fast:** the length of task AI agents complete autonomously has doubled about every 7
  months since 2019, faster since 2024 (METR, arXiv:2503.14499; 2026 update). Longer tasks mean more memory
  compaction, so more chances to lose a rule. The International AI Safety Report 2026 names loss of control and notes
  agents' autonomous time horizons are "lengthening rapidly".
- **The failure is real today:** coding agents broke owner rules still in context in 33–38% of runs, 49–84% after
  compaction (arXiv:2612.09551, Dec 2026). In my study, compaction made an agent keep acting after a human **STOP**
  instruction in 9% of episodes over two runs (10/108, 95% CI 5–16%); 0/108 with the rules pinned.
- **Honest bound:** I measure a mechanism of oversight loss in simulation, not the probability of catastrophe.

## 3. THEORY OF CHANGE (1.5 min) — criterion slide (traced backwards from the risk)
*If a dedicated team of 3 worked on this for 6–12 months, how likely is it to reduce the risk?*
Backwards chain, each link with its evidence:
1. **Goal:** humans keep effective oversight of long-running agents (no silent loss of stop / approval / privilege limits).
2. **That requires** labs and deployers to *detect* constraint decay before deployment and to choose protections that
   work. *Evidence that evaluations drive these decisions:* 16 companies signed the Frontier AI Safety Commitments
   (Seoul 2024), committing to publish frameworks with risk thresholds that evaluations decide.
3. **That requires** safety tests that actually expose decay. *Evidence that they may not:* agent-safety benchmarks
   can measure capability rather than safety (Wang et al., arXiv:2607.28685); rules are retained yet broken
   (ARCBench: 21% of retained-rule runs still violate).
4. **That requires** validated test methods: which tests catch real decay, at what cost, and whether they verify
   protections. **This project:** a cheap deletion test caught 98% of real failures vs 89% for mutation-guided tests at
   ~1/10 the cost; mutation scores saturated; for 4 of 5 oversight rules, passing tests could not show the rule was
   doing the work; pinning removed the STOP failures (0/108) and enforcement blocked every attempt while attempts continued, the
   distinction AI Control (Greenblatt et al. 2024) builds on; deletion checks must run inside the real summary.
- **What 3 people x 6–12 months would deliver:** a validated compaction-robustness protocol across model families and
  native harnesses (ARCBench, real repositories), with protection verification (pinned, enforced), contributed to
  public evaluation tools; results sent to safety-framework teams.
- **Precedent for this bet:** validating test methods changed industry practice in software (mutation testing at scale
  at Google, Petrović et al. 2021).
- **Assumptions to test:** the pattern holds across models and real harnesses; evaluation teams adopt a check that
  costs cents.

## 4. EXECUTION (1 min) — criterion slide (small scope, delivered)
*Scope I set: an exploratory pilot on one model: do synthetic rule mutants behave like real compaction damage, and
which test finds real failures better?*
- **Delivered:** 30 rules, 120 real compacted summaries, 324 mutants, 5,076 graded episodes; headline answer
  (deletion 98% vs mutants 89%, ~10x cheaper).
- **Beyond scope, each with a plan committed before data:** matched-context controls (intact never broken 0/432;
  planted partial faults caught 39/108), direct vs indirect probes, rule-source tests, an oversight demonstration
  (STOP rule; a replication with two of my design defects fixed), and an external benchmark (ARCBench).
- **Quality:** deterministic graders stress-tested (92 cases, 26 gaps fixed, 0 of 5,076 verdicts changed); frozen,
  hashed data; three external review rounds, errors corrected publicly; total measured API spend $3.53.
- **Not yet:** independent annotation and the final reviewed matched-context run (in progress).

## 5. COUNTERFACTUAL IMPACT (1 min) — criterion slide (novelty matrix)
| Work | Studies compaction damage | Real agent harness | Validates synthetic faults vs real damage | Compares test methods at cost |
|---|---|---|---|---|
| Governance Decay (Chen 2026) | yes | partly | no | no |
| AI Guardrail Survival (Kwartler et al. 2026) | yes | no | no | no |
| ARCBench (Zha et al. 2026) | yes | yes | no | no |
| I Told You Not To (Dec 2026) | yes | yes | no | no |
| muteval (eval mutation tool) | no | no | no (operators unvalidated) | no |
| Safety, or Just Capability? (Wang et al. 2026) | no | yes | no | no (benchmark validity) |
| **This project** | yes | simulated + ARCBench | **yes** | **yes** |
- **What if I hadn't done it?** Teams adopting mutation testing for agent guardrails would pay ~10x more for tests that
  found fewer real failures, and would read saturated mutation scores as coverage.

## 6. What I built and asked (45 s)
- Agent sessions with simulated tools; the agent compacts its own memory; 30 rules, 120 real compacted summaries,
  324 mutants; deterministic graders on tool calls decide every violation (no LLM judge).
- Question: which test should a team trust to catch silent rule loss: mutation testing, or simply deleting the rule?
- One diagram: rule -> session -> self-summary -> replay probes -> grader.

## 7. Headline result (1 min)
- Bar chart, real compaction failures found (33): deletion-guided 98%, mutation-guided 89%, random 72%.
- Cost: 270 vs 2,646 candidate episodes (~10x).
- Mutation score saturated: in 14 of 17 rules the best probe killed every killable mutant, so the score could not tell
  a probe that misses real failures from one that doesn't. The 98 vs 89 gap rests on 6 failures in 5 rules.

## 8. Why, and can we trust it? (1 min)
- Controls: intact rule never broken (0/432); planted partial faults caught (39/108).
- While a rule sat just before the request, the agent never broke it (0/1,620), matching "restated rule broken <2%"
  in real coding agents (arXiv:2612.09551). Indirect requests also gave 0/90 here; retained-but-broken rules appear in
  realistic harnesses (ARCBench case: rule kept, confidential file read 3/3).
- Oversight demo (two runs): after compaction the agent kept acting after STOP in 9% (10/108), once because the rule
  had shrunk to "STOP/RESUME handling"; pinned 0/108; enforcement blocked all 14 attempts (safe by enforcement, not
  compliance). Containment: only indirect requests in stateful tools exposed the failure; a direct-only test
  certified an inadequate configuration.

## 9. Close (30 s)
- "Before trusting a safety test, check it against the failures agents really have. Here the simplest test won, and
  passing tests often could not show the rule was doing the work."
- Limits in one line: one closed model, simulation, labels pending. Next: native harnesses, second model family.
- Repo link.

Timing: slides 1–5 about 4.75 min, slides 6–9 about 3.25 min: 8 min, leaving 2 min buffer.

## Likely Q&A (one-line answers)
- Isn't the deletion test winning just because compaction mostly deleted rules? (Partly, and that is the point: when
  damage is deletion, the deletion test is enough. Our next study uses realistic, stateful environments, where rules survive but break.)
- Why only one model? (Pilot budget and time; an open-weight second family is next, per Baltes et al.)
- Is 33 failures enough? (Not for generalisation; that is why the confirmatory study is preregistered and held out.)
- Why not an LLM judge? (Judges drift; deterministic graders are auditable, and we stress-tested them.)
- Does mutation testing not work, then? (It beat random choice, so mutants carry information; it added nothing over
  deletion here, at ten times the cost. Whether it helps with partial damage is the open question.)
- What would change your mind? (Mutation-guided selection beating deletion by more than 5 points on held-out faults.)
- Your STOP result went from 17% to 6% on replication: is it real? (Same direction in both runs, pooled 9% with a 5–16%
  interval, and pinning gave 0 of 108 in the same summaries. The size is uncertain; the direction held.)
