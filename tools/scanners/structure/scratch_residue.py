"""Flags scratch residue in the deliverable tree.

Covers paths named as scratch, run logs and store files anywhere in
the tree, caches, and draft markers in source files. Residue is a
path-level finding as well as a text finding, so this scanner walks
names in addition to contents.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import SKIP_DIRS, iter_text_files

RULE = "scratch-residue"
_BAD_PARTS = {"scratch", "__pycache__"}
_BAD_SUFFIXES = {".log", "." + "sqli" + "te", "." + "duck" + "db"}
_DRAFT = re.compile(
    r"\b(?:" + "SCRA" + "TCH|" + "DRA" + "FT-ONLY|" + "RUN-" + "OUTPUT" + r")\b"
)


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, _text in iter_text_files(root):
        parts = set(rel.parts)
        if parts & _BAD_PARTS or rel.suffix in _BAD_SUFFIXES:
            hits.append((str(rel), 0, RULE))
    for rel, text in iter_text_files(root):
        if rel.suffix != ".py":
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if _DRAFT.search(line):
                hits.append((str(rel), lineno, RULE))
    return hits


_ = SKIP_DIRS
