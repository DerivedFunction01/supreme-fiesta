"""Flags dynamic execution and unsafe deserialization.

The checkable code legs of the security baseline: no eval,
exec, dynamic import, or OS command calls, and no unguarded
pickle, marshal, or unsafe yaml loads in production code. The
baseline's header leg serves a web surface this tree does not
carry. Sanctioned loads are named in _SANCTIONED with their
guarding fact.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "security-baseline"
_DYNAMIC = re.compile(r"\b(?:eval|exec)\s*\(|\b__import__\s*\(|\bos\.system\s*\(")
_SHELL_TRUE = re.compile(r"\bshell\s*=\s*True\b")
_UNSAFE_LOAD = re.compile(r"\b(?:pickle|marshal|dill)\.(?:load|loads)\s*\(")
_YAML_LOAD = re.compile(r"\byaml\.load\s*\(")
_EXCLUDED_PREFIXES = ("tools/scanners/",)

# path -> the guarding fact for its sanctioned unsafe load.
_SANCTIONED = {
    "derivative_user/engine/families/classifier.py": (
        "load_bundle verifies the artifact's sha256 against the "
        "bundle manifest before the pickle load"
    ),
}


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        parts = relpath.split("/")
        if relpath.startswith(_EXCLUDED_PREFIXES) or "tests" in parts:
            continue
        if parts[0] not in ("derivative_user", "tools"):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(lines, start=1):
            if _DYNAMIC.search(line) or _SHELL_TRUE.search(line):
                hits.append((relpath, lineno, "security-baseline/dynamic-exec"))
            elif _UNSAFE_LOAD.search(line) and relpath not in _SANCTIONED:
                hits.append((relpath, lineno, "security-baseline/unsafe-load"))
            elif _YAML_LOAD.search(line) and "SafeLoader" not in line:
                hits.append((relpath, lineno, "security-baseline/unsafe-load"))
    return hits
