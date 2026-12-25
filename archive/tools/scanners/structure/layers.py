"""Flags upward imports across the derivative_user layers.

A module may import its own layer or any layer below it; imports
point downward only. Tools and tests are out of scope.
"""

from __future__ import annotations

import ast
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "layers"
RANKS = {
    "foundation": 0,
    "domain": 1,
    "infra": 2,
    "engine": 3,
    "apps": 4,
}


def _imported_modules(
    tree: ast.Module, path_parts: tuple[str, ...]
) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    package_parts = list(path_parts[:-1])
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                out.append((alias.name, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                climb = node.level - 1
                if climb > len(package_parts):
                    continue
                base = (
                    package_parts[: len(package_parts) - climb]
                    if climb
                    else package_parts
                )
                module = ".".join(
                    [*base, *(node.module.split(".") if node.module else [])]
                )
            else:
                module = node.module or ""
            if module:
                out.append((module, node.lineno))
    return out


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    parts = path.relative_to(root).parts
    if len(parts) < 3 or parts[0] != "derivative_user" or parts[1] not in RANKS:
        return []
    source_rank = RANKS[parts[1]]
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    hits: list[tuple[str, int, str]] = []
    for module, lineno in _imported_modules(tree, parts):
        mod_parts = module.split(".")
        if len(mod_parts) < 2 or mod_parts[0] != "derivative_user":
            continue
        target = mod_parts[1]
        if target in RANKS and RANKS[target] > source_rank:
            hits.append((rel_posix(root, path), lineno, RULE))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root, "derivative_user"):
        hits.extend(_scan_file(root, path))
    return hits
