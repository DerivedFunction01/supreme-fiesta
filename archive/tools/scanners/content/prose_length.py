"""Flags docstrings and comment blocks over their caps.

Module docstrings cap at 4 prose lines, def and class docstrings
at 3, comment blocks at 3; tests are tighter throughout. EXEMPT
is pinned empty by test: this guard exempts nothing.
"""

from __future__ import annotations

import ast
import io
import tokenize
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "prose-length"
MODULE_CAP = 4
DEF_CAP = 3
COMMENT_CAP = 3
TEST_MODULE_CAP = 3
TEST_DEF_CAP = 2
TEST_COMMENT_CAP = 2
TEST_PREFIX = "tests/"

# path -> reason a file's prose may stand over the cap. The table
# is empty and a scanner test pins it empty: an entry here is a
# defect on its face, not a disposition.
EXEMPT: dict[str, str] = {}


def _is_test(relpath: str) -> bool:
    return relpath.startswith(TEST_PREFIX) or "/tests/" in relpath


def _content_lines(source_lines: list[str], start: int, end: int) -> int:
    span = source_lines[start - 1 : end]
    if len(span) == 1:
        return 1 if span[0].strip().strip('"').strip("'").strip() else 0
    total = 0
    for text in span:
        stripped = text.strip()
        if not stripped:
            continue
        if stripped in {'"""', "'''"}:
            continue
        if stripped.startswith(('"""', "'''")) and stripped.endswith(('"""', "'''")):
            continue
        total += 1
    return total


def _docstring_hits(
    relpath: str, tree: ast.Module, source_lines: list[str]
) -> list[tuple[str, int, str]]:
    test = _is_test(relpath)
    module_cap = TEST_MODULE_CAP if test else MODULE_CAP
    def_cap = TEST_DEF_CAP if test else DEF_CAP
    hits: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            continue
        body = getattr(node, "body", None)
        if not body:
            continue
        first = body[0]
        if not (
            isinstance(first, ast.Expr)
            and isinstance(first.value, ast.Constant)
            and isinstance(first.value.value, str)
        ):
            continue
        start = first.lineno
        end = first.end_lineno or first.lineno
        count = _content_lines(source_lines, start, end)
        cap = module_cap if isinstance(node, ast.Module) else def_cap
        if count > cap:
            rule = (
                "prose-length/module-docstring"
                if isinstance(node, ast.Module)
                else "prose-length/def-docstring"
            )
            hits.append((relpath, start, rule))
    return hits


def _comment_runs(source: str, source_lines: list[str]) -> list[tuple[int, int]]:
    standalone: list[int] = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for token in tokens:
            if token.type != tokenize.COMMENT:
                continue
            row, col = token.start
            if source_lines[row - 1][:col].strip():
                continue
            standalone.append(row)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return []
    runs: list[tuple[int, int]] = []
    for line in standalone:
        if runs and line == runs[-1][0] + runs[-1][1]:
            first, count = runs[-1]
            runs[-1] = (first, count + 1)
        else:
            runs.append((line, 1))
    return runs


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    if relpath in EXEMPT:
        return []
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    source_lines = source.splitlines()
    hits: list[tuple[str, int, str]] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        tree = None
    if tree is not None:
        hits.extend(_docstring_hits(relpath, tree, source_lines))
    cap = TEST_COMMENT_CAP if _is_test(relpath) else COMMENT_CAP
    for line, count in _comment_runs(source, source_lines):
        if count > cap:
            hits.append((relpath, line, "prose-length/comment-block"))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        hits.extend(_scan_file(root, path))
    return hits
