"""The SQL-engagement leg: the part's spans land in a
HitCache store face at segment grain and hitcache_sql
evaluates each record's cascade over it, node relations
materializing once per part."""

from __future__ import annotations

import time
from datetime import UTC, datetime

import pyarrow as pa
from edgar_sec.infra.storage import duckdb as edgar_duckdb

from derivative_user.engine import hitcache_sql
from derivative_user.engine.diskterm import TEMP_CAP_DIVISOR, apply_temp_cap
from derivative_user.engine.pqfire_base import (
    checkpoint,
    stream_batches,
)
from derivative_user.infra.stores.hitcache import HitCache

# The SQL store's temp allowance as a fraction of the job's
# disk term: its spill is one consumer of the run's priced
# footprint, never a free-disk percentage face. The divisor
# is the disk-term helper's one value, kept under this name
# for the standing tests.
SQL_TEMP_FRACTION = TEMP_CAP_DIVISOR


class SqlEngagementLeg:
    """The engagement's build and admission reads, mixed
    into the fire engine."""

    @staticmethod
    def _seg_key(doc_id: str, seg_index: int) -> str:
        return f"{doc_id}#{seg_index}"

    def _build_sql_store(self, union) -> None:
        """Engage hitcache_sql over this part's spans, landed in a
        HitCache store face at segment grain; the snapshot is the
        part_digest and the store stamp is a fixed constant."""
        t0 = time.time()
        store_path = self.workdir / "hitcache-sql.db"
        if store_path.exists():
            store_path.unlink()
        store_wal = store_path.with_name(store_path.name + ".wal")
        if store_wal.exists():
            store_wal.unlink()
        cache = HitCache(store_path)
        set_memory = "SET memory_limit=" + edgar_duckdb.sql_literal(self.memory_limit)
        cache._con.execute(set_memory)
        set_temp = "SET temp_directory=" + edgar_duckdb.sql_literal(
            str(self.workdir / "sqltmp")
        )
        cache._con.execute(set_temp)
        # The disk term is required: an engine reaching this
        # leg without one is a construction error, never an
        # uncapped store.
        apply_temp_cap(cache._con, self.disk_limit, divisor=SQL_TEMP_FRACTION)
        snapshot = self.part_digest
        stamp = datetime(1970, 1, 1, tzinfo=UTC)

        reader = stream_batches(
            self.con,
            "SELECT doc_id, seg_index FROM segments ORDER BY doc_id, seg_index",
            8192,
        )
        seg_keys = [
            self._seg_key(doc_id, seg_index)
            for rb in reader
            for doc_id, seg_index in zip(
                rb.column("doc_id").to_pylist(),
                rb.column("seg_index").to_pylist(),
                strict=True,
            )
        ]
        cache.set_universe(snapshot, seg_keys)
        self.sql_universe_n = len(seg_keys)

        counts: dict[str, int] = {}
        pbatch: dict[str, list] = {
            name: []
            for name in (
                "leaf_id",
                "source",
                "snapshot_id",
                "doc_id",
                "adsh",
                "cik",
                "file_date",
                "form_doc",
                "file_type",
            )
        }
        pschema = pa.schema(
            [
                ("leaf_id", pa.string()),
                ("source", pa.string()),
                ("snapshot_id", pa.string()),
                ("doc_id", pa.string()),
                ("adsh", pa.string()),
                ("cik", pa.string()),
                ("file_date", pa.date32()),
                ("form_doc", pa.string()),
                ("file_type", pa.string()),
            ]
        )

        def pflush():
            if pbatch["leaf_id"]:
                table = pa.Table.from_pydict(pbatch, schema=pschema)
                cache._con.register("post_batch", table)
                cache._con.execute("INSERT INTO postings SELECT * FROM post_batch")
                cache._con.unregister("post_batch")
                for v in pbatch.values():
                    v.clear()

        reader = stream_batches(
            self.con,
            "SELECT DISTINCT leaf_id, doc_id, seg_index FROM spans "
            "ORDER BY leaf_id, doc_id, seg_index",
            8192,
        )
        for rb in reader:
            for leaf_id, doc_id, seg_index in zip(
                rb.column("leaf_id").to_pylist(),
                rb.column("doc_id").to_pylist(),
                rb.column("seg_index").to_pylist(),
                strict=True,
            ):
                counts[leaf_id] = counts.get(leaf_id, 0) + 1
                pbatch["leaf_id"].append(leaf_id)
                pbatch["source"].append("regex")
                pbatch["snapshot_id"].append(snapshot)
                pbatch["doc_id"].append(self._seg_key(doc_id, seg_index))
                for meta in ("adsh", "cik", "file_date", "form_doc", "file_type"):
                    pbatch[meta].append(None)
                if len(pbatch["leaf_id"]) >= 100_000:
                    pflush()
        pflush()

        sbatch: dict[str, list] = {
            name: []
            for name in (
                "leaf_id",
                "source",
                "snapshot_id",
                "doc_id",
                "start_tok",
                "end_tok",
            )
        }
        nspans = 0

        def sflush():
            nonlocal nspans
            if sbatch["leaf_id"]:
                table = pa.table(sbatch)
                cache._con.register("span_import", table)
                cache._con.execute("INSERT INTO spans SELECT * FROM span_import")
                cache._con.unregister("span_import")
                nspans += len(sbatch["leaf_id"])
                for v in sbatch.values():
                    v.clear()

        reader = stream_batches(
            self.con,
            "SELECT leaf_id, doc_id, seg_index, start_tok, end_tok "
            "FROM spans ORDER BY leaf_id, doc_id, seg_index, "
            "start_tok",
            8192,
        )
        for rb in reader:
            for leaf_id, doc_id, seg_index, s, e in zip(
                rb.column("leaf_id").to_pylist(),
                rb.column("doc_id").to_pylist(),
                rb.column("seg_index").to_pylist(),
                rb.column("start_tok").to_pylist(),
                rb.column("end_tok").to_pylist(),
                strict=True,
            ):
                sbatch["leaf_id"].append(leaf_id)
                sbatch["source"].append("regex")
                sbatch["snapshot_id"].append(snapshot)
                sbatch["doc_id"].append(self._seg_key(doc_id, seg_index))
                sbatch["start_tok"].append(s)
                sbatch["end_tok"].append(e)
                if len(sbatch["leaf_id"]) >= 100_000:
                    sflush()
        sflush()

        for _key, (leaf_id, pattern) in union.items():
            cache.register_leaf(
                leaf_id,
                pattern.pattern,
                "regex",
                snapshot,
                stamp,
                counts.get(leaf_id, 0),
            )
        self.sql_cache = cache
        checkpoint(cache._con)
        print(
            f"sql engagement: store built in "
            f"{round(time.time() - t0, 3)}s: {nspans} spans, "
            f"{sum(counts.values())} postings, "
            f"{self.sql_universe_n} segments, {len(union)} "
            f"leaves, snapshot {snapshot[:16]}",
            flush=True,
        )

    def _sql_admitted(self, node) -> tuple[set, dict]:
        """The record's admitted segments via the SQL engagement,
        at the store's document grain (this part's segments); a
        missing face here is a build defect, named as one."""
        result, stats = hitcache_sql.evaluate_with_stats(
            self.sql_cache, node, source="regex", snapshot_id=self.part_digest
        )
        if result.documents is None:
            raise AssertionError(
                f"sql engagement: unregistered leaf(s) {result.missing}"
            )
        admitted = set()
        for key in result.documents:
            doc_id, _, seg = key.rpartition("#")
            admitted.add((doc_id, int(seg)))
        return admitted, stats

    # -- pass 2: one record over the stored spans --------------------
