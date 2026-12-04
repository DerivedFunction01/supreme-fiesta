"""The harvest client seam.

Full-text harvest is a transport plus a deposit: the transport is
injected (a callable from query text to hit rows; the endpoint and
credentials are untracked configuration at the call site, never in
this package), and the hits land in the store through the deposit
family, so a harvest is a DAG node with provenance like any other
result set.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path

import pyarrow as pa

from families.deposit import deposit_results
from stores.relations import RelationSpec

HITS_SCHEMA = pa.schema(
    [("key", pa.string()), ("form", pa.string()), ("snippet", pa.string())]
)
HITS_SPEC = RelationSpec(name="hits", key_column="key", schema=HITS_SCHEMA)

Transport = Callable[[str], list[Mapping[str, str]]]


class HarvestClient:
    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def harvest(
        self,
        query: str,
        *,
        store_root: Path | str,
        branch: str = "main",
    ) -> str:
        """Run one query and deposit its hits; returns the snapshot id."""
        hits = self._transport(query)
        table = pa.Table.from_pylist(
            [
                {
                    "key": str(h["key"]),
                    "form": str(h.get("form", "")),
                    "snippet": str(h.get("snippet", "")),
                }
                for h in hits
            ],
            schema=HITS_SCHEMA,
        )
        provenance = [
            {
                "relation": "hits",
                "record_key": str(h["key"]),
                "origin": "harvest",
                "note": f"query: {query}",
            }
            for h in hits
        ]
        return deposit_results(
            store_root,
            relations={"hits": table},
            specs={"hits": HITS_SPEC},
            provenance=provenance,
            branch=branch,
        )
