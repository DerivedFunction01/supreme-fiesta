"""The hit store: the consumer's named, schema-carrying output,
in the DAG snapshots-root form under the pair identity.

The store's schema record is the hit relation's declaration
(corpus/producer/dag_specs.py, the declaration's one home): one
relation, hits, per document and per sentence, the list entries
that hit, their token positions, and their slot assignments, with
the filing key as a declared index key. The RelationSpec object
is built from the declaration through the published package.

Publication follows the publication discipline whose home is
corpus/producer/publication.py: parts stage under the snapshot
id, the node manifest records the pair identity (corpus identity,
list-set identity) in its metadata, and publication is
compare-and-swap of the branch tip under the one exclusive
publication lock with the expected-parent guard. A full rebuild
under a minted pair publishes as a checkpoint node anchoring that
pair's lineage; a corpus extension under an unchanged pair
publishes as a delta on it. Snapshot ids name their pair: a
checkpoint id is the pair's digest, a delta id names the pair and
its parent. Uploads of a published root to the bucket home order
parts first and catalog last (upload_hit_root), so a torn upload
leaves readers on the previous tip.

Read-back pins the snapshot id whose manifest records the pair
and resolves through the remote root form: the catalog fetch is
the freshness act, parts materialize digest-verified, and
resolution compiles the DAG's DuckDB views over the pinned
lineage. A store under a mismatched pair is unresolvable by
construction: no node's manifest records the pair, so the pin
lookup finds nothing and the read refuses by name.
"""

from __future__ import annotations

import hashlib
import pathlib

from corpus.producer import dag_specs
from corpus.producer import publication as publication_mod
from corpus.producer import publish as publish_mod

HITCACHE_PREFIX = "hitcache/"


def _stage_part(root, snapshot_id, rows):
    """Write the hit rows as one parquet part under the snapshot
    id and return its descriptor, with the filing-key range the
    query layer prunes on."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    declaration = dag_specs.HIT_RELATION
    spec = dag_specs.hit_relation_spec()
    columns = {name: [] for name, _ in declaration.fields}
    for row in rows:
        for name, _kind in declaration.fields:
            columns[name].append(row[name])
    table = pa.table(columns, schema=spec.schema)
    path = (
        pathlib.Path(root) / snapshot_id / declaration.name
        / "part-00000.parquet"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path)
    data = path.read_bytes()
    keys = [row["filing_key"] for row in rows]
    return {
        "path": f"{snapshot_id}/{declaration.name}/part-00000.parquet",
        "sha256": hashlib.sha256(data).hexdigest(),
        "row_count": table.num_rows,
        "byte_size": len(data),
        "key_min": min(keys) if keys else None,
        "key_max": max(keys) if keys else None,
    }


def publish_hit_store(root, rows, corpus_identity, list_set_identity,
                      expected_parent_id, parent=None, branch="main",
                      created_at=""):
    """Publish one hit node under its pair identity and return the
    run record for the act: the snapshot id, its manifest_sha256 as
    recorded in the catalog, its kind, the pair it records, and the
    row count. With a parent, the node is a delta carrying the
    extension's rows under an unchanged pair; without one, a
    checkpoint from a full rebuild. A stale expected parent raises
    the package's StaleParentError and leaves the tip unchanged.
    The publication act itself is the publication module's; this
    act stages the part and its key index first."""
    from edgar_sec.infra.storage.dag.working.key_index import (
        build_index_parts,
    )

    root = pathlib.Path(root)
    kind = "delta" if parent is not None else "checkpoint"
    snapshot_id = publication_mod.hit_snapshot_id(
        corpus_identity, list_set_identity, kind,
        parent["snapshot_id"] if parent else None,
    )
    part = _stage_part(root, snapshot_id, rows)
    spec = dag_specs.hit_relation_spec()
    index_relations = build_index_parts(
        [(root / part["path"], part["path"])], spec,
        root / snapshot_id, path_prefix=f"{snapshot_id}/",
    )
    relations = {dag_specs.HIT_RELATION.name: [part], **index_relations}
    record = publication_mod.publish_hit_node(
        root, relations, corpus_identity, list_set_identity,
        expected_parent_id, parent=parent, branch=branch,
        created_at=created_at,
    )
    publish_mod._checkpoint_catalog(root / publish_mod._catalog_names()[0])
    record["row_count"] = len(rows)
    return record


class PrefixedProvider:
    """One provider composed with a bucket prefix: the wrapped
    provider addresses a bucket-rooted store, and the hit root
    lives under a prefix of the corpus bucket, so fetches join
    the prefix before delegating. Carries no hub logic of its
    own: the download, the token, and the failure form are the
    wrapped provider's. The prefix composition has no form in the
    published package's provider set; this class is its one home,
    carried by the hit store's read side."""

    def __init__(self, provider, prefix=HITCACHE_PREFIX):
        self.provider = provider
        self.prefix = prefix

    @property
    def name(self):
        return self.provider.name + " prefix " + self.prefix

    def fetch(self, relative_path, dest):
        return self.provider.fetch(self.prefix + relative_path, dest)


def bucket_provider(bucket, token=None, prefix=HITCACHE_PREFIX):
    """The hit store's bucket provider: the published package's
    bucket provider, built through its factory and composed with
    the hitcache/ prefix the hit root lives under in the corpus
    bucket."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    return PrefixedProvider(
        build_provider("huggingface-bucket", bucket, token=token),
        prefix=prefix,
    )


class HitStoreReader:
    """A pinned read over one hit snapshots root, through the
    remote root form: a provider, a local cache, the catalog fetch
    as the freshness act, digest-verified part materialization,
    and DuckDB resolution over the pinned lineage."""

    def __init__(self, provider, cache_root):
        self.provider = provider
        self.cache_root = pathlib.Path(cache_root)

    def refresh(self):
        """The freshness act, forced: drop the cached catalog so
        the next read fetches the root's current catalog. Parts
        already materialized stay; their digests re-verify on
        use."""
        db_name, sidecars = publish_mod._catalog_names()
        for name in (db_name,) + sidecars:
            (self.cache_root / name).unlink(missing_ok=True)

    def _catalog(self):
        from edgar_sec.infra.storage.dag import catalog as catalog_mod

        db_name = publish_mod._catalog_names()[0]
        catalog_path = self.cache_root / db_name
        if not catalog_path.is_file():
            self.cache_root.mkdir(parents=True, exist_ok=True)
            self.provider.fetch(db_name, catalog_path)
        return catalog_mod.DAGCatalog(self.cache_root, read_only=True)

    def snapshot_for_pair(self, corpus_identity, list_set_identity):
        """The pinned snapshot id for one pair, or None where no
        node's manifest records the pair."""
        from edgar_sec.infra.storage.dag import catalog as catalog_mod

        catalog = self._catalog()
        candidates = catalog_mod.DAGCatalog.find_snapshot_ids_by_metadata(
            self.cache_root, "corpus_identity", corpus_identity
        )
        for snapshot_id in candidates:
            manifest = catalog.get_manifest(snapshot_id)
            if manifest is None:
                continue
            if dict(manifest.metadata).get(
                "list_set_identity"
            ) == list_set_identity:
                return snapshot_id
        return None

    def _materialize_lineage(self, snapshot_id):
        from edgar_sec.infra.storage.dag.working.traversal import (
            resolve_lineage,
        )

        lineage = resolve_lineage(self.cache_root, snapshot_id)
        for node in lineage.nodes:
            for parts in node.relations.values():
                for part in parts:
                    dest = self.cache_root / part.path
                    if dest.is_file() and hashlib.sha256(
                        dest.read_bytes()
                    ).hexdigest() == part.sha256:
                        continue
                    self.provider.fetch(part.path, dest)
                    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
                    if digest != part.sha256:
                        raise ValueError(
                            "hit part sha256 mismatch: " + part.path
                        )
        return lineage

    def rows_for_pair(self, corpus_identity, list_set_identity):
        """Every hit row under the pair, read through the DAG's
        compiled DuckDB views over the pinned lineage, in the hit
        relation's sort order. A pair no node records is refused
        by name: a miss by construction, never a stale read."""
        snapshot_id = self.snapshot_for_pair(
            corpus_identity, list_set_identity
        )
        if snapshot_id is None:
            raise LookupError(
                "no hit store resolvable for pair: corpus "
                + corpus_identity + ", lists " + list_set_identity
            )
        lineage = self._materialize_lineage(snapshot_id)
        from edgar_sec.infra.storage.dag.working.resolution import (
            compile_virtual_views,
        )
        from edgar_sec.infra.storage import duckdb as duckdb_storage

        spec = dag_specs.hit_relation_spec()
        con = duckdb_storage.connect(database=":memory:")
        try:
            views = compile_virtual_views(
                con, [spec], lineage, self.cache_root
            )
            fetched = con.execute(
                "SELECT filing_key, accession, cik, fiscal_year, "
                "sentence_index, entry_id, token_positions, "
                "slot_assignments FROM " + views[spec.name]
                + " ORDER BY filing_key, sentence_index, entry_id"
            ).fetchall()
        finally:
            con.close()
        names = [name for name, _ in dag_specs.HIT_RELATION.fields]
        rows = []
        for values in fetched:
            row = dict(zip(names, values))
            row["token_positions"] = list(row["token_positions"] or [])
            row["slot_assignments"] = list(row["slot_assignments"] or [])
            rows.append(row)
        return rows


def read_local(root, corpus_identity, list_set_identity, cache_root):
    """The pinned read over a local snapshots root, through the
    reader form above with the published package's local
    directory provider."""
    from edgar_sec.infra.storage.remote.local import (
        LocalDirectoryProvider,
    )

    reader = HitStoreReader(LocalDirectoryProvider(root), cache_root)
    return reader.rows_for_pair(corpus_identity, list_set_identity)


def upload_hit_root(local_root, bucket, token=None, provider=None,
                    prefix=HITCACHE_PREFIX):
    """Upload one published hit snapshots root to the corpus
    bucket's hitcache/ prefix, ordered: every part and node file
    first, in path order, then the catalog file last in its own
    call, so a torn upload leaves readers on the previous tip.
    Uploads ride the published package's bucket provider. Returns
    the destination paths in upload order."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    local_root = pathlib.Path(local_root)
    db_name, sidecars = publish_mod._catalog_names()
    catalog_path = local_root / db_name
    if not catalog_path.is_file():
        raise FileNotFoundError(
            "hit snapshots root carries no catalog: " + str(local_root)
        )
    publish_mod._checkpoint_catalog(catalog_path)
    provider = provider or build_provider(
        "huggingface-bucket", bucket, token=token
    )
    adds = []
    for path in sorted(local_root.rglob("*")):
        if not path.is_file() or path.name in sidecars:
            continue
        if path.name.endswith(".lock"):
            continue
        if path == catalog_path:
            continue
        dest = prefix + path.relative_to(local_root).as_posix()
        adds.append((dest, path))
    if adds:
        provider.put_many(adds)
    provider.put(prefix + db_name, catalog_path)
    return [dest for dest, _ in adds] + [prefix + db_name]
