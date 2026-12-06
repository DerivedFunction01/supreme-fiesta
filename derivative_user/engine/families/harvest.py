"""The harvest client seam: injected transport plus deposit.
Transport is a callable from query text to hit rows; endpoint and
credentials are untracked call-site configuration, never in-package.
Hits deposit via the deposit family as a DAG node with provenance.
"""

from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

import pyarrow as pa

from derivative_user.engine.families.deposit import deposit_results
from derivative_user.infra.stores.hitcache import HitCache
from derivative_user.infra.stores.relations import RelationSpec

HITS_SCHEMA = pa.schema(
    [("key", pa.string()), ("form", pa.string()), ("snippet", pa.string())]
)
HITS_SPEC = RelationSpec(name="hits", key_column="key", schema=HITS_SCHEMA)

Transport = Callable[[str], list[Mapping[str, str]]]


_TOKEN_RE = re.compile(r"\S+")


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


# -- Hit-cache ingest legs ----------------------------------------------
# Module side only: no network or file walking; rows and bodies arrive
# as parameters and land in posting form (document grain, source per row).

#: Text form for regex-ingested bodies: the bodyread canonical conversion,
#: whitespace-collapsed; named per leaf set via `text_form` at ingest - a
#: leaf set scanned over any other form is a different leaf set.
TEXT_FORM = "bodyread.html_to_text(collapse=True)"


def _row_value(row: Mapping[str, Any], *names: str) -> Any:
    for name in names:
        if name in row and row[name] is not None:
            return row[name]
    return None


def ingest_efts_shard(
    cache: HitCache,
    rows: Iterable[Mapping[str, Any]],
    *,
    leaf_id: str,
    snapshot_id: str,
    harvested_at: str | datetime,
    expression: str | None = None,
) -> int:
    """Load one harvested EFTS shard into the cache; return the document count.
    Postings land at document grain; a multi-cik row writes its first cik,
    the full list staying on the shard of record. Leaf hit_count = documents.
    """
    postings: list[dict[str, Any]] = []
    for row in rows:
        ciks = _row_value(row, "ciks", "cik")
        if isinstance(ciks, (list, tuple)):
            cik = str(ciks[0]) if ciks else None
        elif ciks is not None:
            cik = str(ciks)
        else:
            cik = None
        file_date = _row_value(row, "file_date")
        postings.append(
            {
                "leaf_id": leaf_id,
                "source": "efts",
                "snapshot_id": snapshot_id,
                "doc_id": str(_row_value(row, "doc_id", "document_id", "id", "key")),
                "adsh": _row_value(row, "adsh"),
                "cik": cik,
                "file_date": str(file_date) if file_date is not None else None,
                "form_doc": _row_value(row, "form_doc", "form"),
                "file_type": _row_value(row, "file_type"),
            }
        )
    cache.add_postings(postings)
    cache.register_leaf(
        leaf_id,
        expression if expression is not None else leaf_id,
        "efts",
        snapshot_id,
        harvested_at,
        len(postings),
    )
    return len(postings)


def ingest_regex_leaf(
    cache: HitCache,
    leaf_id: str,
    expression: str,
    bodies: Iterable[tuple[str, str]],
    *,
    snapshot_id: str,
    harvested_at: str | datetime,
    text_form: str = TEXT_FORM,
) -> int:
    """Scan one leaf's regex over held bodies (in the leaf set's text form).
    `bodies` is (doc_id, text) pairs; tokens are whitespace-split. Matches
    record token spans (end exclusive); tokenless ones none; returns doc count.
    """
    pattern = re.compile(expression)
    postings: list[dict[str, Any]] = []
    spans: list[dict[str, Any]] = []
    for doc_id, text in bodies:
        token_spans = [(m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]
        if not token_spans:
            continue
        starts = [start for start, _ in token_spans]
        ends = [end for _, end in token_spans]
        matched = False
        for match in pattern.finditer(text):
            char_start, char_end = match.start(), match.end()
            if char_start == char_end:
                continue
            start_tok = bisect_right(ends, char_start)
            end_tok = bisect_left(starts, char_end)
            if start_tok >= end_tok:
                continue
            matched = True
            spans.append(
                {
                    "leaf_id": leaf_id,
                    "source": "regex",
                    "snapshot_id": snapshot_id,
                    "doc_id": doc_id,
                    "start_tok": start_tok,
                    "end_tok": end_tok,
                }
            )
        if matched:
            postings.append(
                {
                    "leaf_id": leaf_id,
                    "source": "regex",
                    "snapshot_id": snapshot_id,
                    "doc_id": doc_id,
                    "adsh": None,
                    "cik": None,
                    "file_date": None,
                    "form_doc": None,
                    "file_type": None,
                }
            )
    cache.add_spans(spans)
    cache.add_postings(postings)
    cache.register_leaf(
        leaf_id, expression, "regex", snapshot_id, harvested_at, len(postings)
    )
    return len(postings)
