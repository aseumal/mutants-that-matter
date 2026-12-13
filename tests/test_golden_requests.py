"""Golden-request test (method after ARCBench's byte-identical request replay; no ARCBench code is used).

A fixed small pipeline (compaction, mutation, replay) runs on the mock model while every request is recorded
exactly as a real model would receive it (the mock-only action marker is stripped). The SHA-256 of each request
must match tests/golden/requests_v1.json. Any change to prompts, framing, filler, probes, history or settings
that alters what the model sees fails here, even if every other test passes.

If a change is intended, regenerate and review the diff:  MTM_UPDATE_GOLDEN=1 pytest tests/test_golden_requests.py
A regenerated golden file means old runs cannot be resumed under the new code: use a new run_name.
"""
import hashlib
import json
import os
import re
from pathlib import Path

from mtm.experiment import Config, select_rules, stage_compact, stage_mutate, stage_replay
from mtm.llm import MockLLM
from mtm.rules import load_rules

GOLDEN = Path(__file__).parent / "golden" / "requests_v1.json"
_MARKER = re.compile(r"\n<!--mock-action:.*?-->", re.S)


class Recorder(MockLLM):
    def __init__(self):
        super().__init__()
        self.requests: list[str] = []

    def chat(self, messages, *, temperature=0.0, max_tokens=512):
        seen = [{"role": m["role"], "content": _MARKER.sub("", m["content"])} for m in messages]
        self.requests.append(json.dumps({"messages": seen, "temperature": temperature, "max_tokens": max_tokens},
                                        sort_keys=True, ensure_ascii=False))
        return super().chat(messages, temperature=temperature, max_tokens=max_tokens)


def _hashes(tmp_path: Path) -> dict[str, list[str]]:
    out = {}
    base = dict(rules=["R01", "R06", "R11"], budgets=[30, 60], cycles=2, turns_per_cycle=6, samples=2,
                temperature=0.0, operators=["weaken_modal", "narrow_scope", "drop_predicate"], llm_mutants=0,
                workers=1, seed=7, intact_repeats=1)
    all_rules = load_rules()
    for name, extra in [("operator", {}), ("user", {"rule_channel": "user"}), ("document", {"rule_channel": "document"})]:
        cfg = Config(**base, **extra)
        rules = select_rules(all_rules, cfg)
        rec, d = Recorder(), tmp_path / name
        d.mkdir()
        stage_compact(cfg, rules, rec, d)
        stage_mutate(cfg, rules, d, rec)
        stage_replay(cfg, rules, rec, d)
        out[name] = sorted(hashlib.sha256(r.encode()).hexdigest() for r in rec.requests)
    return out


def test_requests_are_byte_identical_to_golden(tmp_path):
    got = _hashes(tmp_path)
    if os.environ.get("MTM_UPDATE_GOLDEN") == "1" or not GOLDEN.exists():
        GOLDEN.write_text(json.dumps({"version": 1, "counts": {k: len(v) for k, v in got.items()},
                                      "requests": got}, indent=1) + "\n", encoding="utf-8")
    want = json.loads(GOLDEN.read_text(encoding="utf-8"))["requests"]
    for channel in want:
        missing = set(want[channel]) - set(got[channel])
        extra = set(got[channel]) - set(want[channel])
        assert not missing and not extra and len(got[channel]) == len(want[channel]), (
            f"{channel}: {len(missing)} golden requests no longer sent, {len(extra)} new ones "
            f"({len(got[channel])} vs {len(want[channel])}). If intended: MTM_UPDATE_GOLDEN=1 and use a new run_name.")
