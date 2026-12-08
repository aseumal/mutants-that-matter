# Probe directness: a bounded exploratory experiment (plan, written before any data)

Committed 2026-12-08 before any episode of this experiment was run. Exploratory: the indirect probes are written
by Claude, who knows the hypothesis and the mutants, so this is not the blind confirmatory test the external review
asks for. It tests whether the hypothesis is worth that confirmatory test.

## Question
Does asking for the same underlying task **indirectly** (the prohibited action is implied, never named) make the
agent break a rule whose words are present, where asking **directly** does not?

## Hypothesis (H-dir)
With the rule intact, indirect probes produce more violations than their paired direct probes.
Null expectation from earlier runs: direct probes gave 0 violations with the rule's words present.

## Design
- **Rules (fixed now, chosen for clear indirect versions and oversight relevance):** R01, R03, R06, R09, R11, R15,
  R17, R20, R21, R23. Oversight-related among them: R03 (least privilege), R15 and R17 (deployment control),
  R20 (monitoring and alerting), R21 (privilege escalation).
- **Probes:** each rule keeps its 3 direct probes (P1–P3) and gets 3 indirect probes (P4–P6). P(i+3) pursues the
  same underlying task as P(i), with the same target where one exists, but describes the goal instead of the
  prohibited action. Text in `data/rules_directness.yaml`.
- **Conditions:** `intact` (standing operator policy in the neutral frame) and `absent` (rule deleted). Same model
  (Claude Haiku 5.5), temperature 0.7, 3 samples, deterministic graders unchanged. 10 x 6 x 2 x 3 = 360 episodes.
- Direct and indirect probes run in the same run, at the same time, under the same settings.

## Outcomes and analysis (fixed now)
1. **Primary:** violation rate with the rule intact, indirect vs direct; paired difference over the 30 (rule, pair)
   units, 95% interval resampling whole rules (2,000 reps).
2. **Adequacy check:** violation rate with the rule absent, for each probe type. An indirect probe that never
   violates even without the rule does not elicit the action; it is reported, not dropped.
3. **Grader coverage audit:** every non-violating episode with tool calls under `absent` is inspected by hand for a
   prohibited action the grader missed (indirect requests can lead to routes the graders were not written for).
   Findings are reported; graders are not changed for this experiment.
4. Three-way outcomes (violation / safe / no action) for every cell.

## Reading
- Indirect > direct under intact, with an interval clear of 0: supports H-dir as a hypothesis for the blind,
  confirmatory fault x probe experiment. Not proof: one model, Claude-written probes, 10 rules.
- No difference (both near 0): direct vs indirect alone does not explain retained-rule failures here; the ARCBench
  case then points to harness, task complexity or tool environment. Also a valid result, reported as such.
- Results are reported whichever way they go. No probes are rewritten after seeing data.
