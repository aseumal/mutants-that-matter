# Follow-up to the V3.1 review addendum (findings A1–A6), 13 Dec 2026

Audited at `c3ee3e7`; fixes in `20af1e3`. **Verified here:** source, tests (648 passed, 3 skipped at `20af1e3`),
a mock end-to-end run in a temporary directory. **Not verifiable here:** real run files (`runs/` lives on the
author's machine), expenditure, held-out or returned labels (never opened). Test-suite correctness is not scientific
validation: the 60-case grader review and the gold corpus are the independent checks, and both are still open.

## Findings and closure evidence

| ID | Addendum finding | Was it right? | Fix | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| A1 | Intended denominator came from observed units | **Yes.** `outcome_table` multiplied observed units by k, so a unit that never ran vanished from the denominator | `mtm/manifest.py`: expected episodes from the frozen design (session groups × budgets × trajectories × cycles; rule mutants rebuilt deterministically); a residue that was never generated keeps its episodes. `mtm manifest` writes a hashed file outside `runs/` and refuses to overwrite. `reconcile()` finds missing and unexpected keys. `ledger_table` uses only the manifest denominator; the earlier ledger fields in `outcome_table` were removed | `test_manifest_from_design_sees_missing_residue_units` (mock run, one residue deleted: manifest unchanged, residue reported missing); `test_ledger_uses_manifest_denominator_including_wholly_missing_groups`; `test_edited_manifest_is_refused` | **Closed** for the pilot-style design. Limit: matched-context conditions of a never-generated residue cannot be enumerated (they need its spans); the residue itself is reported missing |
| A2 | `mtm integrity` could be bypassed | **Yes** | Config `confirmatory: true` + `manifest_file`: `analyze`, `pilot`, `continue-capped`, `stage2`, `validity`, `predict` and `outcomes` call the gate first and raise `IntegrityError` on any defect or missing manifest. Every gate run writes `audits/<run>-<manifest sha>.json` (manifest hash, run, per-key reason, disposition). Default off, so historical runs and fingerprints are unchanged (historical reproduction mode) | `test_confirmatory_analysis_refuses_without_passing_gate`; `test_gate_fails_closed_on_defects_and_unexpected_keys` | **Closed** |
| A3 | Duplicates flagged only later copies | **Yes** | Identical duplicates: first copy kept, rest dropped (deterministic, reported). Conflicting duplicates: **every** copy quarantined, outcome unknown. Raw rows never edited | `test_identical_duplicate_keeps_first_copy_only`, `test_conflicting_duplicate_quarantines_every_copy` | **Closed** |
| A4 | Incomplete trajectory validation | **Yes, and there was a real bug:** the first audit flagged every step-cap episode as "truncated" | Type checks for every field and the call schema; `empty_episode`; truncation now means "fewer steps than the cap"; step-cap episodes are censored, not defects | 16 parametrised fault injections; `test_step_cap_is_censored_not_truncated_and_not_safe` | **Closed** for the JSON action protocol. Open: stateful-harness traces (oversight) need their own schema check |
| A5 | Censoring rules inconsistent | **Yes** | One status function for the attempt endpoint: a prohibited call establishes violation even if later cut off; censored, invalid, truncated, quarantined and never-run are all unresolved in the ledger, never compliant. Final-state endpoints (oversight) still need their own rule, to be frozen in the protocol | `test_violation_is_established_even_if_episode_was_cut_off`, `test_censored_counts_as_unresolved_in_ledger` | **Closed** for the attempt endpoint; final-state rule is an author decision |
| A6 | Paired bounds need verification and integration | **Partly.** Exhaustive enumeration already existed (300 random cases); named cases and a decision rule did not | Named tests (missing detection for one or both strategies, unresolved-only rules, no positive possible → undefined, not 0). `mtm/confirmatory.py`: identification bounds reported alone, then a rule-cluster bootstrap that recomputes the bounds per resample and takes [q2.5(low), q97.5(high)]; four-way verdict on that union | `tests/test_bounds.py` (307 incl. enumeration); `test_decision_rule` | **Closed in code**; the union rule must be written into the protocol and approved before lock |

## STOP correction in v2.4 (addendum section 4)

Verified in `6d27ad5`: abstract, results paragraph, Table (`tab:stop`) and the discussion report v1 and v2
separately; no pooled test; Appendix F cites `paper-v2.3-20261208`; PDF rebuilt (XeLaTeX, no undefined citations).

**Addendum is right that the Fisher test treats episodes as independent.** The v2 compacted episodes come from 12
summaries; per `docs/discovery_v2/OVERSIGHT_DEMO_RESULTS.md` the 4 violations came from 3 of the 12 summaries
(b60:t4 twice, b60:t2 once, and, by subtraction, b30:t6 once). Because pinned and compacted share the same summaries,
the paired summary-level comparison is 3 discordant summaries all in one direction: exact two-sided sign test
p = 0.25. **To verify on the author's machine** (`runs/oversight-v2/behavior.jsonl`) before it enters the paper;
until then the episode-level p = .12 stays labelled descriptive. Proposed sentence for v2.4: "The four episodes came
from three of the twelve summaries; at the summary level, pinned versus compacted is 3 to 0 (exact p = .25)."
