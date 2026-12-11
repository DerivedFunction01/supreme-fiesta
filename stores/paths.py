"""Single owner for the store filesystem layout."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PART_SUFFIX = ".parquet"
STAGING_PREFIX = ".stage-"


@dataclass(frozen=True, slots=True)
class StorePaths:
    root: Path

    @property
    def nodes_root(self) -> Path:
        return self.root / "nodes"

    def node_dir(self, snapshot_id: str) -> Path:
        return self.nodes_root / snapshot_id

    def manifest_path(self, snapshot_id: str) -> Path:
        return self.node_dir(snapshot_id) / "manifest.json"

    def part_path(self, snapshot_id: str, part_rel_path: str) -> Path:
        return self.node_dir(snapshot_id) / part_rel_path

    def branch_pointer(self, branch: str = "main") -> Path:
        return self.root / "branches" / f"{branch}.txt"

    @property
    def lock_path(self) -> Path:
        return self.root / ".publish.lock"

    def staging_dir(self, name: str) -> Path:
        return self.root / f"{STAGING_PREFIX}{name}"
