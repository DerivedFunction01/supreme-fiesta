"""The body-read family, on the store seam.

One intent: fetch a body by key from its store and hand it to span
construction. The read goes through the catalog — bounds-pruned,
never a whole-store read.
"""

from __future__ import annotations

from families.spans import Span, build_spans
from stores.catalog import Catalog

BODIES_RELATION = "bodies"


def read_body(catalog: Catalog, key: str, *, relation: str = BODIES_RELATION) -> str:
    row = catalog.fetch(relation, key)
    if row is None:
        raise KeyError(f"no body under key: {key}")
    return str(row["body"])


def spans_for(
    catalog: Catalog, key: str, *, anchor: str, relation: str = BODIES_RELATION
) -> list[Span]:
    return build_spans(read_body(catalog, key, relation=relation), anchor=anchor)
