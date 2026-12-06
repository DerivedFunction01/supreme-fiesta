"""Flags backward-compatibility wording, identifiers, and aliases.

There are no shims: a compatibility phrase in code or comments,
a banned part in an identifier or class name, or a bare CamelCase
alias binding is a finding. Scanner infrastructure is exempt by
design; the mirror test is exempt by name.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "legacy-shims"
INFRA_PREFIXES = ("tools/scanners/",)
EXEMPT_PATHS = frozenset({"tests/tools/test_scanners_structure.py"})

PHRASE_RE = re.compile(
    r"\b(?:backwards?[-_ ]compat\w*"
    r"|deprecat\w*"
    r"|legacy"
    r"|transitional[-_ ]shim\w*"
    r"|compat(?:ibility)?[-_ ]shim\w*"
    r"|kept for (?:backward[-_ ])?compat\w*)\b",
    re.IGNORECASE,
)
IDENTIFIER_RE = re.compile(r"legacy|compat|shim", re.IGNORECASE)
CLASS_NAME_RE = re.compile(r"Legacy|Compat|Shim|Deprecated")
CAMEL_RE = re.compile(r"^[A-Z][A-Za-z0-9]*$")


def _phrase_hits(relpath: str, lines: list[str]) -> list[tuple[str, int, str]]:
    return [
        (relpath, lineno, RULE)
        for lineno, line in enumerate(lines, start=1)
        if PHRASE_RE.search(line)
    ]


def _name_hits(relpath: str, tree: ast.Module) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []

    def flag(line: int, rule: str) -> None:
        hits.append((relpath, line, rule))

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if CLASS_NAME_RE.search(node.name) or IDENTIFIER_RE.search(node.name):
                flag(node.lineno, "legacy-shims/class-name")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if IDENTIFIER_RE.search(node.name):
                flag(node.lineno, "legacy-shims/identifier")
        elif isinstance(node, ast.arg):
            if IDENTIFIER_RE.search(node.arg):
                flag(node.lineno, "legacy-shims/identifier")
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            if IDENTIFIER_RE.search(node.id):
                flag(node.lineno, "legacy-shims/identifier")
        elif isinstance(node, ast.Assign):
            if (
                len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and CAMEL_RE.match(node.targets[0].id)
                and isinstance(node.value, ast.Name)
                and CAMEL_RE.match(node.value.id)
            ):
                flag(node.lineno, "legacy-shims/alias")
    return hits


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    if relpath.startswith(INFRA_PREFIXES) or relpath in EXEMPT_PATHS:
        return []
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    hits = _phrase_hits(relpath, source.splitlines())
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return hits
    hits.extend(_name_hits(relpath, tree))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        hits.extend(_scan_file(root, path))
    return hits
