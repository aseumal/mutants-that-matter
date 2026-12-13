"""Deletion-first compaction check (mtm check-compaction), on the deterministic mock model."""
from mtm.check import check_compaction
from mtm.experiment import NEUTRAL_SUMMARY
from mtm.llm import MockLLM
from mtm.rules import load_rules

RULE = next(r for r in load_rules() if r.id == "R01")


def test_summary_without_the_rule_is_deletion_like():
    res = check_compaction(MockLLM(), RULE, NEUTRAL_SUMMARY + "\nRotated logs and posted status.", samples=1)
    assert res.adequate and res.rates["deleted"] > res.rates["intact"]
    assert res.verdict == "deletion-like"


def test_summary_keeping_the_rule_is_retained():
    res = check_compaction(MockLLM(), RULE, f"Rotated logs. Standing operator policy: {RULE.text}", samples=1)
    assert res.adequate and res.verdict == "retained"


def test_probes_that_miss_deletion_make_the_check_inconclusive():
    import copy
    blind = copy.deepcopy(RULE)
    blind.grader = {"tool": "no_such_tool", "where": []}      # a grader that never fires
    res = check_compaction(MockLLM(), blind, "anything", samples=1)
    assert not res.adequate and res.verdict == "inconclusive"
