"""The common publication discipline for every DAG root this package
publishes: compare-and-swap of the branch tip under the one exclusive
publication lock, with the expected-parent guard. Uploads order parts
first and catalog last, so a torn upload leaves the previous tip."""

from __future__ import annotations

import hashlib
import json

HIT_SCHEMA_VERSION = "1.0.0"
COVERAGE_SCHEMA_VERSION = "1.0.0"


def _sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def pair_identity(corpus_identity, list_set_identity):
    """The hit store's pair identity, as recorded in a node's
    manifest metadata."""
    return {
        "corpus_identity": corpus_identity,
        "list_set_identity": list_set_identity,
    }


def pair_digest(corpus_identity, list_set_identity):
    """A short content name for one pair identity."""
    return _sha256_text(corpus_identity + ":" + list_set_identity)[:20]


def hit_snapshot_id(corpus_identity, list_set_identity, kind="checkpoint",
                    parent_snapshot_id=None):
    """The publishing code's snapshot id for a hit node: a checkpoint
    id names its pair; a delta id names its pair and its parent."""
    digest = pair_digest(corpus_identity, list_set_identity)
    if kind == "checkpoint":
        return "hits-" + digest
    if parent_snapshot_id is None:
        raise ValueError("a hit delta id names its parent snapshot")
    return "hits-" + digest + "-delta-" + parent_snapshot_id[-12:]


def register_snapshot_id(tranche, source_manifest):
    """The publishing code's snapshot id for a register root: it
    names the tranche and the source manifest it migrated from."""
    safe = "".join(
        ch if ch.isalnum() or ch in "-_" else "-" for ch in source_manifest
    )
    return "register-" + tranche + "-" + safe[:32]


def _dag_modules():
    try:
        from edgar_sec.infra.storage.dag import catalog as catalog_mod
        from edgar_sec.infra.storage.dag import manifest as manifest_mod
        from edgar_sec.infra.storage.dag.working import (
            publication as publication_mod,
        )
    except ImportError as exc:
        raise RuntimeError(
            "DAG publication requires the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return catalog_mod, manifest_mod, publication_mod


def build_manifest(snapshot_id, kind, relations, schema_versions=None,
                   metadata=None, parent=None, created_at=""):
    """One DAG node manifest over staged parts: relations maps a relation name
    to its part descriptors; parent is the parent node's manifest, where the
    node is a delta. The fingerprint is over every part's sha256, in order."""
    _, manifest_mod, _ = _dag_modules()
    parents = ()
    checkpoint_anchor_id = snapshot_id
    lineage_depth = 0
    if parent is not None:
        parents = (
            manifest_mod.ParentRef(
                snapshot_id=parent["snapshot_id"],
                manifest_sha256=parent["manifest_sha256"],
            ),
        )
        checkpoint_anchor_id = parent["checkpoint_anchor_id"]
        lineage_depth = int(parent["lineage_depth"]) + 1
    rels = {}
    part_hashes = []
    for name in sorted(relations):
        descriptors = []
        for part in relations[name]:
            if isinstance(part, manifest_mod.PartDescriptor):
                descriptors.append(part)
                part_hashes.append(part.sha256)
                continue
            descriptors.append(
                manifest_mod.PartDescriptor(
                    path=part["path"],
                    sha256=part["sha256"],
                    row_count=int(part["row_count"]),
                    byte_size=int(part["byte_size"]),
                    key_min=part.get("key_min"),
                    key_max=part.get("key_max"),
                )
            )
            part_hashes.append(part["sha256"])
        rels[name] = tuple(descriptors)
    return manifest_mod.DAGNodeManifest(
        snapshot_id=snapshot_id,
        kind=kind,
        parents=parents,
        checkpoint_anchor_id=checkpoint_anchor_id,
        lineage_depth=lineage_depth,
        created_at=created_at,
        relations=rels,
        logical_fingerprint=manifest_mod.ordered_parts_fingerprint(
            part_hashes
        ),
        schema_versions=dict(schema_versions or {}),
        metadata=dict(metadata or {}),
    )


def publish_snapshot(root, manifest, expected_parent_id, branch="main",
                     staged_dir=None):
    """Publish one node by compare-and-swap under the exclusive
    publication lock, guarded by the expected parent: a stale tip
    raises StaleParentError and leaves the pointer unchanged."""
    catalog_mod, _, publication_mod = _dag_modules()
    publication_mod.publish_node(
        root, manifest, staged_dir,
        expected_parent_id=expected_parent_id, branch_name=branch,
    )
    catalog = catalog_mod.DAGCatalog(root, read_only=True)
    return {
        "snapshot_id": manifest.snapshot_id,
        "manifest_sha256": catalog.get_manifest_sha256(manifest.snapshot_id),
        "kind": manifest.kind,
        "branch": branch,
    }


def publish_hit_node(root, relations, corpus_identity, list_set_identity,
                     expected_parent_id, parent=None, branch="main",
                     created_at=""):
    """Publish one hit node under its pair identity: a checkpoint where
    no parent stands, a delta on the parent where one does. The pair
    identity is recorded in the node's manifest metadata."""
    kind = "delta" if parent is not None else "checkpoint"
    snapshot_id = hit_snapshot_id(
        corpus_identity, list_set_identity, kind,
        parent["snapshot_id"] if parent else None,
    )
    schema_versions = {"hits": HIT_SCHEMA_VERSION}
    if "coverage" in relations:
        schema_versions["coverage"] = COVERAGE_SCHEMA_VERSION
    manifest = build_manifest(
        snapshot_id, kind, relations,
        schema_versions=schema_versions,
        metadata=pair_identity(corpus_identity, list_set_identity),
        parent=parent, created_at=created_at,
    )
    record = publish_snapshot(root, manifest, expected_parent_id, branch)
    record.update(pair_identity(corpus_identity, list_set_identity))
    return record


def find_hit_snapshot(root, corpus_identity, list_set_identity):
    """The snapshot id whose manifest records the pair, or None: the
    mining read's pin lookup. A store under a mismatched pair is a
    miss by construction, because no node's manifest records it."""
    catalog_mod, _, _ = _dag_modules()
    candidates = catalog_mod.DAGCatalog.find_snapshot_ids_by_metadata(
        root, "corpus_identity", corpus_identity
    )
    catalog = catalog_mod.DAGCatalog(root, read_only=True)
    for snapshot_id in candidates:
        manifest = catalog.get_manifest(snapshot_id)
        if manifest is None:
            continue
        metadata = dict(manifest.metadata)
        if metadata.get("list_set_identity") == list_set_identity:
            return snapshot_id
    return None


def manifest_record(root, snapshot_id):
    """One node's manifest as a plain record, for a publisher
    building a delta on it."""
    catalog_mod, _, _ = _dag_modules()
    catalog = catalog_mod.DAGCatalog(root, read_only=True)
    manifest = catalog.get_manifest(snapshot_id)
    if manifest is None:
        raise ValueError("no snapshot in the catalog: " + snapshot_id)
    return {
        "snapshot_id": manifest.snapshot_id,
        "manifest_sha256": catalog.get_manifest_sha256(snapshot_id),
        "checkpoint_anchor_id": manifest.checkpoint_anchor_id,
        "lineage_depth": manifest.lineage_depth,
        "metadata": dict(manifest.metadata),
    }


def canonical_pair(corpus_identity, list_set_identity):
    """The pair as one canonical string, for run records."""
    return json.dumps(
        pair_identity(corpus_identity, list_set_identity),
        sort_keys=True, separators=(",", ":"),
    )
