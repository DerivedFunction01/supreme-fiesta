"""Flags process exits in library code.

Process-exit calls are findings in the foundation, domain,
infra, and engine layers. The apps layer is out of scope, and
an exit below a __main__ guard is allowed: the entry point
decides. Tools and the gate itself are entry machinery, out of
this scanner's population.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "clean-exit"
LIBRARY_LAYERS = ("foundation", "domain", "infra", "engine")

SYS_EXIT_RE = re.compile(r"\bsys\.exit\s*\(")
BARE_EXIT_RE = re.compile(r"(?<![\w.])exit\s*\(")
MAIN_GUARD_RE = re.compile(r"^\s*if\s+__name__\s*==\s*['\"]__main__['\"]")


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    guard = None
    for lineno, line in enumerate(lines, start=1):
        if MAIN_GUARD_RE.match(line):
            guard = lineno
            break
    hits: list[tuple[str, int, str]] = []
    for lineno, line in enumerate(lines, start=1):
        if guard is not None and lineno > guard:
            continue
        if SYS_EXIT_RE.search(line) or BARE_EXIT_RE.search(line):
            hits.append((rel_posix(root, path), lineno, RULE))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for layer in LIBRARY_LAYERS:
        for path in python_files(root, f"derivative_user/{layer}"):
            hits.extend(_scan_file(root, path))
    return hits
