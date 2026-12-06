"""The one stage-and-rename text writer.

A write lands whole or not at all: the text is staged to a
sibling temp file and renamed over the target, so a reader
never sees a truncated file and a crash mid-write leaves the
previous content standing.
"""

from __future__ import annotations

import os
from pathlib import Path


def write_text_atomic(path: Path, text: str, encoding: str = "utf-8") -> Path:
    staged = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    staged.write_text(text, encoding=encoding)
    os.replace(staged, path)
    return path
