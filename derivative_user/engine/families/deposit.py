"""The deposit family, on the store seam.

One intent: write a result set into its store. A deposit builds one
DAG node on top of the store's current tip and publishes it under
the CAS guard — the per-specimen deposit scripts were this act
re-written per run.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pyarrow as pa

from derivative_user.infra.stores.build import build_node
from derivative_user.infra.stores.manifest import ParentRef
from derivative_user.infra.stores.publish import publish_node, read_tip
from derivative_user.infra.stores.relations import RelationSpec


def deposit_results(
    root: Path | str,
    *,
    relations: Mapping[str, pa.Table],
    specs: Mapping[str, RelationSpec],
    provenance: list[Mapping[str, str]] | None = None,
    branch: str = "main",
) -> str:
    """Deposit one result set; returns the new tip snapshot id."""
    tip = read_tip(root, branch)
    parents: list[ParentRef] = []
    if tip is not None:
        from derivative_user.infra.stores.catalog import Catalog

        parent_manifest = Catalog(root, specs=specs).manifest(tip)
        parents = [ParentRef(tip, parent_manifest.manifest_sha256)]
    manifest, staged = build_node(
        root,
        relations=relations,
        specs=specs,
        parents=parents,
        provenance=provenance or (),
    )
    publish_node(root, manifest, staged, branch=branch)
    return manifest.snapshot_id
