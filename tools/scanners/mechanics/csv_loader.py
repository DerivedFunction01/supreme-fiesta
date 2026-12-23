"""Flags production code that loads CSV.
Tables of record are Parquet; a loader that still opens CSV is a defect.
Sanctioned CSV surfaces are named in _SANCTIONED, each with its scope.
Patterns match call shapes, not bare filename strings.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import iter_text_files

RULE = "csv-loader"
# Sanctioned CSV surfaces, with scope: the conversion tool reads the CSVs
# it retires; the classifier CLI and irscore touch CSV as interchange and
# input; the production layer's CSV face is its input (register knowns).
_SANCTIONED = {
    "tools/convert_oracle.py",
    "derivative_user/engine/families/classifier.py",
    "derivative_user/engine/irscore.py",
    "production/efts_pure_scorer.py",
    "production/chainspec_ir.py",
    "production/chainspec_fx_cp_cr.py",
    "production/chainspec_eq.py",
}
_PATTERNS = [
    re.compile(r"\bread_csv\s*\("),
    re.compile(r"\bcsv\.(reader|DictReader|writer|DictWriter)\b"),
    re.compile(r"\bopen\([^)]*\.csv"),
]


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        if rel.suffix != ".py" or str(rel) in _SANCTIONED:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(p.search(line) for p in _PATTERNS):
                hits.append((str(rel), lineno, RULE))
    return hits
