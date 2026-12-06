"""Flags whole-file reads that feed a digest constructor.

Materializing an artifact to digest it exhausts memory on a
large one; the hashing home streams instead. Narrow on purpose:
only a read_bytes() a digest constructor consumes on the same
line. A read_bytes() feeding a small-payload parse is not read
by this scanner.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "whole-file-read"
_HASH_TOKENS = (
    r"(?:hashlib\.)?(?:sha256|sha1|md5|sha512|blake2[bs]|shake_128|shake_256)"
)
_HASHING_READ = re.compile(rf"{_HASH_TOKENS}\s*\([^\n]{{0,200}}?\.read_bytes\(\)")
_EXCLUDED_PREFIXES = ("tests/", "tools/scanners/")
_ALLOWED = {"derivative_user/foundation/hashing.py"}


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        if relpath.startswith(_EXCLUDED_PREFIXES) or "tests" in path.parts:
            continue
        if relpath in _ALLOWED:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(lines, start=1):
            if _HASHING_READ.search(line):
                hits.append((relpath, lineno, RULE))
    return hits
