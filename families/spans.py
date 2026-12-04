"""Span construction: the stage's input contract, one home.

Sentence-boundary cutting, furniture stripping, full entity decode,
and anchor binding were re-implemented per pass. Here they are one
pipeline: raw body text in, anchored spans out, spans at natural
length — never truncated.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
_PAGE_LINE = re.compile(r"^\s*(page\s+)?\d+\s*(of\s+\d+)?\s*$", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class Span:
    text: str
    index: int
    anchor: str


def strip_furniture(text: str, *, extra_patterns: tuple[str, ...] = ()) -> str:
    """Drop furniture lines: page markers and empty lines.

    Furniture is what a page carries that is not content — page
    numbers and their kin. Callers may add patterns for their form;
    the defaults are the generic shapes only.
    """
    patterns = [_PAGE_LINE, *(re.compile(p) for p in extra_patterns)]
    kept = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if any(p.match(line) for p in patterns):
            continue
        kept.append(line)
    return "\n".join(kept)


def cut_sentences(text: str) -> list[str]:
    flat = " ".join(text.split())
    if not flat:
        return []
    return [s.strip() for s in _SENTENCE_END.split(flat) if s.strip()]


def build_spans(body: str, *, anchor: str) -> list[Span]:
    """Body text -> anchored spans: decode, strip, cut, bind."""
    decoded = html.unescape(body)
    cleaned = strip_furniture(decoded)
    return [
        Span(text=sentence, index=i, anchor=anchor)
        for i, sentence in enumerate(cut_sentences(cleaned))
    ]
