"""CAS-guarded publication on a text tip pointer.

A publish lands only on the tip it read: under one exclusive lock,
the branch pointer is compared with the expected parent; a stale
tip leaves the pointer unchanged and raises StaleTipError. The
pointer is a small text file holding the tip snapshot id, advanced
by an atomic rename. Nodes are never rewritten in place.
"""

from __future__ import annotations

import fcntl
import os
import shutil
from pathlib import Path
from types import TracebackType
from typing import Self

from derivative_user.infra.stores.manifest import NodeManifest
from derivative_user.infra.stores.paths import StorePaths


class StaleTipError(RuntimeError):
    """The expected parent differs from the current branch tip."""


class PublicationLock:
    """Exclusive filesystem lock serializing publications."""

    def __init__(self, lock_path: Path) -> None:
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        fcntl.flock(self._descriptor, fcntl.LOCK_EX)

    def close(self) -> None:
        if self._descriptor >= 0:
            fcntl.flock(self._descriptor, fcntl.LOCK_UN)
            os.close(self._descriptor)
            self._descriptor = -1

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()


def read_tip(root: Path | str, branch: str = "main") -> str | None:
    pointer = StorePaths(Path(root)).branch_pointer(branch)
    if not pointer.is_file():
        return None
    text = pointer.read_text(encoding="utf-8").strip()
    return text or None


def _advance_pointer(paths: StorePaths, branch: str, snapshot_id: str) -> None:
    pointer = paths.branch_pointer(branch)
    pointer.parent.mkdir(parents=True, exist_ok=True)
    tmp = pointer.with_suffix(".tmp")
    tmp.write_text(snapshot_id + "\n", encoding="utf-8")
    os.replace(tmp, pointer)


_UNSET: object = object()


def publish_node(
    root: Path | str,
    manifest: NodeManifest,
    staged_dir: Path | str,
    *,
    expected_parent_id: str | None | object = _UNSET,
    branch: str = "main",
) -> Path:
    """Move a staged node into the store and advance the branch tip.

    expected_parent_id guards the tip; when omitted it defaults to
    the manifest's first parent (or None for a root node). Pass it
    explicitly — including None — to guard on a tip the manifest's
    lineage does not name. Lineage (the manifest's parents) and the
    CAS guard are distinct: parents say what the node derives from,
    the guard says which tip it may land on.
    """
    paths = StorePaths(Path(root))
    expected = (
        (manifest.parent_snapshot_id or None)
        if expected_parent_id is _UNSET
        else expected_parent_id
    )
    with PublicationLock(paths.lock_path):
        current = read_tip(root, branch)
        if current != expected:
            raise StaleTipError(
                f"expected tip {expected!r}, current tip is {current!r}"
            )
        target = paths.node_dir(manifest.snapshot_id)
        staged = Path(staged_dir)
        if target.exists():
            shutil.rmtree(staged)
        else:
            paths.nodes_root.mkdir(parents=True, exist_ok=True)
            shutil.move(str(staged), str(target))
        _advance_pointer(paths, branch, manifest.snapshot_id)
    return target
