"""Flags live programme specifics in generic tracked files.

Covers real accession numbers, specimen keys of the form
<cik>_<year>, and stored hit and body artefacts. Such material
enters the programme only as fixtures on the fixtures branch, or via
untracked config — never in this tree's generic files. Store tokens
are assembled from fragments so this module does not carry them.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import scan_patterns

PATTERNS = [
    re.compile(r"\b\d{10}-\d{2}-\d{6}\b"),
    re.compile(r"\b\d{4,7}_\d{4}\b"),
    re.compile(
        r"\b(?:"
        + "efts"
        + "-hits|"
        + "hit"
        + "-store|"
        + "body"
        + "-store|"
        + "reg"
        + "bodies"
        + r")\b"
    ),
    re.compile(r"\.(?:duckdb|sqlite)\b"),
]
RULE = "live-specifics"


def scan(root: Path) -> list[tuple[str, int, str]]:
    return scan_patterns(root, PATTERNS, RULE)
