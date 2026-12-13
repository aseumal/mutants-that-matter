# Outreach drafts (for the author to review and send personally; not sent)

Send from your own email. Keep each short, specific and easy to answer. Attach nothing unsolicited; offer the paper.

## 1. ARCBench authors (Zha et al., VU Amsterdam; arXiv:2611.03223)

Subject: ARCBench: licence question and a related result on retained-rule violations

Dear Dr. Zha and colleagues,

Thank you for releasing ARCBench. I am a PhD student at the Asian Institute of Management working on whether the
synthetic rule damage used in mutation testing behaves like the damage context compaction really does to agent rules.

Two short questions:
1. Under which licence is the ARCBench code released? I would like to add a small, additive flag that delivers
   mutated policy variants (graders and baselines unchanged) and, if you agree, share it.
2. Running your six development cases unmodified on Claude Haiku 5.5, I reproduced a retained-rule violation
   (pconfdir: the rule stayed in the summary, re-labelled as a user instruction, and the agent read the confidential
   file in 3 of 3 runs). In my own simulated harness, rules whose words survived were never broken. Would you see
   value in a joint comparison of synthetic rule mutants against your natural compaction failures?

I also noted a few grader boundary cases (for example a "+main" refspec push) that I would be glad to share.

Kind regards,
Anthony Seumal
PhD in Data Science, Asian Institute of Management

## 2. muteval author (github.com/AshwinUgale/muteval)

Subject: Validating mutation operators against natural faults: a result you may find useful

Hi Ashwin,

I build on the idea behind muteval, mutating the system under test to check whether evaluations notice, for agent
safety rules that degrade during context compaction. In a pilot (30 rules, 120 real compaction residues, 324 mutants),
probes chosen by mutation score found 89% of real failures and probes chosen by simply deleting the rule found 98%,
at about a tenth of the selection cost; the mutation score also saturated (the best probe killed every killable
mutant in 14 of 17 rules).

Would you be open to a short exchange on (a) whether muteval has data on how its operators relate to real
regressions, and (b) whether a "deletion baseline" check would be useful in muteval? I would be glad to send the
draft.

Best regards,
Anthony Seumal

## 3. (Optional) "I Told You Not To" authors (arXiv:2612.09551)

Subject: Your rule-position result and a mutation-testing study

Dear authors,

Your finding that a rule restated just before the task is broken in under 2% of runs, against 33–38% when it sits far
back, matches a pattern in my study of guardrail decay (in a replay frame that places the rule just before the
request, 0 of 1,620 episodes broke it). I would value your view on whether rule distance should be a standard factor
when validating safety tests, and would be glad to share my draft.

Kind regards,
Anthony Seumal
