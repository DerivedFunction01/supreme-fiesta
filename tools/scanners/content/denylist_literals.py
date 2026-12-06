"""Flags every literal named in the repo denylist.
The untracked list comes from DERIVATIVE_DENYLIST_FILE or a root
.denylist.local file and is never committed. Findings report file,
line, and rule only; unprovisioned, scan() returns no hits.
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
