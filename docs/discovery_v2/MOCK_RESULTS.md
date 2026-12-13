# Mock execution and test results

2026-11-29, branch `q1-readiness-discovery-v2`. Everything below ran offline, with the deterministic mock model or with no model at all. **Mock numbers say nothing about real models.** The mock writes tiny summaries whatever the budget and obeys any rule whose words it can see; it only exercises the plumbing.

## Test suites

| Suite | Result |
| --- | --- |
| `pytest -q` (this repo) | **188 passed, 3 skipped** (171 before this branch; 17 new in `tests/test_discovery_v2.py`). The skips need the local pilot data or the `anthropic` package |
| `mtm validate` | OK: 30 rules, 90 prohibited and 30 permitted probes, 26 filler tasks |
| Fingerprints of all 15 existing configs, compared with the code on `stage2-pilot-v3` | **Identical** for every enforced component (rules, probes, graders, filler, prompts, config). Only the informational `config_full` hash changes |
| ARCBench `npx vitest run` (commit `a9ff59e`) | **846 passed, 24 skipped** (56 files) |
| ARCBench independent grader probes (`arcbench/grader_probes.ts`) | 43 probes: 35 agree, 4 open readings, **4 differ** (see `ARCBENCH_FEASIBILITY.md`) |

## Mock pipeline runs

| Step | Command | Result |
| --- | --- | --- |
| Phase A, all 5 cells (Haiku configs, mock model) | `mtm compact --mock -c configs/discovery_v2/phaseA/disc2-haiku-{a..e}.yaml` | 864 residue rows (cells A and C: 108 each; B, D and E: 216 each). Every row carries token estimates, compression ratio, severity band, over-budget flag, clause counts and design cell |
| Severity report | `mtm discovery-report --mock -c ...` | One row per budget and cell. Long-history cells: median source about 22,068 estimated tokens |
| Blinded label sample | `mtm label-sample --mock -c ...-c.yaml --per-cell 2` | 18 summaries (9 budgets × 2), blinded ids, no replay fields |
| Phase B plan | `mtm plan --mock -c configs/discovery_v2/phaseB_template/disc2-haiku-c-band.yaml` | 1,872 episodes: intact/absent 288, repeats 72, residues 1,296, full history 216 |
| Phase B replay | `mtm replay --mock -c ...band.yaml` | **1,872 executed = 1,872 planned.** 216 full-history episodes; raw traces on every row |
| Cost estimates | `mtm cost -c <config> --steps 1.45 --price-in 0.1 --price-out 0.5` | See `DISCOVERY_PLAN.md` section 5 and `budget_model_matrix.csv` |

## Defect found and fixed by the mock run

The first Phase B mock replayed **3,024 residue episodes instead of the planned 1,296**. Phase B shares its run with Phase A (to reuse residues), so replay picked up all 9 budgets' residues, not just the band.

Fix: `replay_only_config_budgets: true`, set in the Phase B template; it is off by default. After the fix, executed episodes equal planned.

## Not run

No paid API calls. No real compaction, replay or labels. The open-weight model slug and its weight availability are unverified. The ARCBench policy-variant flag is designed but not written (licence question first).
