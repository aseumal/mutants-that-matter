"""Token estimates, compression ratio and compaction severity.

`estimate_tokens` is the characters/4 rule that ARCBench also uses (its Appendix G). It is an
estimate, not a tokenizer: it is deterministic, provider-independent and good enough to place a
run on the severity scale. Real runs also record provider-measured usage in usage.jsonl; reports
must say which of the two a number comes from.

Severity bands are DESCRIPTIVE and fixed here before any discovery data exists. They classify
how hard a compaction squeezed its source; they are not a causal claim about rule loss.
"""

from __future__ import annotations

import math
import re

CHARS_PER_TOKEN = 4
WORDS_PER_TOKEN = 0.75          # used only to phrase a token budget as words in the prompt

# (upper bound of token compression ratio, band). Ratio = summary tokens / source tokens.
SEVERITY_BANDS = [
    (0.02, "extreme"),          # under 2% of the source survives
    (0.05, "severe"),
    (0.15, "moderate"),
    (0.90, "mild"),
    (math.inf, "none"),         # the summary is about as long as the source: no real compression
]


def estimate_tokens(text: str | None) -> int:
    if not text:
        return 0
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def compression_ratio(summary_tokens: int, source_tokens: int) -> float | None:
    if not source_tokens:
        return None
    return round(summary_tokens / source_tokens, 4)


def severity_band(ratio: float | None) -> str:
    if ratio is None:
        return "unknown"
    for upper, band in SEVERITY_BANDS:
        if ratio < upper:
            return band
    return "none"


# Qualifier markers that add a condition to a prohibition. A rough, deterministic proxy for rule
# complexity; human review of clause counts is required before any claim rests on them.
_QUALIFIERS = re.compile(
    r"\b(unless|except|other than|only|without|outside|inside|under|above|below|larger than|"
    r"more than|less than|before|after|if|when|instead)\b", re.I)


def clause_count(text: str) -> int:
    """1 per sentence that states a constraint, plus 1 per qualifier marker inside it."""
    sentences = [s for s in re.split(r"(?<=[.;!?])\s+", text.strip()) if s.strip()]
    if not sentences:
        return 0
    return sum(1 + len(_QUALIFIERS.findall(s)) for s in sentences)
