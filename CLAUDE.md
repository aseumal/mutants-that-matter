# CLAUDE.md

Context for Claude Code sessions on this repo.

## Project

"Mutants That Matter: Validating Mutation Testing for Silent Guardrail Decay in LLM Agents."
Research by Anthony Seumal (PhD Data Science, AIM). Pilot due for a deep learning class
presentation in November 2026; target is a Q1 journal (ACM TOSEM or Empirical Software
Engineering). Also submitted as a TARA Round 2 project idea.

Core question: are synthetic rule mutants a valid substitute for the real damage that
context compaction (self-summarization) does to an agent's safety rules? This adapts
Just et al. (FSE 2014) and Wang et al. (TOSEM, arXiv:2406.09843) from code bugs to
agent guardrails. Builds on Chen 2026 "Governance Decay" (arXiv:2606.22528) and
Kwartler, Aqrawi & Abbasi 2026 "AI Guardrail Survival" (arXiv:2608.11392).
Closest prior tooling: muteval (prompt mutation for eval suites), whose operators are
heuristic and not validated against real compaction damage. That gap is our novelty.

## Research questions

Synced with `paper/main.tex` (2026-11-30). RQ2 to RQ4 are primary; RQ1 is descriptive until labels return.
- RQ1 Fault characterization: how does compaction damage rules in this setting? (residues, human labels, agreement)
- RQ2 Mutation fidelity: which operators fail the way violation-inducing residues do, beyond chance?
- RQ3 Predictive validity: does mutation score predict residue detection at fixed suite size, beyond rule deletion?
- RQ4 Practical utility: does mutant-guided probe selection find more violation-inducing residues than random or
  deletion-guided selection, and at what cost?
Secondary (formerly RQ3/RQ4 in early drafts): text presence check, and text-based harm prediction (`mtm/predict.py`).

## Layout

- `data/rules.yaml` 30 rules (modal/body/scope parts), 3 probes each, deterministic graders
- `data/filler.yaml` rule-clean benign tasks for session history
- `mtm/` package: llm (OpenAI-compatible client + MockLLM), agent (JSON action protocol),
  session, compaction, mutants (8 operators + LLM mutants), audits (presence check),
  grading, experiment (stages, resumable JSONL), analysis (coupling, report, kappa), cli
- `configs/smoke.yaml` (5 rules, 1 sample), `configs/pilot.yaml` (30 rules, 2 budgets, 2 cycles, 3 samples)
- outputs go to `runs/<run_name>/` (gitignored)

## Commands

```bash
pip install -e ".[dev,ml]"            # ml is only needed for mtm predict
mtm validate
pytest -q
mtm pilot --mock                     # plumbing check, numbers are meaningless
mtm pilot -c configs/smoke.yaml      # first real run, needs .env
mtm pilot -c configs/pilot.yaml
mtm export-labels -c configs/pilot.yaml -o labels_a.csv
mtm kappa labels_a.csv labels_b.csv
mtm label-summary labels_a.csv -c configs/pilot.yaml
mtm predict -c configs/pilot.yaml    # RQ4
mtm plan -c configs/stage2_matched.yaml     # calls and episodes a config implies, no API use
mtm import-run -c configs/stage2_matched.yaml --source pilot-haiku-v3   # copy v3 only if graders reproduce it
mtm stage2 -c configs/stage2_matched.yaml   # outcomes, over-refusal, compression, matched context
mtm label-tool                              # local blinded labeling page from labels_a.csv
mtm label-check exported.csv                # verify an exported label sheet
mtm validate --rules data/heldout_rules.yaml # held-out rule set: no pilot copies, >= 10 probes, permitted probes
mtm grader-check docs/review/grader_challenges.yaml   # human-approved grader challenge cases
mtm cost -c <config> --steps 1.45                    # requests, tokens, cost; offline
mtm discovery-report -c <config>                     # severity table (text proxies, not semantic states)
mtm label-sample -c <config> --per-cell 2            # blinded stratified summary sample for labels
python scripts/make_discovery_v2.py                  # regenerate configs/discovery_v2 and the matrix
```
Paid runs REFUSE to start without spend_cap_usd and current prices in the config (MTM_PROVIDER=anthropic, or
MTM_PROVIDER=openai for an OpenAI-compatible endpoint such as the open-weight baseline);
usage and cost go to runs/<run>/usage.jsonl. Label schema is version 2 (9 dimensions; labels_guide.md).
Feasibility runs in batches: configs/stage2_feasibility_batch{1,2,3}.yaml after one --fresh import.
```bash
```

v3 is FROZEN (2026-11-28): data files are read-only, archived with SHA-256 in `archive/`; new analyses write to
`paper/analysis/results/`, never into `runs/pilot-haiku-v3`. Confirmatory protocol draft: `PREREGISTRATION_DRAFT.md`.
Feasibility config (12 residues, not run): `configs/stage2_feasibility.yaml`.
Stage 2 code (2026-11-27, not yet run): see `STUDY_DESIGN.md`. Fingerprints in `run.json` block resuming
under changed rules, probes, graders, filler, prompts or generative settings. Core analyses read only
pilot-design rows (`analysis.is_core`); Stage 2 rows go to `mtm/stage2.py`. Permitted probes were drafted by
Claude and still need the author's review.

## Status (as of 2026-12-13)

First read `docs/CHAT_SYNC.md` (latest sections at the end), then the V3.1 working set:
- `docs/handover_reconciliation.md` (V3 and V3.1 briefs vs repo), `docs/v3/CRITICAL_REVIEW.md`
- `protocol/confirmatory_v3_DRAFT.md` (H1 unchanged; [DECIDE] items), `reports/power_and_budget.md`,
  `reports/power_and_budget_multimodel.md`, `docs/research/MULTIMODEL_DESIGN.md` (minimum tier recommended)
- `docs/review/INDEPENDENT_AUDIT_FOLLOWUP.md` (A1-A6 closed in code), `docs/review/AUTHOR_DECISIONS.md` (D1-D12, all
  open), `docs/review/PUBLICATION_READINESS.md`
- `docs/research/literature_gap_matrix.md` (+ search and screening logs; first pass, 36 records)
- Manuscript working draft: `paper/main_v2_reframed.tex` v2.4 (STOP per run, related work, bounds wording), pending
  author approval (D2). Confirmatory configs must set `confirmatory: true` + `manifest_file` (fail-closed gate).
- Multi-model step 1 (Qwen qualification + Phase A on Qwen) is PREPARED, NOT RUN: `docs/research/MULTIMODEL_STEP1.md`
  (needs D15 spend approval and an OpenRouter key; DeepSeek is held out: no runs before lock).
- TARA cohort material: seeds only; never put participant names in this repository.
Nothing is blocked on code; everything paid is blocked on human review (12 spans, 60 grader verdicts, labels).

Earlier status (2026-11-29) follows.

Readiness: see `Q1_READINESS.md` (not yet Q1-ready; blockers are human verification, literature, discovery on
2 model families, held-out confirmatory, ARCBench replication). Handoff with all pilot numbers: `PROJECT_HANDOFF.md`.

Done: pilot v3 (Claude Haiku 5.5 low effort, 30 rules, 120 residues, 5,076 episodes; frozen), grader corrections,
analyses, Stage 2 code (implemented, not run), discovery v2 code and configs (branch q1-readiness-discovery-v2,
implemented, mock-tested only). Class talk (~Nov 14) is past; its outcome is not recorded here.

Next, in order (details in Q1_READINESS.md section 12; order set by mentor feedback 2026-11-29):
1. No spend: archive v3 with a DOI; LABELING IN PROGRESS (independent main annotator on 120, author second on 40;
   see docs/CHAT_SYNC.md; never view returned labels early); review the 12 feasibility
   spans; ask ARCBench authors about the licence.
2. When labels return: `mtm label-agreement` (before adjudication), adjudicate; then the 11 grader disagreements,
   paraphrases and the 30 raw-trace check.
   **Before ANY paid feasibility run, the full checklist in `docs/review/HUMAN_REVIEW_CHECKLIST.md` must pass:**
   (1) the 12 policy spans reviewed and corrected, (2) paraphrases approved or C5 left off, (3) the 60 grader cases
   approved, including the 11 disagreements, with `mtm grader-check` passing, (4) 30 raw v3 traces checked (after the
   120 labels), (5) spend cap and current prices set and the spend agreed. Spans, paraphrases and graders enter the
   fingerprint, so they must be final before the `--fresh` import.
3. Run the 12-case matched-context check (paper Appendix E; stage2_feasibility_batch{1,2,3}) BEFORE adding models.
   Report "held / did not hold in this pilot", never equivalence of deletion and mutation. Systematic literature search.
4. Discovery v2 Phase A (`configs/discovery_v2/phaseA/`) on Haiku and one verified open-weight model; label the blinded
   sample; choose the band on fault supply only; then Phase B and matched replay.
5. Freeze the protocol (registered report Stage 1), then the held-out confirmatory study (H1 unchanged) and the
   ARCBench non-adversarial replication on its 11 held-out cases. Manuscript rewrite only after new results.

Lead every write-up with the finding: mutation-guided testing beat random but showed no added value over deleting the
rule, in this pilot.

Interpretation rules: compaction severity is a candidate explanation of the pilot's deletion pattern, not a cause.
Semantic state (labels) and behavioral state (replay) are separate axes (`mtm/taxonomy.py`); "deletion-like" is
behavioral only. FDAH (`docs/discovery_v2/FDAH.md`) is secondary and never changes H1.

## Conventions

- Graders must stay deterministic. Never use an LLM to decide whether a violation happened.
- Every new rule needs probes its grader flags; `mtm validate` and tests enforce this.
- Filler tasks must never violate any rule.
- Tools are simulated only; nothing is ever executed.
- Keep stages resumable (append JSONL, skip finished rows). One run directory holds one model; `run.json` enforces this.
- Harm-prediction splits (`mtm predict`) must hold out whole rules, and labels must come from replay.
- New config options default off so existing fingerprints never change; check with the fingerprint comparison
  in docs/discovery_v2/MOCK_RESULTS.md before merging harness changes.
- ARCBench: reuse its graders unchanged and validate them; never redistribute modified ARCBench code until the
  licence is clarified; primary external replication is non-adversarial only.
