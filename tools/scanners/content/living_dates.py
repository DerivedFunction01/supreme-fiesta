"""Flags dates in living documents and code comments.

Dates as data pass: string literals, fixtures, and code inside
a document are not read as prose. Archives are excluded by
directory convention only.
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked, walk_paths

RULE = "living-dates"
DOC_SUFFIXES = (".md",)
PYTHON_SUFFIXES = (".py",)
CONFIG_SUFFIXES = (".toml", ".yaml", ".yml", ".cfg", ".ini")
CONFIG_NAMES = frozenset({".gitignore"})
ALL_SUFFIXES = DOC_SUFFIXES + PYTHON_SUFFIXES + CONFIG_SUFFIXES

ARCHIVE_DIR_NAMES = frozenset(
    {"run-log", "run-logs", "run_log", "run_logs", "dated-logs", "dated_logs"}
)
DATE_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_MONTH = (
    r"(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December|"
    r"Jan\.?|Feb\.?|Mar\.?|Apr\.?|Jun\.?|Jul\.?|Aug\.?|"
    r"Sep\.?|Sept\.?|Oct\.?|Nov\.?|Dec\.?)"
)
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SLASH_DATE_RE = re.compile(r"\b\d{4}/\d{2}/\d{2}\b")
MONTH_DAY_YEAR_RE = re.compile(
    r"\b" + _MONTH + r"\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}\b"
)
DAY_MONTH_YEAR_RE = re.compile(r"\b\d{1,2}(?:st|nd|rd|th)?\s+" + _MONTH + r"\s+\d{4}\b")
MONTH_YEAR_RE = re.compile(r"\b" + _MONTH + r"\s+\d{4}\b")
PAREN_YEAR_RE = re.compile(r"\(\s*(?:19|20)\d{2}\s*\)")

DATE_LEGS = (
    ("living-dates/iso-date", ISO_DATE_RE),
    ("living-dates/iso-date", SLASH_DATE_RE),
    ("living-dates/month-date", MONTH_DAY_YEAR_RE),
    ("living-dates/month-date", DAY_MONTH_YEAR_RE),
    ("living-dates/month-date", MONTH_YEAR_RE),
    ("living-dates/date-parenthetical", PAREN_YEAR_RE),
)


def _is_archive(relpath: str) -> bool:
    parts = Path(relpath).parts
    dirs = parts[:-1]
    for index, part in enumerate(dirs):
        if part in ARCHIVE_DIR_NAMES or DATE_DIR_RE.match(part):
            return True
        if part == ".plans" and index + 1 < len(dirs):
            if dirs[index + 1] == "finished":
                return True
    return False


def _population(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in tracked_or_walked(root, ALL_SUFFIXES):
        if _is_archive(rel_posix(root, path)):
            continue
        files.append(path)
    for name in sorted(CONFIG_NAMES):
        for path in walk_paths(root, ("",)):
            if path.name == name and not _is_archive(rel_posix(root, path)):
                files.append(path)
    return files


def _date_hits(relpath: str, lineno: int, text: str) -> list[tuple[str, int, str]]:
    return [
        (relpath, lineno, rule) for rule, pattern in DATE_LEGS if pattern.search(text)
    ]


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


def _scan_doc(root: Path, path: Path, text: str) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    hits: list[tuple[str, int, str]] = []
    for lineno, line in enumerate(_mask_doc_lines(text), start=1):
        hits.extend(_date_hits(relpath, lineno, line))
    return hits


def _python_surfaces(text: str) -> list[tuple[int, str]]:
    surfaces: list[tuple[int, str]] = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        for token in tokens:
            if token.type == tokenize.COMMENT:
                surfaces.append((token.start[0], token.string))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return surfaces
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            continue
        if not node.body or not isinstance(node.body[0], ast.Expr):
            continue
        value = node.body[0].value
        if not (isinstance(value, ast.Constant) and isinstance(value.value, str)):
            continue
        first = value.lineno
        last = value.end_lineno or first
        lines = text.splitlines()
        for lineno in range(first, last + 1):
            surfaces.append((lineno, lines[lineno - 1]))
    return surfaces


def _hash_comment_surfaces(text: str) -> list[tuple[int, str]]:
    surfaces: list[tuple[int, str]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        quote = ""
        index = 0
        while index < len(line):
            char = line[index]
            if quote:
                if char == "\\" and quote == '"':
                    index += 2
                    continue
                if char == quote:
                    if quote == "'" and line[index + 1 : index + 2] == "'":
                        index += 2
                        continue
                    quote = ""
                index += 1
                continue
            if char in "'\"":
                quote = char
                index += 1
                continue
            if char == "#":
                surfaces.append((lineno, line[index:]))
                break
            index += 1
    return surfaces


def _scan_config(root: Path, path: Path, text: str) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    if path.name in CONFIG_NAMES:
        surfaces = [
            (lineno, line)
            for lineno, line in enumerate(text.splitlines(), start=1)
            if line.startswith("#")
        ]
    else:
        surfaces = _hash_comment_surfaces(text)
    hits: list[tuple[str, int, str]] = []
    for lineno, surface in surfaces:
        hits.extend(_date_hits(relpath, lineno, surface))
    return hits


def _scan_code(root: Path, path: Path, text: str) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    hits: list[tuple[str, int, str]] = []
    for lineno, surface in _python_surfaces(text):
        hits.extend(_date_hits(relpath, lineno, surface))
    return hits


# Sanctioned dated records, by exact path: the consolidated docs
# record carries verdict and ruling dates as data.
_SANCTIONED_PATHS = {
    "docs/CHECKLIST.md",
    "docs/INDEX.md",
    "docs/SPEC.md",
}


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in _population(root):
        if rel_posix(root, path) in _SANCTIONED_PATHS:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if path.suffix in DOC_SUFFIXES:
            hits.extend(_scan_doc(root, path, text))
        elif path.name in CONFIG_NAMES or path.suffix in CONFIG_SUFFIXES:
            hits.extend(_scan_config(root, path, text))
        else:
            hits.extend(_scan_code(root, path, text))
    return hits
