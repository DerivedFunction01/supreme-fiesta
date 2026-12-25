"""Flags documents restating a source constant's literal value.
Documents carry intent while sources carry values: restating the
file-length cap or a folder-density value in a document is a
finding. Values are imported from the scanners that own them.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked
from tools.scanners.structure.folder_density import CREEP_FILES, MAX_FILES
from tools.scanners.structure.length import MAX_LINES

RULE = "value-source"


def _folder_patterns() -> tuple[re.Pattern[str], ...]:
    values = rf"(?:{MAX_FILES}|{CREEP_FILES})"
    return (
        re.compile(rf"\b{values}\b\s+(?:code\s+)?files\b"),
        re.compile(
            rf"(?:folder|density)[^\n]{{0,48}}?(?:cap|band|limit)"
            rf"[^\n]{{0,24}}?\b{values}\b"
        ),
        re.compile(
            rf"\b{values}\b[^\n]{{0,24}}?(?:folder|density)"
            rf"[^\n]{{0,48}}?(?:cap|band|limit)"
        ),
    )


# Sanctioned data carries, by exact path: the consolidated docs
# record carries measured values as data (its precision figures
# collide with the cap literal by number, not by restatement).
_SANCTIONED_PATHS = {
    "docs/CHECKLIST.md",
    "docs/INDEX.md",
    "docs/SPEC.md",
}


def scan(root: Path) -> list[tuple[str, int, str]]:
    cap_re = re.compile(rf"\b{MAX_LINES}\b")
    folder_res = _folder_patterns()
    hits: list[tuple[str, int, str]] = []
    for path in tracked_or_walked(root, (".md",)):
        relpath = rel_posix(root, path)
        if relpath in _SANCTIONED_PATHS:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(lines, start=1):
            if cap_re.search(line):
                hits.append((relpath, lineno, "value-source/restated-cap"))
            if any(pattern.search(line) for pattern in folder_res):
                hits.append((relpath, lineno, "value-source/restated-folder-density"))
    return hits
