"""Flags uncompiled module-level regex calls.

Calling re.search and friends with a pattern recompiles it on
every invocation; compile once into a module-level constant and
call its method instead. Scanner infrastructure is exempt: its
patterns are enforcement data assembled at import.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "uncompiled-regex"
_UNCOMPILED_CALL = re.compile(
    r"\bre\.(?:search|match|findall|finditer|split|sub|subn|fullmatch)\s*\("
)
_EXCLUDED_PREFIX = "tools/scanners/"


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        if relpath.startswith(_EXCLUDED_PREFIX):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(lines, start=1):
            if _UNCOMPILED_CALL.search(line):
                hits.append((relpath, lineno, RULE))
    return hits
