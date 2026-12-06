"""The catalog: the single reader of a DAG store.

Resolution walks the lineage from the named snapshot (or the branch
tip), newest first, failing closed on a broken parent link. By-key
fetch prunes by part key bounds and row-group statistics, so it
touches only the part and row range that holds the key. Full reads
are chunked iterators with a named chunk bound; there is no
whole-store read API.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from derivative_user.infra.stores.build import file_sha256
from derivative_user.infra.stores.manifest import NodeManifest, PartDescriptor
from derivative_user.infra.stores.paths import StorePaths
from derivative_user.infra.stores.publish import read_tip
from derivative_user.infra.stores.relations import PROVENANCE_RELATION, RelationSpec


class BrokenLineageError(RuntimeError):
    """A parent link does not resolve to a verified node."""


class Catalog:
    def __init__(self, root: Path | str, *, specs: Mapping[str, RelationSpec]) -> None:
        self._paths = StorePaths(Path(root))
        self._specs = dict(specs)
        self._manifests: dict[str, NodeManifest] = {}
        self.last_fetch: dict[str, int] = {}

    # -- manifests and lineage -------------------------------------

    def tip(self, branch: str = "main") -> str | None:
        return read_tip(self._paths.root, branch)

    def manifest(self, snapshot_id: str) -> NodeManifest:
        if snapshot_id not in self._manifests:
            path = self._paths.manifest_path(snapshot_id)
            if not path.is_file():
                raise BrokenLineageError(f"node missing from store: {snapshot_id}")
            data = json.loads(path.read_text(encoding="utf-8"))
            manifest = NodeManifest.from_dict(data)
            if manifest.derive_snapshot_id() != snapshot_id:
                raise BrokenLineageError(
                    f"manifest content does not derive its id: {snapshot_id}"
                )
            self._manifests[snapshot_id] = manifest
        return self._manifests[snapshot_id]

    def lineage(self, snapshot_id: str) -> list[NodeManifest]:
        """Manifests from the named node to the root, newest first."""
        ordered: list[NodeManifest] = []
        seen: set[str] = set()
        queue = [snapshot_id]
        while queue:
            current = queue.pop(0)
            if current in seen:
                continue
            seen.add(current)
            manifest = self.manifest(current)
            ordered.append(manifest)
            for parent in manifest.parents:
                parent_manifest = self.manifest(parent.snapshot_id)
                if parent_manifest.snapshot_id != parent.manifest_sha256:
                    raise BrokenLineageError(
                        f"parent digest mismatch at {parent.snapshot_id}"
                    )
                queue.append(parent.snapshot_id)
        return ordered

    def verify_node(self, snapshot_id: str) -> bool:
        """Hash every part of a node against its descriptors."""
        manifest = self.manifest(snapshot_id)
        for parts in manifest.relations.values():
            for part in parts:
                target = self._paths.part_path(snapshot_id, part.path)
                if not target.is_file() or file_sha256(target) != part.sha256:
                    return False
        return True

    def _resolve(self, snapshot_id: str | None, branch: str) -> str:
        resolved = snapshot_id or self.tip(branch)
        if resolved is None:
            raise BrokenLineageError("store has no published tip")
        return resolved

    # -- reads -------------------------------------------------------

    def fetch(
        self,
        relation: str,
        key: str,
        *,
        snapshot_id: str | None = None,
        branch: str = "main",
    ) -> dict[str, object] | None:
        """One row by key, newest node first, bounds-pruned."""
        spec = self._specs[relation]
        stats = {"parts_considered": 0, "parts_read": 0, "row_groups_read": 0}
        self.last_fetch = stats
        for manifest in self.lineage(self._resolve(snapshot_id, branch)):
            for part in manifest.relations.get(relation, ()):
                stats["parts_considered"] += 1
                if part.key_min is not None and key < part.key_min:
                    continue
                if part.key_max is not None and key > part.key_max:
                    continue
                row = self._fetch_from_part(
                    manifest.snapshot_id, part, spec, key, stats
                )
                if row is not None:
                    return row
        return None

    def _fetch_from_part(
        self,
        snapshot_id: str,
        part: PartDescriptor,
        spec: RelationSpec,
        key: str,
        stats: dict[str, int],
    ) -> dict[str, object] | None:
        path = self._paths.part_path(snapshot_id, part.path)
        parquet = pq.ParquetFile(path)
        key_index = parquet.schema_arrow.names.index(spec.key_column)
        stats["parts_read"] += 1
        for group_index in range(parquet.metadata.num_row_groups):
            group = parquet.metadata.row_group(group_index)
            column = group.column(key_index)
            bounds = column.statistics
            if bounds is not None and bounds.has_min_max:
                if key < str(bounds.min) or key > str(bounds.max):
                    continue
            stats["row_groups_read"] += 1
            table = parquet.read_row_group(group_index)
            keys = table.column(spec.key_column).to_pylist()
            if key in keys:
                row = table.to_pylist()[keys.index(key)]
                return dict(row)
        return None

    def iter_chunks(
        self,
        relation: str,
        *,
        chunk_rows: int = 1024,
        snapshot_id: str | None = None,
        branch: str = "main",
    ) -> Iterator[pa.Table]:
        """Yield the relation in bounded chunks, newest first.

        Upsert relations shadow by key: a key already yielded from a
        newer node is not yielded again from an ancestor. The
        shadowing set holds keys only, never rows.
        """
        if chunk_rows <= 0:
            raise ValueError("chunk_rows must be positive")
        spec = self._specs[relation]
        seen: set[str] = set()
        for manifest in self.lineage(self._resolve(snapshot_id, branch)):
            for part in manifest.relations.get(relation, ()):
                path = self._paths.part_path(manifest.snapshot_id, part.path)
                parquet = pq.ParquetFile(path)
                for batch in parquet.iter_batches(batch_size=chunk_rows):
                    table = pa.Table.from_batches([batch])
                    if spec.merge_strategy == "upsert":
                        keys = table.column(spec.key_column).to_pylist()
                        keep = [k not in seen for k in keys]
                        seen.update(keys)
                        if not all(keep):
                            table = table.filter(pa.array(keep))
                    if table.num_rows:
                        yield table

    def provenance(
        self, *, snapshot_id: str | None = None, branch: str = "main"
    ) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        for manifest in self.lineage(self._resolve(snapshot_id, branch)):
            for part in manifest.relations.get(PROVENANCE_RELATION, ()):
                path = self._paths.part_path(manifest.snapshot_id, part.path)
                rows.extend(pq.read_table(path).to_pylist())
        return rows
