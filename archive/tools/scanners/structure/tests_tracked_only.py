"""Flags test strings that reference runtime or frozen paths.

Tests read tracked fixtures and temp dirs only: a string naming
a var/ path or a frozen/ snapshot is a finding. Exempt by name:
the test that pins the paths home's var/ layout as data.
"""

from __future__ import annotations

import ast
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "tests-tracked-only"
EXEMPT_NAMES = frozenset({"test_paths.py"})
FORBIDDEN_SUBSTRINGS = ("var/", "frozen/")


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    hits: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if any(bad in node.value for bad in FORBIDDEN_SUBSTRINGS):
                hits.append((rel_posix(root, path), node.lineno, RULE))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        parts = path.relative_to(root).parts
        if "tests" not in parts or path.name in EXEMPT_NAMES:
            continue
        hits.extend(_scan_file(root, path))
    return hits
