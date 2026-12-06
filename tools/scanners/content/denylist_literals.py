"""Flags every literal in the repo denylist.

The list is provisioned untracked per repo: the path comes from the
DERIVATIVE_DENYLIST_FILE environment variable, or an untracked
.denylist.local file at the repo root. The list is never committed.
Findings report file, line and rule only — never the literal. A split
or encoded reconstruction of a listed literal is itself a finding
under the promotion review, not a bypass this scanner blesses.

With no list provisioned, scan() returns no hits and unprovisioned()
reports True; the gate prints that state rather than passing silently.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from tools.scanners._common import iter_text_files

RULE = "denylist-literals"


def denylist_path(root: Path) -> Path | None:
    env = os.environ.get("DERIVATIVE_DENYLIST_FILE")
    if env and Path(env).is_file():
        return Path(env)
    local = root / ".denylist.local"
    if local.is_file():
        return local
    return None


def unprovisioned(root: Path) -> bool:
    return denylist_path(root) is None


def _literals(root: Path) -> list[str]:
    path = denylist_path(root)
    if path is None:
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def scan(root: Path) -> list[tuple[str, int, str]]:
    literals = _literals(root)
    if not literals:
        return []
    patterns = [re.compile(re.escape(lit), re.IGNORECASE) for lit in literals]
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        if str(rel) == ".denylist.local":
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(p.search(line) for p in patterns):
                hits.append((str(rel), lineno, RULE))
    return hits
