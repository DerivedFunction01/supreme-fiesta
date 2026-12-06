"""The shared bootstrap: one home for the sys.path setup.
Forms: root, sibling (own directory; sibling-import guarantee), cwd (literal
"." entry, resolved at import time, never resolved here). Inserts are
idempotent; root determination lives in derivative_user.foundation.paths.
"""

from __future__ import annotations

import sys
from pathlib import Path

from derivative_user.foundation.paths import find_root


def package_root(start: Path | None = None) -> Path:
    """The tree root above start (default: this file), by marker."""
    return find_root(start)


def _insert(entry: str) -> None:
    if entry not in sys.path:
        sys.path.insert(0, entry)


def ensure_on_path(start: Path | None = None) -> Path:
    """Put the tree root on sys.path if absent; return the root."""
    root = package_root(start)
    _insert(str(root))
    return root


def sibling_dir(file: Path | str) -> Path:
    """The directory holding a consumer file, resolved."""
    return Path(file).resolve().parent


def ensure_sibling_on_path(file: Path | str) -> Path:
    """Put a consumer file's own directory on sys.path if absent.
    Returns that directory; this is the single home for own-directory
    inserts, preserving the sibling-import guarantee for its callers.
    """
    directory = sibling_dir(file)
    _insert(str(directory))
    return directory


def ensure_cwd_on_path() -> str:
    """Put the literal "." entry on sys.path if absent; return it.
    The entry stays literal: Python resolves it against the invocation
    cwd at import time.
    """
    _insert(".")
    return "."
