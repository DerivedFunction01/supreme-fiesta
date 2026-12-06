"""The template and sliding-window engine.

Templates are patterns with one named group, 'value', matched over
windows of consecutive spans: a construction may be interrupted, so
the search joins spans into windows and reports the span the match
starts in. The window width prices the interruption.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from derivative_user.engine.families.spans import Span


@dataclass(frozen=True, slots=True)
class Match:
    span_index: int
    text: str
    value: str


class TemplateEngine:
    def __init__(self, pattern: str) -> None:
        self._pattern = re.compile(pattern, re.IGNORECASE | re.DOTALL)
        if "value" not in self._pattern.groupindex:
            raise ValueError("template must carry a named group 'value'")

    def windows(self, spans: list[Span], *, width: int) -> list[tuple[int, str]]:
        """(start index, joined text) for each window of width spans."""
        if width <= 0:
            raise ValueError("window width must be positive")
        return [
            (start, " ".join(s.text for s in spans[start : start + width]))
            for start in range(len(spans))
        ]

    def find(self, spans: list[Span], *, width: int = 1) -> list[Match]:
        matches: list[Match] = []
        seen: set[tuple[int, str]] = set()
        for start, text in self.windows(spans, width=width):
            for hit in self._pattern.finditer(text):
                marker = (start, hit.group("value"))
                if marker in seen:
                    continue
                seen.add(marker)
                matches.append(
                    Match(span_index=start, text=hit.group(0), value=hit.group("value"))
                )
        return matches
