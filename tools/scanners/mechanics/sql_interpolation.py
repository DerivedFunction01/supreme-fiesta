"""Flags SQL assembled from unescaped values at a query sink.

Only the argument at the sink is inspected: an f-string, a
percent-format, a concatenation with a non-constant operand,
or a .format() call there is a finding. A bound parameter is
never a finding, and a statement composed into a local first
is deliberately unaffected. Modules that must compose SQL at
a sink are declared in _SQL_COMPILER_PATHS, each an audited
claim; tests and scanner infrastructure are exempt.
"""

from __future__ import annotations

import ast
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "sql-interpolation"
_SINKS = frozenset({"execute", "executemany", "executescript"})
_SQL_COMPILER_PATHS: frozenset[str] = frozenset()
_EXCLUDED_PREFIXES = ("tests/", "tools/scanners/")


def _is_constant(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return _is_constant(node.left) and _is_constant(node.right)
    return False


def _interpolates(node: ast.AST) -> bool:
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(part, ast.FormattedValue) for part in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return not _is_constant(node)
    if isinstance(node, ast.Call):
        func = node.func
        return isinstance(func, ast.Attribute) and func.attr == "format"
    return False


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    hits: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        func = node.func
        if not (isinstance(func, ast.Attribute) and func.attr in _SINKS):
            continue
        if _interpolates(node.args[0]):
            hits.append((relpath, node.lineno, RULE))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        if relpath.startswith(_EXCLUDED_PREFIXES) or "tests" in path.parts:
            continue
        if relpath in _SQL_COMPILER_PATHS:
            continue
        hits.extend(_scan_file(root, path))
    return hits
