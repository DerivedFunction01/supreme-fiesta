"""The hit store: the consumer's named, schema-carrying output, in
the DAG snapshots-root form under the pair identity. Publication
follows the discipline whose home is corpus/producer/publication.py;
read-back pins the snapshot whose manifest records the pair."""

from __future__ import annotations

import hashlib
import pathlib

from corpus.producer import build as build_mod
from corpus.producer import dag_specs
from corpus.producer import publication as publication_mod
from corpus.producer import publish as publish_mod

HITCACHE_PREFIX = "hitcache/"
STAGING_BATCH_ROWS = 1024


def _iter_row_batches(rows, batch_size=STAGING_BATCH_ROWS):
    """Yield successive lists of at most batch_size rows."""
    chunk = []
    for row in rows:
        chunk.append(row)
        if len(chunk) >= batch_size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def _stage_relation_record_batches(root, snapshot_id, record_batches,
                                   declaration, spec):
    """Write Arrow RecordBatches for one relation incrementally to a
    single parquet part through ParquetWriter and return its
    descriptor."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    path = (
        pathlib.Path(root) / snapshot_id / declaration.name
        / "part-00000.parquet"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    row_count = 0
    key_min = None
    key_max = None
    writer = pq.ParquetWriter(path, spec.schema)
    try:
        for batch in record_batches:
            if batch.num_rows == 0:
                continue
            table = pa.Table.from_batches([batch]).cast(spec.schema)
            writer.write_table(table)
            row_count += table.num_rows
            key_col = table.column("filing_key")
            for value in key_col.to_pylist():
                if value is None:
                    continue
                if key_min is None or value < key_min:
                    key_min = value
                if key_max is None or value > key_max:
                    key_max = value
    finally:
        writer.close()
    byte_size = path.stat().st_size
    return {
        "path": f"{snapshot_id}/{declaration.name}/part-00000.parquet",
        "sha256": build_mod._sha256_file(path),
        "row_count": row_count,
        "byte_size": byte_size,
        "key_min": key_min,
        "key_max": key_max,
    }


def _stage_relation_part(root, snapshot_id, rows, declaration, spec,
                         batch_size=STAGING_BATCH_ROWS):
    """Write rows for one relation incrementally in Arrow batches and
    return its descriptor."""
    import pyarrow as pa

    def _batches():
        for chunk in _iter_row_batches(rows, batch_size=batch_size):
            yield pa.RecordBatch.from_pylist(chunk, schema=spec.schema)

    return _stage_relation_record_batches(
        root, snapshot_id, _batches(), declaration, spec
    )


def _stage_ordered_relation_from_parts(root, snapshot_id, staged_parts,
                                       declaration, spec,
                                       batch_size=STAGING_BATCH_ROWS):
    """Order staged parquet parts through DuckDB and write the final
    relation part incrementally from Arrow batches."""
    if not staged_parts:
        return _stage_relation_record_batches(
            root, snapshot_id, (), declaration, spec
        )
    from edgar_sec.infra.storage import duckdb as duckdb_storage

    cols = ", ".join(name for name, _ in declaration.fields)
    order_by = ", ".join(declaration.sort_order)
    quoted = ", ".join(
        "'" + str(path).replace("'", "''") + "'" for path in staged_parts
    )
    query = (
        f"SELECT {cols} FROM read_parquet([{quoted}]) ORDER BY {order_by}"
    )
    con = duckdb_storage.connect(database=":memory:")
    try:
        reader = con.sql(query).to_arrow_reader(batch_size=batch_size)
        return _stage_relation_record_batches(
            root, snapshot_id, reader, declaration, spec
        )
    finally:
        con.close()


def _stage_part(root, snapshot_id, rows):
    """Write the hit rows incrementally as one parquet part under the
    snapshot id and return its descriptor, with the filing-key range
    the query layer prunes on."""
    return _stage_relation_part(
        root, snapshot_id, rows,
        dag_specs.HIT_RELATION, dag_specs.hit_relation_spec(),
    )


def _publish_staged_parts(root, snapshot_id, part, cov_part,
                          corpus_identity, list_set_identity,
                          expected_parent_id, parent=None, branch="main",
                          created_at=""):
    from edgar_sec.infra.storage.dag.working.key_index import (
        build_index_parts,
    )

    root = pathlib.Path(root)
    spec = dag_specs.hit_relation_spec()
    index_relations = build_index_parts(
        [(root / part["path"], part["path"])], spec,
        root / snapshot_id, path_prefix=f"{snapshot_id}/",
    )
    relations = {dag_specs.HIT_RELATION.name: [part], **index_relations}
    if cov_part is not None:
        cov_decl = dag_specs.COVERAGE_RELATION
        cov_spec = dag_specs.coverage_relation_spec()
        cov_index = build_index_parts(
            [(root / cov_part["path"], cov_part["path"])], cov_spec,
            root / snapshot_id, path_prefix=f"{snapshot_id}/",
        )
        relations[cov_decl.name] = [cov_part]
        relations.update(cov_index)
    record = publication_mod.publish_hit_node(
        root, relations, corpus_identity, list_set_identity,
        expected_parent_id, parent=parent, branch=branch,
        created_at=created_at,
    )
    publish_mod._checkpoint_catalog(root / publish_mod._catalog_names()[0])
    record["row_count"] = part["row_count"]
    if cov_part is not None:
        record["coverage_count"] = cov_part["row_count"]
    return record


def publish_hit_store_from_staged(root, staged, corpus_identity,
                                  list_set_identity, expected_parent_id,
                                  parent=None, branch="main", created_at=""):
    """Publish one hit node from staged per-batch parquet parts:
    DuckDB orders each relation over the staged parts and
    ParquetWriter streams the final part incrementally."""
    root = pathlib.Path(root)
    kind = "delta" if parent is not None else "checkpoint"
    snapshot_id = publication_mod.hit_snapshot_id(
        corpus_identity, list_set_identity, kind,
        parent["snapshot_id"] if parent else None,
    )
    part = _stage_ordered_relation_from_parts(
        root, snapshot_id, staged["hit_parts"],
        dag_specs.HIT_RELATION, dag_specs.hit_relation_spec(),
    )
    cov_part = _stage_ordered_relation_from_parts(
        root, snapshot_id, staged["coverage_parts"],
        dag_specs.COVERAGE_RELATION, dag_specs.coverage_relation_spec(),
    )
    return _publish_staged_parts(
        root, snapshot_id, part, cov_part, corpus_identity,
        list_set_identity, expected_parent_id, parent=parent,
        branch=branch, created_at=created_at,
    )


def publish_hit_store(root, rows, corpus_identity, list_set_identity,
                      expected_parent_id, parent=None, branch="main",
                      created_at="", coverage_rows=None):
    """Publish one hit node under its pair identity and return its run
    record. With a parent, the node is a delta under an unchanged pair;
    without one, a checkpoint. A stale parent raises StaleParentError."""
    root = pathlib.Path(root)
    kind = "delta" if parent is not None else "checkpoint"
    snapshot_id = publication_mod.hit_snapshot_id(
        corpus_identity, list_set_identity, kind,
        parent["snapshot_id"] if parent else None,
    )
    part = _stage_part(root, snapshot_id, rows)
    cov_part = None
    if coverage_rows is not None:
        cov_part = _stage_relation_part(
            root, snapshot_id, coverage_rows,
            dag_specs.COVERAGE_RELATION,
            dag_specs.coverage_relation_spec(),
        )
    return _publish_staged_parts(
        root, snapshot_id, part, cov_part, corpus_identity,
        list_set_identity, expected_parent_id, parent=parent,
        branch=branch, created_at=created_at,
    )


class PrefixedProvider:
    """One provider composed with a bucket prefix: fetches join the
    prefix before delegating, and the class carries no hub logic of
    its own. The prefix composition's one home, on the read side."""

    def __init__(self, provider, prefix=HITCACHE_PREFIX):
        self.provider = provider
        self.prefix = prefix

    @property
    def name(self):
        return self.provider.name + " prefix " + self.prefix

    def fetch(self, relative_path, dest):
        return self.provider.fetch(self.prefix + relative_path, dest)


def bucket_provider(bucket, token=None, prefix=HITCACHE_PREFIX):
    """The hit store's bucket provider: the published package's bucket
    provider, built through its factory and composed with the
    hitcache/ prefix the hit root lives under."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    return PrefixedProvider(
        build_provider("huggingface-bucket", bucket, token=token),
        prefix=prefix,
    )


class HitStoreReader:
    """A pinned read over one hit snapshots root, through the remote
    root form: the catalog fetch is the freshness act, parts
    materialize digest-verified, resolution over the pinned lineage."""

    def __init__(self, provider, cache_root):
        self.provider = provider
        self.cache_root = pathlib.Path(cache_root)

    def refresh(self):
        """The freshness act, forced: drop the cached catalog so the
        next read fetches the root's current catalog. Materialized
        parts stay; their digests re-verify on use."""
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
        """Every hit row under the pair, read through the DAG's compiled
        DuckDB views over the pinned lineage. A pair no node records is
        refused by name, never read stale."""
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


    def coverage_for_pair(self, corpus_identity, list_set_identity):
        """Every coverage row under the pair, or [] where the pinned
        lineage carries no coverage relation (pre-cure hit root)."""
        snapshot_id = self.snapshot_for_pair(
            corpus_identity, list_set_identity
        )
        if snapshot_id is None:
            raise LookupError(
                "no hit store resolvable for pair: corpus "
                + corpus_identity + ", lists " + list_set_identity
            )
        lineage = self._materialize_lineage(snapshot_id)
        cov_name = dag_specs.COVERAGE_RELATION.name
        if not any(cov_name in node.relations for node in lineage.nodes):
            return []
        from edgar_sec.infra.storage.dag.working.resolution import (
            compile_virtual_views,
        )
        from edgar_sec.infra.storage import duckdb as duckdb_storage

        spec = dag_specs.coverage_relation_spec()
        con = duckdb_storage.connect(database=":memory:")
        try:
            views = compile_virtual_views(
                con, [spec], lineage, self.cache_root
            )
            fetched = con.execute(
                "SELECT filing_key, accession, cik, fiscal_year, "
                "fully_read, sentence_count FROM " + views[spec.name]
                + " ORDER BY filing_key"
            ).fetchall()
        finally:
            con.close()
        names = [name for name, _ in dag_specs.COVERAGE_RELATION.fields]
        rows = []
        for values in fetched:
            row = dict(zip(names, values))
            row["fully_read"] = bool(row["fully_read"])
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


def read_local_coverage(root, corpus_identity, list_set_identity,
                        cache_root):
    """The pinned coverage read over a local snapshots root, or []
    where the snapshot carries no coverage relation."""
    from edgar_sec.infra.storage.remote.local import (
        LocalDirectoryProvider,
    )

    reader = HitStoreReader(LocalDirectoryProvider(root), cache_root)
    return reader.coverage_for_pair(corpus_identity, list_set_identity)


def upload_hit_root(local_root, bucket, token=None, provider=None,
                    prefix=HITCACHE_PREFIX):
    """Upload one published hit snapshots root to the corpus bucket's
    hitcache/ prefix: every part and node file first, the catalog file
    last, so a torn upload leaves readers on the previous tip."""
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
