"""Node manifests for the snapshot DAG.

Deterministic serialization and content addressing: a node's
snapshot id is the sha256 of the canonical form of its verified
inputs (parent references, part descriptors, schema versions, and
the provenance fingerprint), so the id is a content address — the
fixtures consumption pin names a snapshot id, and a test run names
the exact node it read.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any


def canonical_json(payload: object) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class ParentRef:
    """Cryptographic reference to one parent snapshot node."""

    snapshot_id: str
    manifest_sha256: str

    def to_dict(self) -> dict[str, str]:
        return {
            "snapshot_id": self.snapshot_id,
            "manifest_sha256": self.manifest_sha256,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ParentRef:
        return cls(
            snapshot_id=str(data["snapshot_id"]),
            manifest_sha256=str(data["manifest_sha256"]),
        )


@dataclass(frozen=True, slots=True)
class PartDescriptor:
    """One physical Parquet part of a relation in a node."""

    path: str
    sha256: str
    row_count: int
    byte_size: int
    key_min: str | None = None
    key_max: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "path": self.path,
            "sha256": self.sha256,
            "row_count": self.row_count,
            "byte_size": self.byte_size,
        }
        if self.key_min is not None:
            payload["key_min"] = self.key_min
        if self.key_max is not None:
            payload["key_max"] = self.key_max
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PartDescriptor:
        return cls(
            path=str(data["path"]),
            sha256=str(data["sha256"]),
            row_count=int(data["row_count"]),
            byte_size=int(data["byte_size"]),
            key_min=str(data["key_min"]) if data.get("key_min") is not None else None,
            key_max=str(data["key_max"]) if data.get("key_max") is not None else None,
        )


@dataclass(frozen=True, slots=True)
class NodeManifest:
    """Immutable manifest for one DAG node."""

    snapshot_id: str
    kind: str
    parents: tuple[ParentRef, ...]
    created_at: str
    relations: dict[str, tuple[PartDescriptor, ...]]
    schema_versions: dict[str, str] = field(default_factory=dict)
    provenance_sha256: str = ""

    @property
    def manifest_sha256(self) -> str:
        return self.snapshot_id

    @property
    def parent_snapshot_id(self) -> str:
        return self.parents[0].snapshot_id if self.parents else ""

    def fingerprint_payload(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "parents": [p.to_dict() for p in self.parents],
            "relations": {
                name: [part.to_dict() for part in parts]
                for name, parts in sorted(self.relations.items())
            },
            "schema_versions": dict(sorted(self.schema_versions.items())),
            "provenance_sha256": self.provenance_sha256,
        }

    def derive_snapshot_id(self) -> str:
        return sha256_text(canonical_json(self.fingerprint_payload()))

    def to_dict(self) -> dict[str, Any]:
        payload = self.fingerprint_payload()
        payload["snapshot_id"] = self.snapshot_id
        payload["created_at"] = self.created_at
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> NodeManifest:
        relations = {
            name: tuple(PartDescriptor.from_dict(p) for p in parts)
            for name, parts in (data.get("relations") or {}).items()
        }
        return cls(
            snapshot_id=str(data["snapshot_id"]),
            kind=str(data.get("kind") or "delta"),
            parents=tuple(ParentRef.from_dict(p) for p in data.get("parents") or []),
            created_at=str(data.get("created_at") or ""),
            relations=relations,
            schema_versions=dict(data.get("schema_versions") or {}),
            provenance_sha256=str(data.get("provenance_sha256") or ""),
        )
