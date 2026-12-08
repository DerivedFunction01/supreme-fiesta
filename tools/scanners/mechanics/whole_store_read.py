"""Flags whole-store reads in consumer code.
Stores are read through the catalog: by-key fetches prune on key
bounds and full reads are chunked iterators. A full Parquet table
read outside the store seam is a finding; the seam is sanctioned.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import iter_text_files

RULE = "whole-store-read"
_SANCTIONED = {
    "tools/convert_oracle.py",
    # Dataset documents, read whole by definition: the app stock
    # loader and the classifier bundle's leaf list.
    "derivative_user/apps/generator2/records.py",
    "derivative_user/engine/families/classifier.py",
}
_SANCTIONED_PREFIXES = {"derivative_user/infra/stores"}
_PATTERNS = [
    re.compile(r"\bread_table\s*\("),
    re.compile(r"\bread_parquet\s*\("),
    re.compile(r"\bread_dataset\s*\("),
]


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        if rel.suffix != ".py" or str(rel) in _SANCTIONED:
            continue
        if "/".join(rel.parts[:3]) in _SANCTIONED_PREFIXES:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(p.search(line) for p in _PATTERNS):
                hits.append((str(rel), lineno, RULE))
    return hits
