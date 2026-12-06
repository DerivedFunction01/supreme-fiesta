"""Flags whole-store reads in consumer code.

A store is read through its catalog: by-key fetches prune by key
bounds, full reads are chunked iterators. A whole-store read call
shape (a full table read of a Parquet dataset) outside the store
seam is a finding. The seam itself (the stores package, derivative_user.infra.stores)
and the
conversion tool's Parquet loader are the sanctioned homes, named in
_SANCTIONED_PREFIXES / _SANCTIONED.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import iter_text_files

RULE = "whole-store-read"
_SANCTIONED = {"tools/convert_oracle.py"}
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
