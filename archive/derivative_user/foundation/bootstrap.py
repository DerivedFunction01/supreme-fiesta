"""The shared bootstrap: one home for the sys.path setup.
Forms: root, sibling, cwd (a literal "." entry, resolved at import
time), and the vendored extraction. Inserts are idempotent;
root determination lives in derivative_user.foundation.paths.
"""

from __future__ import annotations

import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

from derivative_user.foundation.hashing import file_sha256
from derivative_user.foundation.paths import RootPaths, find_root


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


def ensure_vendored_pkg_on_path(paths: RootPaths | None = None) -> Path:
    """Extract the vendored package; put it on sys.path.
    Keyed by the archive's digest: a re-vendored archive extracts
    beside the old one, never over it. Returns the directory.
    """
    paths = paths or RootPaths.discover()
    key = file_sha256(paths.vendored_pkg_archive)[:16]
    target = paths.vendored_pkg_dir / key
    marker = target / "edgar_sec" / "infra" / "storage" / "duckdb.py"
    if not marker.is_file():
        paths.vendored_pkg_dir.mkdir(parents=True, exist_ok=True)
        staging = Path(
            tempfile.mkdtemp(prefix=target.name + ".", dir=paths.vendored_pkg_dir)
        )
        try:
            with tarfile.open(paths.vendored_pkg_archive) as archive:
                archive.extractall(staging, filter="data")
            for _attempt in range(2):
                try:
                    staging.rename(target)
                    break
                except OSError:
                    if marker.is_file():
                        break
                    shutil.rmtree(target, ignore_errors=True)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        if not marker.is_file():
            raise RuntimeError(f"vendored package extraction incomplete: {target}")
    _insert(str(target))
    return target
