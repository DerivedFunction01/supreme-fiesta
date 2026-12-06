"""stores: document stores in the snapshot DAG form.

Stored fixtures live as content-addressed DAG nodes. Each publish is
one immutable node whose snapshot id derives from its verified
inputs, carrying a node manifest (parent references for
derived-from lineage, part descriptors per relation), a provenance
relation, and Parquet parts with declared schemas and key columns.
Publication is CAS-guarded on a branch tip pointer: a publish lands
only on the tip it read, nodes are never rewritten in place, and the
pointer itself is small text — the form that satisfies the
write-in-place rule for stores.

One catalog loader is the single reader. Random access reads
Parquet key bounds, so a by-key fetch touches only the part and row
range that holds the key; full reads are chunked iterators with a
named chunk bound — there is no whole-store read API.
"""

from derivative_user.infra.stores.build import build_node
from derivative_user.infra.stores.catalog import BrokenLineageError, Catalog
from derivative_user.infra.stores.hitcache import HitCache
from derivative_user.infra.stores.manifest import (
    NodeManifest,
    ParentRef,
    PartDescriptor,
)
from derivative_user.infra.stores.publish import StaleTipError, publish_node, read_tip
from derivative_user.infra.stores.relations import RelationSpec

__all__ = [
    "BrokenLineageError",
    "Catalog",
    "HitCache",
    "NodeManifest",
    "ParentRef",
    "PartDescriptor",
    "RelationSpec",
    "StaleTipError",
    "build_node",
    "publish_node",
    "read_tip",
]
