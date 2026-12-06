"""Node building: stage a node's parts and manifest under a store.

Parts are written sorted by key and split at the relation's
max_rows_per_part; each part descriptor carries its sha256, row
count, byte size, and key bounds. The provenance rows land as the
reserved provenance relation. The snapshot id is derived from the
finished descriptors — a node's identity is its verified content.
"""

from __future__ import annotations

import hashlib
import shutil
import uuid
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from derivative_user.infra.stores.manifest import (
    NodeManifest,
    ParentRef,
    PartDescriptor,
    canonical_json,
    sha256_text,
)
from derivative_user.infra.stores.paths import StorePaths
from derivative_user.infra.stores.relations import (
    PROVENANCE_RELATION,
    PROVENANCE_SCHEMA,
    RelationSpec,
)

IO_CHUNK = 1 << 20


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(IO_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def _write_parts(
    staged: Path,
    spec: RelationSpec,
    table: pa.Table,
) -> tuple[PartDescriptor, ...]:
    ordered = table.sort_by(spec.key_column)
    relation_dir = staged / "parts" / spec.name
    relation_dir.mkdir(parents=True, exist_ok=True)
    descriptors: list[PartDescriptor] = []
    keys = ordered.column(spec.key_column).to_pylist()
    for start in range(0, ordered.num_rows, spec.max_rows_per_part):
        part_table = ordered.slice(start, spec.max_rows_per_part)
        index = start // spec.max_rows_per_part
        rel_path = f"parts/{spec.name}/part-{index:05d}.parquet"
        target = staged / rel_path
        pq.write_table(
            part_table,
            target,
            compression="zstd",
            write_statistics=True,
            row_group_size=spec.max_rows_per_part,
        )
        part_keys = keys[start : start + spec.max_rows_per_part]
        descriptors.append(
            PartDescriptor(
                path=rel_path,
                sha256=file_sha256(target),
                row_count=part_table.num_rows,
                byte_size=target.stat().st_size,
                key_min=str(part_keys[0]) if part_keys else None,
                key_max=str(part_keys[-1]) if part_keys else None,
            )
        )
    return tuple(descriptors)


def build_node(
    root: Path | str,
    *,
    relations: Mapping[str, pa.Table],
    specs: Mapping[str, RelationSpec],
    parents: Iterable[ParentRef] = (),
    provenance: Iterable[Mapping[str, str]] = (),
    schema_versions: Mapping[str, str] | None = None,
    kind: str = "delta",
) -> tuple[NodeManifest, Path]:
    """Stage one node; returns (manifest, staged_dir).

    The staged directory is moved into place by publish_node.
    """
    paths = StorePaths(Path(root))
    paths.root.mkdir(parents=True, exist_ok=True)
    staged = paths.staging_dir(uuid.uuid4().hex[:16])
    if staged.exists():
        shutil.rmtree(staged)
    staged.mkdir(parents=True)
    descriptors: dict[str, tuple[PartDescriptor, ...]] = {}
    for name, table in relations.items():
        descriptors[name] = _write_parts(staged, specs[name], table)
    prov_rows = [dict(row) for row in provenance]
    prov_table = pa.Table.from_pylist(prov_rows, schema=PROVENANCE_SCHEMA)
    prov_spec = RelationSpec(
        name=PROVENANCE_RELATION,
        key_column="record_key",
        schema=PROVENANCE_SCHEMA,
        merge_strategy="append",
    )
    descriptors[PROVENANCE_RELATION] = _write_parts(staged, prov_spec, prov_table)
    prov_fingerprint = sha256_text(canonical_json(prov_rows))
    manifest = NodeManifest(
        snapshot_id="",
        kind=kind,
        parents=tuple(parents),
        created_at=datetime.now(UTC).isoformat(),
        relations=descriptors,
        schema_versions=dict(schema_versions or {}),
        provenance_sha256=prov_fingerprint,
    )
    manifest = NodeManifest(
        snapshot_id=manifest.derive_snapshot_id(),
        kind=manifest.kind,
        parents=manifest.parents,
        created_at=manifest.created_at,
        relations=manifest.relations,
        schema_versions=manifest.schema_versions,
        provenance_sha256=manifest.provenance_sha256,
    )
    (staged / "manifest.json").write_text(json_text(manifest), encoding="utf-8")
    return manifest, staged


def json_text(manifest: NodeManifest) -> str:
    import json

    return json.dumps(manifest.to_dict(), indent=2, sort_keys=True) + "\n"
