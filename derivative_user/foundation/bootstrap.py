"""The shared bootstrap: one home for the sys.path setup.

Dozens of scripts each carried a private copy of the same setup.
The copies come in three behaviours, and the home carries all
three, exactly:

- the root form: find the tree root, put it on sys.path;
- the sibling form: put the consumer's own directory on sys.path —
  the sibling-import guarantee most lane scripts actually rely on;
- the cwd form: put the literal "." entry on sys.path — resolved by
  Python against the invocation cwd at import time, which is what
  scripts fired from inside their own directory rely on. The entry
  is inserted literally, never resolved: resolving it would change
  which directory a later chdir leaves behind.

Every insert is idempotent; an unconditional insert that duplicates
an entry already present is the same behaviour with noise, and the
idempotent form is canonical. Root determination itself lives in
derivative_user.foundation.paths — the one place that determines
the root; this module's
package_root is the bootstrap spelling of that single home.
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
    """Put a consumer file's own directory on sys.path if absent;
    return that directory. The behaviour-exact home of the private
    own-directory inserts: a script that passes its own __file__
    keeps importing its siblings exactly as before."""
    directory = sibling_dir(file)
    _insert(str(directory))
    return directory


def ensure_cwd_on_path() -> str:
    """Put the literal "." entry on sys.path if absent; return it.
    The entry stays literal — Python resolves it against the
    invocation cwd at import time, exactly as the private
    sys.path.insert(0, ".") copies behaved."""
    _insert(".")
    return "."
