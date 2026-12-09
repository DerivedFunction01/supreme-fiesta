"""Compiled leaves on the hit cache: the firing plan's transport.

This is the compiled-leaf route the pricing path runs: a step the
cache already holds for the plan's snapshot resolves from the
cache, and a step it does not hold fires live once through the
row transport, its postings landing through the harvest ingest
form (document grain, source on every row) under the step's
compiled expression — the leaf set's provenance. From its first
fire on, the leaf serves from the cache.

Two boundaries are named refusals, never silent degradations. A
regex step is never fired here: a regex leaf's ingest is the
body-scan leg (harvest.ingest_regex_leaf) at the caller's body
supply, so a regex step the cache does not hold refuses, naming
that home. A cap-split part fires only through the caller's
part-query composer (the endpoint's rendering of a partition
value is call-site configuration, like the transport itself);
without one the part refuses by name rather than firing the
whole leaf over the cap the plan priced the split against.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from datetime import datetime
from typing import Any

from derivative_user.engine.families.harvest import ingest_efts_shard
from derivative_user.engine.families.stageb import (
    CapSplit,
    FireOutcome,
    FiringStep,
)
from derivative_user.infra.stores.hitcache import HitCache

#: The row transport: query text -> harvest rows, the harvest
#: client's transport shape. Endpoint and credentials are the
#: call site's untracked configuration, never this module's.
RowTransport = Callable[[str], Iterable[Mapping[str, Any]]]

#: Renders one cap-split part's query: (the step's expression,
#: the split, the partition value) -> the query text to fire.
PartQuery = Callable[[str, CapSplit, str], str]

_DOC_KEYS = ("doc_id", "document_id", "id", "key")


class CompiledCacheError(ValueError):
    """A step this transport cannot serve, with the reason named."""


def _doc_id(row: Mapping[str, Any]) -> str:
    """The harvest row form's document key, in ingest's key order."""
    for key in _DOC_KEYS:
        value = row.get(key)
        if value is not None:
            return str(value)
    raise CompiledCacheError(f"a harvest row carries no document key: {row!r}")


class CompiledCacheTransport:
    """A stageb FireTransport over the hit cache, bound to one
    snapshot: the plan's steps resolve under that snapshot or not
    at all."""

    def __init__(
        self,
        cache: HitCache,
        *,
        snapshot_id: str,
        rows_for_query: RowTransport,
        harvested_at: str | datetime,
        part_query: PartQuery | None = None,
    ) -> None:
        self._cache = cache
        self._snapshot_id = snapshot_id
        self._rows_for_query = rows_for_query
        self._harvested_at = harvested_at
        self._part_query = part_query

    def __call__(self, step: FiringStep, part: str | None) -> FireOutcome:
        if part is not None:
            return self._fire_part(step, part)
        status = self._cache.leaf_status(step.leaf_id, step.source, self._snapshot_id)
        if status is not None:
            rows = self._cache.fetch_postings(
                step.leaf_id, step.source, self._snapshot_id
            )
            return FireOutcome(
                hit_count=status,
                documents=frozenset(str(row["doc_id"]) for row in rows),
            )
        if step.source != "efts":
            raise CompiledCacheError(
                f"leaf {step.leaf_id!r} is a regex leaf the cache does not "
                f"hold under snapshot {self._snapshot_id!r}; regex leaves "
                "ingest through harvest.ingest_regex_leaf at the caller's "
                "body supply and are never fired by this transport"
            )
        rows = list(self._rows_for_query(step.expression))
        count = ingest_efts_shard(
            self._cache,
            rows,
            leaf_id=step.leaf_id,
            snapshot_id=self._snapshot_id,
            harvested_at=self._harvested_at,
            expression=step.expression,
        )
        return FireOutcome(
            hit_count=count,
            documents=frozenset(_doc_id(row) for row in rows),
        )

    def _fire_part(self, step: FiringStep, part: str) -> FireOutcome:
        if step.source != "efts" or step.split is None:
            raise CompiledCacheError(
                f"step {step.name!r} fires part {part!r} but carries no "
                "EFTS cap-split; a part fire is the split's alone"
            )
        if self._part_query is None:
            raise CompiledCacheError(
                f"step {step.name!r} prices a cap-split on "
                f"{step.split.key!r} but this transport carries no "
                "part-query composer; the part is not fired whole "
                "over the cap"
            )
        query = self._part_query(step.expression, step.split, part)
        rows = list(self._rows_for_query(query))
        posted = {
            str(row["doc_id"])
            for row in self._cache.fetch_postings(
                step.leaf_id, "efts", self._snapshot_id
            )
        }
        fresh = [row for row in rows if _doc_id(row) not in posted]
        ingest_efts_shard(
            self._cache,
            fresh,
            leaf_id=step.leaf_id,
            snapshot_id=self._snapshot_id,
            harvested_at=self._harvested_at,
            expression=step.expression,
        )
        cumulative = len(
            self._cache.fetch_postings(step.leaf_id, "efts", self._snapshot_id)
        )
        self._cache.register_leaf(
            step.leaf_id,
            step.expression,
            "efts",
            self._snapshot_id,
            self._harvested_at,
            cumulative,
        )
        return FireOutcome(
            hit_count=len(fresh),
            documents=frozenset(_doc_id(row) for row in fresh),
        )
