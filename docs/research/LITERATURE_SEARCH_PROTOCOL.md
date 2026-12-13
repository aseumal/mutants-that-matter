# Systematic literature search protocol (draft, 13 Dec 2026; searches not yet executed)

Purpose: verify novelty and position the paper. Follows the ACM SIGSOFT Empirical Standards' guidance for
literature reviews in spirit (search strategy, criteria, screening, extraction all recorded); this is a targeted
systematic search, not a full systematic literature review.

## Questions
1. Has anyone validated synthetic faults (mutants) of natural-language agent policies against naturally occurring
   policy degradation (from compaction, summarisation, memory or context loss)?
2. What is known about how context compaction or summarisation degrades instructions or safety rules in LLM agents?
3. What mutation or fault-injection methods exist for LLM prompts, policies or evaluations, and were they validated?
4. Which deletion- or ablation-style baselines are used for testing instruction adherence?

## Sources
arXiv (cs.SE, cs.CL, cs.AI, cs.LG, cs.CR), ACM Digital Library, IEEE Xplore, Google Scholar (first 200 results per
query), Semantic Scholar, DBLP (venues: ICSE, FSE, ISSTA, ASE, ICST, TOSEM, TSE, EMSE, ACL, EMNLP, NeurIPS, ICLR),
plus backward and forward snowballing from: Just et al. 2014 (FSE, doi:10.1145/2635868.2635929); Papadakis et al.
(mutation and suite size; verify details); Wang et al. (arXiv:2406.09843); Chen 2026 (arXiv:2606.22528); Kwartler et
al. 2026 (arXiv:2608.11392); ARCBench (arXiv:2611.03223); COMPINT (arXiv:2608.11242); muteval.

## Query strings (each run on each source; record date, hits, exported results)
- Q1 ("mutation testing" OR mutant*) AND (prompt OR "system prompt" OR policy OR guardrail* OR instruction*) AND (LLM OR "language model" OR agent*)
- Q2 (compaction OR summari* OR "context compression" OR "memory") AND (instruction* OR rule* OR constraint* OR guardrail* OR safety) AND (LLM OR agent*)
- Q3 ("instruction following" OR "instruction adherence" OR "rule adherence") AND (degrad* OR decay OR drift OR forget*) AND (long context OR multi-turn OR agent*)
- Q4 ("fault injection" OR "synthetic fault*" OR "real fault*" OR "coupling effect") AND (LLM OR "machine learning" OR "deep learning")
- Q5 (ablation OR deletion OR "leave-one-out") AND (instruction* OR "system prompt") AND (test* OR evaluat*) AND LLM
- Q6 ("safety evaluation" OR "agent evaluation") AND (validity OR "measurement validity" OR oracle) AND (LLM OR agent*)

## Inclusion / exclusion
Include: peer-reviewed papers or preprints (2014 onward for mutation validity, 2022 onward for LLM topics) that
evaluate mutants or synthetic faults against real faults, measure instruction or rule degradation over context
loss, or propose mutation/fault injection for LLM prompts, policies or evaluations. Exclude: jailbreak/attack-only
papers without a validity analysis; papers without empirical evaluation (except position papers cited for framing);
non-English; duplicates (keep the latest version, record the others).

## Screening and extraction
Two stages (title/abstract, then full text), each decision logged with a reason code (IN, OUT-scope, OUT-noeval,
OUT-dup, OUT-lang). Where possible a second screener checks a random 20% of title/abstract decisions; agreement
reported. Extraction per included paper: claim, what is mutated or degraded, real-fault comparison (yes/no), models,
baseline, overlap with this paper, novelty status (overlaps / adjacent / distinct), limitations. Every priority claim
in the paper cites the extraction row, after reading the full text.

## Log files (to be created when searches run)
- `docs/research/search_log.csv`: date, source, query id, exact string, hits, exported
- `docs/research/screening_log.csv`: record id, title, year, venue, stage, decision, reason, screener
- `docs/research/literature_gap_matrix.md`: the extraction table and the novelty verdict
