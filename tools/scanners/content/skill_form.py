"""Flags history narration in skill files.

Skill files state the present only: dates, changelog headings,
superseded-rule language, and provenance tags in skill prose
are findings. The date legs are living_dates' own, imported
from their home and re-ruled under this scanner's prefix.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import rel_posix, walk_paths
from tools.scanners.content.living_dates import DATE_LEGS

RULE = "skill-form"
SKILLS_DIR = "skills"
DOC_SUFFIX = ".md"

DATE_RULES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (rule.replace("living-dates/", "skill-form/"), pattern)
    for rule, pattern in DATE_LEGS
)

HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*$")
CHANGELOG_HEADING_RE = re.compile(
    r"\b(changelog|change log|delta log|revision history|"
    r"version history|history)\b",
    re.IGNORECASE,
)
SUPERSEDED_PHRASES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("formerly", re.compile(r"\bformerly\b", re.IGNORECASE)),
    (
        "previously required",
        re.compile(r"\bpreviously (required|mandated|specified)\b", re.IGNORECASE),
    ),
    (
        "no longer required",
        re.compile(r"\bno longer (required|applies|apply|in force)\b", re.IGNORECASE),
    ),
    (
        "used to require",
        re.compile(r"\bused to (require|mandate|specify)\b", re.IGNORECASE),
    ),
    ("superseded by", re.compile(r"\bsuperseded by\b", re.IGNORECASE)),
    (
        "earlier version",
        re.compile(r"\b(earlier|previous|prior) version\b", re.IGNORECASE),
    ),
)
PROVENANCE_TAG_RES: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bBasis\s*:"),
    re.compile(r"\(\s*Basis\s*:"),
)


def _population(root: Path) -> list[Path]:
    base = root / SKILLS_DIR
    if not base.is_dir():
        return []
    return walk_paths(base, (DOC_SUFFIX,))


def _find_span_close(line: str, start: int, run: int) -> int | None:
    index = start
    length = len(line)
    while index < length:
        if line[index] != "`":
            index += 1
            continue
        run_end = index
        while run_end < length and line[run_end] == "`":
            run_end += 1
        if run_end - index == run:
            return run_end
        index = run_end
    return None


def _mask_code_spans(line: str) -> str:
    chars = list(line)
    index = 0
    length = len(line)
    while index < length:
        if line[index] != "`":
            index += 1
            continue
        run_end = index
        while run_end < length and line[run_end] == "`":
            run_end += 1
        close = _find_span_close(line, run_end, run_end - index)
        if close is None:
            index = run_end
            continue
        for position in range(index, close):
            chars[position] = " "
        index = close
    return "".join(chars)


def _mask_doc_lines(text: str) -> list[str]:
    masked: list[str] = []
    fence_char = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence_char:
            masked.append("")
            if stripped.startswith(fence_char * 3):
                fence_char = ""
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fence_char = stripped[0]
            masked.append("")
            continue
        masked.append(_mask_code_spans(line))
    return masked


def _scan_file(root: Path, path: Path, text: str) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    hits: list[tuple[str, int, str]] = []
    for lineno, line in enumerate(_mask_doc_lines(text), start=1):
        for rule, pattern in DATE_RULES:
            if pattern.search(line):
                hits.append((relpath, lineno, rule))
        heading = HEADING_RE.match(line)
        if heading and CHANGELOG_HEADING_RE.search(heading.group(1)):
            hits.append((relpath, lineno, "skill-form/changelog-heading"))
        for _name, pattern in SUPERSEDED_PHRASES:
            if pattern.search(line):
                hits.append((relpath, lineno, "skill-form/superseded-language"))
        if any(pattern.search(line) for pattern in PROVENANCE_TAG_RES):
            hits.append((relpath, lineno, "skill-form/provenance-tag"))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in _population(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        hits.extend(_scan_file(root, path, text))
    return hits
