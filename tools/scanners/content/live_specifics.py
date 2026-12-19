"""Flags live program specifics inside generic tracked files.
Coverage spans real accession numbers, specimen keys shaped as
<cik>_<year>, and stored hit and body artifacts; such material
enters only as fixtures-branch fixtures or untracked config.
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

# Sanctioned data carries, by exact path: the frozen IR frame's
# freeze record, the vendored manifest, the docs record. (The frame
# itself stands in the gold bucket, outside the scanned tree.)
_SANCTIONED_PATHS = {
    "derivative_user/engine/irscore-freeze.json",
    "pkg-manifest.json",
    "docs/CHECKLIST.md",
    "docs/INDEX.md",
    "docs/SPEC.md",
}


def scan(root: Path) -> list[tuple[str, int, str]]:
    return [
        hit
        for hit in scan_patterns(root, PATTERNS, RULE)
        if hit[0] not in _SANCTIONED_PATHS
    ]
