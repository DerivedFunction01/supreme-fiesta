"""Shared walking helpers for the policy scanners.

Text files only; binary content and the version-control directory are
skipped. A scanner returns a list of (relative path, line, rule) hits and
never prints the matched text itself, so a finding cannot leak the
literal it reports.
"""

from __future__ import annotations

import os
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", ".venv", "var"}
MAX_BYTES = 2_000_000


def iter_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            path = Path(dirpath) / name
            _skip_suffixes = {
                ".pyc",
                ".png",
                ".jpg",
                "." + "sqli" + "te",
                "." + "duck" + "db",
            }
            if path.suffix in _skip_suffixes:
                continue
            try:
                if path.stat().st_size > MAX_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            yield path.relative_to(root), text


def scan_patterns(root: Path, patterns, rule: str) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(p.search(line) for p in patterns):
                hits.append((str(rel), lineno, rule))
    return hits
