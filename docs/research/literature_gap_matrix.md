# Literature gap matrix and novelty verdict (first pass, 13 Dec 2026)

Protocol: `docs/research/LITERATURE_SEARCH_PROTOCOL.md`. Searches: `docs/research/search_log.csv` (10 logged
queries, 13 Dec 2026). Screening: `docs/research/screening_log.csv` (36 records, incl. forward citations of Chen, Kwartler and ARCBench). **First pass, not yet a complete
systematic review:** searches ran through a general web index (with domain filters for ACM, IEEE, Springer and arXiv),
not through each database's own search interface; Google Scholar and Semantic Scholar were not queried directly;
no second screener yet. Full texts were read in part (abstract pages or HTML) for the records marked so in the log.

## 1. What the closest work does and does not do

| Work | Mutates rules/policies? | Natural faults from compaction? | Compares synthetic with natural? | Deletion as a baseline? | Behavioural grading |
| --- | --- | --- | --- | --- | --- |
| Chen 2026, Governance Decay (L01) | No | Yes (ConstraintRot, 7 families) | No | Yes, as a counterfactual mechanism test (policy-removed summary → 60% violation) | Deterministic tool calls |
| Kwartler et al. 2026 (L02) | No | Yes (single cycle) | No | Yes: degraded residues sit with deletion | Deterministic + judge pitfalls |
| ARCBench 2026 (L03) | No | Yes (budget sweep, strategies) | No | Absent-rule category | Deterministic |
| Compaction Cliff 2026 (L05) | Rewrites 50 rules into grammatical variants (robustness, not mutation testing) | Yes, incl. Claude Code /compact | No | No | Rule-text preservation + downstream pass rate |
| Compaction-Friendly 2026 (L06) | No | Yes, incl. **real user sessions** (269 constraints) | No | No | Violation link tested, not significant |
| Chu 2026, Summaries Become Instructions (L07) | Edits natural summaries (delete, neutral filler, oracle rewrite) as interventions | Yes (self-written handoffs) | **No** (edits are interventions, not substitutes) | Deletion arm present | Deterministic ledger |
| Kahani & Bagherzadeh 2026, Mutation Testing for Multi-Agent Workflows (L09, full text) | **Yes**: prompt drop, restriction relax/remove (14 operators) | No ("compaction" never appears) | No (real-fault coupling only cited as background) | No (deletion appears only as mutants, never as a test strategy) | Execution-based kill criteria, gpt-4.1-mini only |
| Tengku Harizam & Adzhan 2026, I Told You Not To (L32, full text) | No (hand-written rules, position varied) | Yes, real coding harness | No | No-rule baseline (90%); compaction reaches 49% then 84% | Deterministic, with blind review of labels |
| muteval, mutagen-llm, eval-mutation-tester (L10–L12) | **Yes**: delete constraints, invert rules, prompt edits | No | No | Delete-constraint operator exists | Suite pass/fail |
| Wang et al. TOSEM; Just et al. 2014; Papadakis et al. 2018 (L13–L15) | Code mutants | Real bugs (code) | **Yes** (the method we adapt) | n/a | Tests |
| Ahmed et al., Realism of DL mutants (L16) | Model/training mutants | Real DL faults | **Yes**, with stochastic coupling metrics | n/a | Repeated training |
| **This paper** | Yes (8 operators + LLM mutants) | Yes (compaction residues) | **Yes** (coupling, Ochiai, false assurance) | **Yes, as the baseline to beat at equal cost** | Deterministic tool calls |

## 2. Novelty verdict

**Supported (as of the 13 Dec 2026 search, first pass):** no work found validates synthetic rule or policy mutants
against natural compaction damage, and none compares mutation-guided with deletion-guided test selection for agent
guardrails. The nearest neighbours each hold one piece: mutation operators for agent prompts and workflows with no
natural-fault comparison (L09–L12); natural compaction damage with no mutation testing (L01–L07); and
mutant-versus-real-fault validity methods in code and deep learning (L13–L16).

**Not novel, so do not claim it:**
1. That compaction silently drops safety rules (L01–L06).
2. That damaged residues mostly behave like deletion: Kwartler et al. already report degraded residues sitting with
   deletion behaviourally (L02), and Chen uses a policy-removed summary as the mechanism test (L01). The pilot's
   27/33 is a *replication* of that pattern in a new harness, not a discovery.
3. That a text-presence check gives false assurance (L02).
4. Mutation operators for prompts as such (L09–L12; `delete constraint` and `invert rule` exist as operators).

**Forward-citation check (13 Dec):** papers citing Chen, Kwartler et al. and ARCBench (L32–L36) measure rule loss,
placement and continuity; none tests mutants. L32 independently replicates two pilot patterns: a rule restated just
before the request almost never fails (1.7%; pilot 0/1,620), and compaction pushes violations towards the no-rule rate.

**The defensible contribution statement:** the first empirical test of whether synthetic rule mutants are *valid
substitutes* for natural compaction damage (coupling and behavioural similarity, after Just et al. and Wang et al.),
and whether mutation-guided probe selection improves on the obvious, cheaper deletion baseline at equal cost.
Phrase "first" with the search date and scope.

## 3. Consequences for the paper (targeted, no rewrite)

1. **Related work must add** L05, L06, L07 and L09 (the four 2026 papers not in v2.4), and cite Wang et al. as the
   published TOSEM article (doi:10.1145/3805038), not only the arXiv preprint.
2. **Reframe the deletion-like result** as consistent with Kwartler et al. and Chen; the new part is what it means for
   test adequacy (mutants add little where damage is deletion-like).
3. **Methods:** cite Ahmed et al. (L16) for coupling and similarity over per-test killing *probabilities* under
   stochasticity; cite Manski (1990) and the ICH E9(R1) estimand framework for `mtm/bounds.py` and the missingness
   ledger (L28).
4. **Multi-model design:** Chen's crossed compactor × agent table finds that violation tracks the *summarizer*, not
   the agent (L01). That supports crossing compactor families in the minimum tier rather than adding agent families.
5. **External validity:** L06's real-session constraints and L05's native `/compact` results support the
   native-compaction requirement; L06's non-significant violation link is a caution that rule loss in text does not
   always change behaviour, which is exactly why this paper grades behaviour.
6. **Scope boundary:** DriftBench (L20) shows constraint violation with recall intact, the analogue of "intact but
   disobeyed", which rule-text mutation cannot represent.
7. **Grader validity:** L22 notes that deterministic single-rule scorers have no defined reliability without a second
   rater. This is a direct argument for the gold corpus and the independent grader review already planned.

## 4. Remaining work for a complete review

Direct queries in ACM DL, IEEE Xplore, Scopus/Web of Science and Semantic Scholar with the protocol strings;
a citation-database forward search (the 13 Dec forward search used a web index); full-text reading of L05, L06, L07
end to end (L09 and L32 done); a second screener on 20% of title/abstract decisions; update before registration and again before
submission.
