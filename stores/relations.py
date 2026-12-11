"""Declarative relation contracts for store nodes.

A relation spec names the relation, its key column, its Parquet
schema, and how a node's parts merge with its ancestors': 'upsert'
(a newer node's row shadows an ancestor's row with the same key) or
'append' (rows accumulate). Parts are written sorted by key, split
at max_rows_per_part, so key bounds prune reads.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pyarrow as pa

MergeStrategy = Literal["upsert", "append"]

PROVENANCE_RELATION = "_provenance"
PROVENANCE_SCHEMA = pa.schema(
    [
        ("relation", pa.string()),
        ("record_key", pa.string()),
        ("origin", pa.string()),
        ("note", pa.string()),
    ]
)


@dataclass(frozen=True, slots=True)
class RelationSpec:
    name: str
    key_column: str
    schema: pa.Schema
    merge_strategy: MergeStrategy = "upsert"
    max_rows_per_part: int = 1024

    def __post_init__(self) -> None:
        if not self.name or not self.name.isidentifier():
            raise ValueError(f"invalid relation name: {self.name!r}")
        if self.key_column not in self.schema.names:
            raise ValueError(
                f"key column {self.key_column!r} not in schema for {self.name}"
            )
        if self.max_rows_per_part <= 0:
            raise ValueError("max_rows_per_part must be positive")
