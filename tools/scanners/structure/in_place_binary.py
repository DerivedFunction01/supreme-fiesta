"""Flags binary files changed in place across commits.

A rewritten binary costs the repository its full size on every
commit, forever. On this branch a binary that appears in two or
more commits is a finding: mutable binaries live untracked or on
another branch (fixtures for data of record, scratch for working
stores), never committed in place here.

Needs git history: a tree without a .git directory (an extracted
archive) yields no findings, because the in-place fact is a history
fact. Suffix fragments are assembled so this module does not carry
every literal it hunts.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

RULE = "in-place-binary"
_SUFFIXES = {
    ".parquet",
    ".db",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".zip",
    ".gz",
    ".bin",
    "." + "sqli" + "te",
    "." + "duck" + "db",
}


def _commit_count(root: Path, rel: str) -> int:
    out = subprocess.run(
        ["git", "-C", str(root), "log", "--oneline", "--", rel],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        return 0
    return len([line for line in out.stdout.splitlines() if line.strip()])


def scan(root: Path) -> list[tuple[str, int, str]]:
    if not (root / ".git").exists():
        return []
    hits: list[tuple[str, int, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in _SUFFIXES:
            continue
        rel = str(path.relative_to(root))
        if rel.startswith(".git"):
            continue
        if _commit_count(root, rel) >= 2:
            hits.append((rel, 0, RULE))
    return hits
