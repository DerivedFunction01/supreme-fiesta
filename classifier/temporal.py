"""Duration vs. time temporal classification for token spans.

Separates three distinct temporal roles so contract tenors and remaining
terms are never conflated with reporting-period `{fy}` anchors:
- duration: contract tenor, remaining term, and payment frequency phrases
- maturity: forward-looking maturity/expiration cues
- point_in_time: fiscal-year and reporting-period boundary cues
"""

from __future__ import annotations

from typing import Sequence

DURATION_PHRASES: tuple[tuple[str, ...], ...] = (
    ("one", "month"),
    ("three", "months"),
    ("six", "months"),
    ("one", "year"),
    ("two", "years"),
    ("five", "years"),
    ("ten", "years"),
    ("less", "than", "one", "year"),
    ("one", "to", "three", "years"),
    ("three", "to", "five", "years"),
    ("more", "than", "five", "years"),
    ("remaining", "term"),
    ("weighted", "average", "term"),
    ("weighted", "average", "maturity"),
    ("monthly",),
    ("quarterly",),
    ("semiannually",),
    ("annually",),
)

MATURITY_CUES: tuple[tuple[str, ...], ...] = (
    ("maturing", "in"),
    ("expected", "maturity"),
    ("maturity", "of"),
    ("due", "in"),
    ("expire", "in"),
    ("expiring", "in"),
    ("expires", "in"),
)

POINT_IN_TIME_CUES: tuple[tuple[str, ...], ...] = (
    ("as", "of"),
    ("fiscal", "year", "ended"),
    ("year", "ended"),
    ("period", "ended"),
    ("december", "31"),
    ("at", "year", "end"),
)


def _find_phrase_hits(tokens: Sequence[str], phrases: tuple[tuple[str, ...], ...]) -> list[dict]:
    low = [t.lower() for t in tokens]
    n = len(low)
    hits: list[dict] = []
    for phrase in phrases:
        m = len(phrase)
        for i in range(n - m + 1):
            if tuple(low[i : i + m]) == phrase:
                hits.append({"start": i, "end": i + m, "text": " ".join(phrase)})
    hits.sort(key=lambda h: (h["start"], h["end"]))
    return hits


def _classify_fy_relative(tokens: Sequence[str], fiscal_year: int) -> list[dict]:
    out: list[dict] = []
    for i, tok in enumerate(tokens):
        if len(tok) == 4 and tok.isdigit():
            yr = int(tok)
            diff = yr - fiscal_year
            if -5 <= diff <= 10:
                slot = "{fy}" if diff == 0 else (f"{{fy+{diff}}}" if diff > 0 else f"{{fy{diff}}}")
                out.append({"pos": i, "year": yr, "slot": slot, "offset": diff})
    return out


def classify_temporal_span(tokens: Sequence[str], fiscal_year: int | None = None) -> dict:
    """Classify duration, maturity, point-in-time, and `{fy}`-relative cues in `tokens`."""
    return {
        "duration": _find_phrase_hits(tokens, DURATION_PHRASES),
        "maturity": _find_phrase_hits(tokens, MATURITY_CUES),
        "point_in_time": _find_phrase_hits(tokens, POINT_IN_TIME_CUES),
        "fy_relative": _classify_fy_relative(tokens, fiscal_year) if fiscal_year is not None else [],
    }
