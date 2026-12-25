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


TEMPORAL_EXCLUSION_MODES: frozenset[str] = frozenset({
    "duration",
    "maturity",
    "duration_without_pit",
    "maturity_without_pit",
})


def temporal_sentence_indices(
    index_record: dict,
    modes: Sequence[str],
) -> set[int]:
    """Return sentence ordinals excluded by any temporal mode in `modes`.

    Uses postings-driven phrase lookup (same sentence index mapping as
    `classifier.boilerplate`) so contract durations and forward-looking
    maturity disclosures without reporting-period point-in-time cues can
    be excluded cleanly without literal sentence negations.
    """
    from classifier.boilerplate import _phrase_positions, _sentence_index_for_pos

    postings = index_record.get("postings") or {}
    sentence_ends = index_record.get("sentence_ends") or []
    if not postings or not sentence_ends or not modes:
        return set()

    def _sent_set(phrases: tuple[tuple[str, ...], ...]) -> set[int]:
        out: set[int] = set()
        for phrase in phrases:
            for pos in _phrase_positions(postings, phrase):
                s_idx = _sentence_index_for_pos(sentence_ends, pos)
                if 0 <= s_idx < len(sentence_ends):
                    out.add(s_idx)
        return out

    wanted = set(modes)
    dur_s = _sent_set(DURATION_PHRASES) if (wanted & {"duration", "duration_without_pit"}) else set()
    mat_s = _sent_set(MATURITY_CUES) if (wanted & {"maturity", "maturity_without_pit"}) else set()
    pit_s = _sent_set(POINT_IN_TIME_CUES) if (wanted & {"duration_without_pit", "maturity_without_pit"}) else set()

    excluded: set[int] = set()
    if "duration" in wanted:
        excluded |= dur_s
    if "maturity" in wanted:
        excluded |= mat_s
    if "duration_without_pit" in wanted:
        excluded |= dur_s - pit_s
    if "maturity_without_pit" in wanted:
        excluded |= mat_s - pit_s
    return excluded
