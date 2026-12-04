"""The shared bootstrap: one home for the sys.path setup.

Dozens of scripts each carried a private copy of the same setup —
find the tree root, put it on sys.path. This is that setup, once:
idempotent, and the only place the shape lives.
"""

from __future__ import annotations

import sys
from pathlib import Path

_MARKERS = ("pyproject.toml", "check.py")


def package_root(start: Path | None = None) -> Path:
    """The tree root above start (default: this file), by marker."""
    current = (start or Path(__file__).resolve()).resolve()
    for candidate in (current, *current.parents):
        if all((candidate / marker).is_file() for marker in _MARKERS):
            return candidate
    raise RuntimeError(f"no tree root with markers {_MARKERS} above {current}")


def ensure_on_path(start: Path | None = None) -> Path:
    """Put the tree root on sys.path if absent; return the root."""
    root = package_root(start)
    entry = str(root)
    if entry not in sys.path:
        sys.path.insert(0, entry)
    return root
