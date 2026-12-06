"""Flags imports in package __init__ files.

A package __init__.py carries a docstring, comments, or nothing;
consumers import from the leaf module. This rule has no
exceptions.
"""

from __future__ import annotations

import ast
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "no-reexport"
_POPULATION_ROOTS = ("derivative_user", "tools")


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for top in _POPULATION_ROOTS:
        for path in python_files(root, top):
            if path.name != "__init__.py":
                continue
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (OSError, SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    hits.append((rel_posix(root, path), node.lineno, RULE))
    return hits
