"""The fire engine: counts and leaf-hit detection over the
planted corpus in its Parquet form. One streaming spans
pass per part, per-record evaluation from the stored spans,
postings in bounded Arrow batches."""

from __future__ import annotations

import gc
import json
import os
import re
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow as pa
from edgar_sec.infra.storage import duckdb as edgar_duckdb

from derivative_user.engine import hitcontext as hc
from derivative_user.engine.families import hitcache as famcache
from derivative_user.engine.pqfire_base import (
    LEG_SCHEMA,
    POSTING_SCHEMA,
    SEGMENT_SCHEMA,
    DiskWatchdog,
    RssWatchdog,
    _limit_bytes,
    checkpoint,
    delta_slug,
    open_db,
    part_files,
    pat_key,
    record_key,
    remove_scratch,
    scalar,
    stream_batches,
)
from derivative_user.engine.pqfire_cache import SpansCacheLeg, evict_spans_cache
from derivative_user.engine.pqfire_sql import SqlEngagementLeg
from derivative_user.engine.pqfire_write import (
    WRITE_EPOCH_TEXT_BYTES,
    FireWriteLeg,
)
from derivative_user.infra.stores.hitcache import HitCache

__all__ = [
    "DiskWatchdog",
    "FireEngine",
    "RssWatchdog",
    "checkpoint",
    "contexts_from_spans",
    "delta_slug",
    "open_db",
    "remove_scratch",
    "part_files",
    "pat_key",
    "record_key",
    "row_segments",
    "smoke",
    "stream_batches",
]


def contexts_from_spans(
    doc_id: str,
    seg_index: int,
    seg_kind: str,
    canon: str,
    node: Any,
    spans_in: dict[str, list[tuple[int, int]]],
    leaf_ids: Any,
) -> Iterator[dict]:
    """The harness's per-segment context assembly, with leaf
    spans supplied from the spans table instead of recomputed;
    every other step is the harness's own code path."""
    segment = hc._segment(canon)
    # The harness builds a span list for every pattern leaf; leaves
    # with no span in this segment enter as empty lists.
    spans = {lid: spans_in.get(lid, []) for lid in leaf_ids}
    matched, groups = hc._evaluate(node, spans)
    if not matched:
        return
    is_chunk = seg_kind != "body"
    sentences = None if is_chunk else hc._sentence_ranges(segment)
    for group in groups:
        start = min(s for _, s, _ in group)
        end = max(e for _, _, e in group)
        legs = tuple(
            hc.LegSpan(leaf_id, s, e, segment.token_text(s, e))
            for leaf_id, s, e in group
        )
        if is_chunk:
            ctx = hc.HitContext(
                doc_id=doc_id,
                unit_kind="chunk",
                unit_text=segment.text,
                unit_start_tok=0,
                unit_end_tok=len(segment.starts),
                legs=legs,
                chunk_kind=seg_kind,
                chunk_index=seg_index,
            )
        else:
            assert sentences is not None
            covering = [
                (i, r) for i, r in enumerate(sentences) if r[0] < end and start < r[1]
            ]
            first, last = covering[0], covering[-1]
            unit_start, unit_end = first[1][0], last[1][1]
            ctx = hc.HitContext(
                doc_id=doc_id,
                unit_kind="sentence",
                unit_text=segment.token_text(unit_start, unit_end),
                unit_start_tok=unit_start,
                unit_end_tok=unit_end,
                legs=legs,
                sentence_index=first[0],
                sentence_count=last[0] - first[0] + 1,
            )
        yield hc._row(ctx)


def row_segments(row: dict) -> Iterator[tuple[str, int, str, str, str]]:
    """(doc_id, seg_index, seg_kind, text_raw, text_canon) per row."""
    doc_id = str(row["doc_id"])
    if "chunks" in row:
        for i, c in enumerate(row["chunks"]):
            raw = str(c["text"])
            yield (doc_id, i, str(c.get("kind", "text")), raw, hc.html_to_text(raw))
    else:
        raw = str(row["body"])
        yield (doc_id, 0, "body", raw, hc.html_to_text(raw))


class FireEngine(SpansCacheLeg, SqlEngagementLeg, FireWriteLeg):
    """One engine per corpus part: the segments import, the
    spans pass, and the per-record fires over them."""

    def __init__(
        self,
        parquet_path,
        workdir: Path,
        memory_limit: str,
        threads: int,
        spill_limit: str | None = None,
        disk_limit: str | None = None,
        spans_cache_limit: str | None = None,
    ):
        self.workdir = workdir
        self.memory_limit = memory_limit
        self.disk_limit = disk_limit
        self.sql_cache: HitCache | None = None
        self.sql_universe_n = 0
        self.con = open_db(
            workdir, memory_limit, threads, spill_limit, disk_limit=disk_limit
        )
        # The import's discipline: chunk sizing by bytes, no
        # ORDER BY at import (order is established at query
        # time), gc between chunks and parts, bounded batches.
        self.con.execute(
            "CREATE TABLE segments (doc_id VARCHAR, seg_index INTEGER, "
            "seg_kind VARCHAR, text_raw VARCHAR, text_canon VARCHAR)"
        )
        parts = part_files(parquet_path)
        if not parts:
            raise ValueError(f"no parquet parts at {parquet_path}")
        batch: dict[str, list] = {f.name: [] for f in SEGMENT_SCHEMA}
        batch_bytes = 0

        def flush():
            nonlocal batch_bytes
            if batch["doc_id"]:
                table = pa.Table.from_pydict(batch, schema=SEGMENT_SCHEMA)
                self.con.register("seg_batch", table)
                self.con.execute("INSERT INTO segments SELECT * FROM seg_batch")
                self.con.unregister("seg_batch")
                for v in batch.values():
                    v.clear()
                batch_bytes = 0

        for part in parts:
            part_sql = (
                "SELECT doc_id, seg_index, seg_kind, text_raw, "
                "text_canon FROM " + edgar_duckdb.sql_literal(str(part))
            )
            reader = stream_batches(self.con, part_sql, 512)
            for rb in reader:
                for doc_id, seg_index, seg_kind, raw, canon in zip(
                    rb.column("doc_id").to_pylist(),
                    rb.column("seg_index").to_pylist(),
                    rb.column("seg_kind").to_pylist(),
                    rb.column("text_raw").to_pylist(),
                    rb.column("text_canon").to_pylist(),
                    strict=True,
                ):
                    batch["doc_id"].append(doc_id)
                    batch["seg_index"].append(seg_index)
                    batch["seg_kind"].append(seg_kind)
                    batch["text_raw"].append(raw)
                    batch["text_canon"].append(canon)
                    batch_bytes += len(raw) + len(canon)
                    if batch_bytes >= (64 << 20) or len(batch["doc_id"]) >= 512:
                        flush()
                        gc.collect()
            flush()
            self.con.execute("CHECKPOINT")
            gc.collect()
        # scalar() drains the count's result entire: an
        # unfinished result blocks the connection's other work.
        n = scalar(self.con, "SELECT count(*) FROM segments")
        print(f"segments imported: {n}", flush=True)
        print(
            f"segments import: {len(parts)} part(s), Arrow-batch "
            "streamed, gc per chunk, no sort",
            flush=True,
        )
        self.con.execute(
            "CREATE TABLE spans (pat_key VARCHAR, leaf_id VARCHAR, "
            "doc_id VARCHAR, seg_index INTEGER, start_tok INTEGER, "
            "end_tok INTEGER)"
        )
        self.con.execute(
            "CREATE TABLE postings (record_id VARCHAR, "
            "posting_seq BIGINT, doc_id VARCHAR, "
            "unit_kind VARCHAR, chunk_kind VARCHAR, chunk_index INTEGER, "
            "sentence_index INTEGER, sentence_count INTEGER, "
            "unit_text VARCHAR, unit_start_tok INTEGER, "
            "unit_end_tok INTEGER)"
        )
        self.con.execute(
            "CREATE TABLE legs (record_id VARCHAR, posting_seq BIGINT, "
            "doc_id VARCHAR, "
            "chunk_index INTEGER, sentence_index INTEGER, "
            "unit_start_tok INTEGER, unit_end_tok INTEGER, "
            "leg_index INTEGER, leaf_id VARCHAR, start_tok INTEGER, "
            "end_tok INTEGER, text VARCHAR)"
        )
        # The spans cache's part half of the key, computed over the
        # imported segments (the same content the pass will read).
        self.part_digest = self._compute_part_digest()
        self.cache_home = self._spans_cache_home(parquet_path)
        if self.cache_home is not None and spans_cache_limit is not None:
            # The cross-generation census runs before this
            # part's spans pass adds its own generation:
            # orphaned generations are evicted by census.
            evicted = evict_spans_cache(
                self.cache_home, _limit_bytes(spans_cache_limit)
            )
            if evicted:
                print(
                    f"spans cache census: evicted {evicted} "
                    f"generation(s) over the spec's cache limit",
                    flush=True,
                )
        self.spans_leg: dict[str, Any] | None = None
        print(
            f"spans cache: part_digest {self.part_digest[:16]} "
            f"cache_home {self.cache_home}",
            flush=True,
        )
        checkpoint(self.con)

    def close(self) -> None:
        """Close both connections and remove the engine's
        scratch; the products are the Parquet faces written
        out, so a closed engine leaves no disk behind it."""
        if self.sql_cache is not None:
            self.sql_cache.close()
            self.sql_cache = None
        checkpoint(self.con)
        self.con.close()
        remove_scratch(self.workdir)

    def __enter__(self) -> FireEngine:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- the spans cache (hit-cache wiring) ---------------------------

    def spans_pass(self, union: dict[str, tuple[str, re.Pattern]]) -> None:
        """union: pat_key -> (leaf_id, compiled pattern). One
        streaming pass: standing shards load; the uncovered leaves
        compute and write their shards at the close."""
        leg_t0 = time.time()
        todo = dict(union)
        covered: dict[str, tuple[str, re.Pattern]] = {}
        loaded = 0
        load_s = 0.0
        if self.cache_home is not None:
            _mpath, manifest = self._cache_manifest()
            t = time.time()
            for key in list(todo):
                if self._shard_stands(key, manifest):
                    load_sql = (
                        "INSERT INTO spans SELECT * FROM "
                        + edgar_duckdb.sql_literal(str(self._shard_path(key)))
                    )
                    self.con.execute(load_sql)
                    covered[key] = todo.pop(key)
            if covered:
                loaded = scalar(self.con, "SELECT count(*) FROM spans")
            load_s = time.time() - t
        batch: dict[str, list] = {
            k: []
            for k in (
                "pat_key",
                "leaf_id",
                "doc_id",
                "seg_index",
                "start_tok",
                "end_tok",
            )
        }
        total = 0

        def flush():
            nonlocal total
            if batch["pat_key"]:
                table = pa.table(batch)
                self.con.register("span_batch", table)
                self.con.execute("INSERT INTO spans SELECT * FROM span_batch")
                self.con.unregister("span_batch")
                total += len(batch["pat_key"])
                for v in batch.values():
                    v.clear()

        compute_s = 0.0
        if todo:
            t = time.time()
            reader = stream_batches(
                self.con,
                "SELECT doc_id, seg_index, text_canon FROM segments "
                "ORDER BY doc_id, seg_index",
                256,
            )
            done = 0
            for rb in reader:
                for doc_id, seg_index, canon in zip(
                    rb.column("doc_id").to_pylist(),
                    rb.column("seg_index").to_pylist(),
                    rb.column("text_canon").to_pylist(),
                    strict=True,
                ):
                    segment = hc._segment(canon)
                    for pat_key, (leaf_id, pattern) in todo.items():
                        for s, e in hc._leaf_spans(segment, pattern):
                            batch["pat_key"].append(pat_key)
                            batch["leaf_id"].append(leaf_id)
                            batch["doc_id"].append(doc_id)
                            batch["seg_index"].append(seg_index)
                            batch["start_tok"].append(s)
                            batch["end_tok"].append(e)
                    done += 1
                    if len(batch["pat_key"]) >= 100_000:
                        flush()
                    if done % 20_000 == 0:
                        print(f"spans pass: {done} segments", flush=True)
            flush()
            compute_s = time.time() - t
        print(
            f"spans pass done: {total} spans computed, "
            f"{loaded} spans loaded from {len(covered)} shards",
            flush=True,
        )
        write_s = 0.0
        if self.cache_home is not None and todo:
            t = time.time()
            (self.cache_home / self.part_digest).mkdir(parents=True, exist_ok=True)
            written: dict[str, int] = {}
            for key in todo:
                written[key] = edgar_duckdb.copy_query_to_parquet(
                    self.con,
                    "SELECT pat_key, leaf_id, doc_id, seg_index, "
                    "start_tok, end_tok FROM spans WHERE pat_key = "
                    + edgar_duckdb.sql_literal(key),
                    self._shard_path(key),
                )
            mpath, standing = self._cache_manifest()
            standing.update(written)
            tmp = mpath.with_suffix(".json.tmp")
            payload = json.dumps(standing, indent=1)
            tmp.write_text(payload)
            os.replace(tmp, mpath)
            write_s = time.time() - t
        self.spans_leg = {
            "total_s": round(time.time() - leg_t0, 3),
            "load_s": round(load_s, 3),
            "compute_s": round(compute_s, 3),
            "shard_write_s": round(write_s, 3),
            "leaves_covered": len(covered),
            "leaves_computed": len(todo),
            "spans_loaded": loaded,
            "spans_computed": total,
            "part_digest": self.part_digest,
            "cache_home": str(self.cache_home),
        }
        print(f"spans leg: {json.dumps(self.spans_leg)}", flush=True)
        self._build_sql_store(union)
        checkpoint(self.con)

    def fire_record(
        self, record_id: str, expression: str, leaf_patterns: dict[str, str]
    ) -> int:
        node = famcache.parse(expression)
        patterns = {lid: re.compile(p) for lid, p in leaf_patterns.items()}
        missing = sorted(hc._leaf_ids(node) - patterns.keys())
        if missing:
            raise ValueError(f"no pattern for leaf(s): {missing}")
        keys = {lid: pat_key(lid, leaf_patterns[lid]) for lid in patterns}
        key_list = sorted(set(keys.values()))
        # The SQL engagement gates the record's streams: only
        # the admitted segments' spans and text stream into the
        # context assembly below (see _build_sql_store).
        admitted, sql_stats = self._sql_admitted(node)
        self.con.execute(
            "CREATE OR REPLACE TABLE admitted_segs (doc_id VARCHAR, seg_index INTEGER)"
        )
        if admitted:
            table = pa.table(
                {
                    "doc_id": [d for d, _s in sorted(admitted)],
                    "seg_index": [s for _d, s in sorted(admitted)],
                }
            )
            self.con.register("admitted_batch", table)
            self.con.execute("INSERT INTO admitted_segs SELECT * FROM admitted_batch")
            self.con.unregister("admitted_batch")
        print(
            f"{record_id}: sql engagement: "
            f"{json.dumps(sql_stats)}; admitted "
            f"{len(admitted)} of {self.sql_universe_n} segments",
            flush=True,
        )
        spans_reader = stream_batches(
            self.con,
            "SELECT s.pat_key, s.leaf_id, s.doc_id, s.seg_index, "
            "s.start_tok, s.end_tok FROM spans s "
            "JOIN admitted_segs a ON a.doc_id = s.doc_id "
            "AND a.seg_index = s.seg_index "
            "WHERE s.pat_key IN ("
            + ",".join(edgar_duckdb.sql_literal(k) for k in key_list)
            + ") "
            "ORDER BY s.doc_id, s.seg_index, s.leaf_id, s.start_tok",
            4096,
        )
        seg_reader = stream_batches(
            self.con,
            "SELECT g.doc_id, g.seg_index, g.seg_kind, "
            "g.text_canon FROM segments g "
            "JOIN admitted_segs a ON a.doc_id = g.doc_id "
            "AND a.seg_index = g.seg_index "
            "ORDER BY g.doc_id, g.seg_index",
            64,
        )
        seg_iter = _rows_of(seg_reader)
        cur_seg = next(seg_iter, None)

        pbatch: dict[str, list] = {f.name: [] for f in POSTING_SCHEMA}
        lbatch: dict[str, list] = {f.name: [] for f in LEG_SCHEMA}
        rows_written = 0
        # Per-epoch postings staging (the re-form's staging
        # member): postings land in epoch tables postings_e<k>,
        # each holding at most WRITE_EPOCH_TEXT_BYTES of text.
        epoch_tables: list[str] = []
        epoch_bytes = 0
        buf_bytes = 0

        def open_epoch() -> str:
            name = f"postings_e{len(epoch_tables)}"
            drop_sql = f"DROP TABLE IF EXISTS {name}"
            self.con.execute(drop_sql)
            create_sql = f"CREATE TABLE {name} AS SELECT * FROM postings WHERE 0"
            self.con.execute(create_sql)
            epoch_tables.append(name)
            return name

        def flush():
            nonlocal epoch_bytes, buf_bytes
            if pbatch["record_id"]:
                if not epoch_tables or (
                    epoch_bytes > 0 and epoch_bytes + buf_bytes > WRITE_EPOCH_TEXT_BYTES
                ):
                    cur_epoch = open_epoch()
                    epoch_bytes = 0
                else:
                    cur_epoch = epoch_tables[-1]
                t = pa.Table.from_pydict(pbatch, schema=POSTING_SCHEMA)
                self.con.register("post_batch", t)
                insert_sql = f"INSERT INTO {cur_epoch} SELECT * FROM post_batch"
                self.con.execute(insert_sql)
                self.con.unregister("post_batch")
                epoch_bytes += buf_bytes
                buf_bytes = 0
                for v in pbatch.values():
                    v.clear()
            if lbatch["record_id"]:
                t = pa.Table.from_pydict(lbatch, schema=LEG_SCHEMA)
                self.con.register("leg_batch", t)
                self.con.execute("INSERT INTO legs SELECT * FROM leg_batch")
                self.con.unregister("leg_batch")
                for v in lbatch.values():
                    v.clear()

        def emit(row: dict) -> None:
            nonlocal rows_written, buf_bytes
            pbatch["record_id"].append(record_id)
            pbatch["posting_seq"].append(rows_written)
            pbatch["doc_id"].append(row["doc_id"])
            pbatch["unit_kind"].append(row["unit_kind"])
            pbatch["chunk_kind"].append(row["chunk_kind"])
            pbatch["chunk_index"].append(
                -1 if row["chunk_index"] is None else row["chunk_index"]
            )
            pbatch["sentence_index"].append(
                -1 if row["sentence_index"] is None else row["sentence_index"]
            )
            pbatch["sentence_count"].append(
                -1 if row["sentence_count"] is None else row["sentence_count"]
            )
            pbatch["unit_text"].append(row["unit_text"])
            buf_bytes += len(row["unit_text"])
            pbatch["unit_start_tok"].append(row["unit_start_tok"])
            pbatch["unit_end_tok"].append(row["unit_end_tok"])
            for li, leg in enumerate(row["legs"]):
                lbatch["record_id"].append(record_id)
                lbatch["posting_seq"].append(rows_written)
                lbatch["doc_id"].append(row["doc_id"])
                lbatch["chunk_index"].append(pbatch["chunk_index"][-1])
                lbatch["sentence_index"].append(pbatch["sentence_index"][-1])
                lbatch["unit_start_tok"].append(row["unit_start_tok"])
                lbatch["unit_end_tok"].append(row["unit_end_tok"])
                lbatch["leg_index"].append(li)
                lbatch["leaf_id"].append(leg["leaf_id"])
                lbatch["start_tok"].append(leg["start_tok"])
                lbatch["end_tok"].append(leg["end_tok"])
                lbatch["text"].append(leg["text"])
            rows_written += 1
            if len(pbatch["record_id"]) >= 8192 or buf_bytes >= WRITE_EPOCH_TEXT_BYTES:
                flush()

        cur_key = None
        cur_spans: dict[str, list[tuple[int, int]]] = {}
        for rb in spans_reader:
            for _pk, leaf_id, doc_id, seg_index, s, e in zip(
                rb.column("pat_key").to_pylist(),
                rb.column("leaf_id").to_pylist(),
                rb.column("doc_id").to_pylist(),
                rb.column("seg_index").to_pylist(),
                rb.column("start_tok").to_pylist(),
                rb.column("end_tok").to_pylist(),
                strict=True,
            ):
                key = (doc_id, seg_index)
                if key != cur_key:
                    if cur_key is not None:
                        cur_seg = self._advance(seg_iter, cur_seg, cur_key)
                        for row in contexts_from_spans(
                            cur_key[0],
                            cur_key[1],
                            cur_seg[2],
                            cur_seg[3],
                            node,
                            cur_spans,
                            patterns,
                        ):
                            emit(row)
                    cur_key, cur_spans = key, {}
                cur_spans.setdefault(leaf_id, []).append((s, e))
        if cur_key is not None:
            cur_seg = self._advance(seg_iter, cur_seg, cur_key)
            for row in contexts_from_spans(
                cur_key[0],
                cur_key[1],
                cur_seg[2],
                cur_seg[3],
                node,
                cur_spans,
                patterns,
            ):
                emit(row)
        flush()
        self._stage_epochs = list(epoch_tables)
        print(f"{record_id}: {rows_written} postings", flush=True)
        return rows_written

    @staticmethod
    def _advance(seg_iter, cur_seg, key):
        while cur_seg is not None and (cur_seg[0], cur_seg[1]) < key:
            cur_seg = next(seg_iter, None)
        if cur_seg is None or (cur_seg[0], cur_seg[1]) != key:
            raise AssertionError(f"segment not found for {key}")
        return cur_seg

    # -- frame + counts ------------------------------------------------
    def load_frame(self, rows: list[tuple[str, str, Any]]) -> None:
        """rows: (doc_id, era, ir_state or None)."""
        self.con.execute(
            "CREATE TABLE frame (doc_id VARCHAR, era VARCHAR, ir_state VARCHAR)"
        )
        batch = {"doc_id": [], "era": [], "ir_state": []}
        for doc_id, era, state in rows:
            batch["doc_id"].append(doc_id)
            batch["era"].append(era)
            batch["ir_state"].append(state)
            if len(batch["doc_id"]) >= 8192:
                self._insert_frame(batch)
        self._insert_frame(batch)

    def _insert_frame(self, batch: dict) -> None:
        if batch["doc_id"]:
            t = pa.table(batch)
            self.con.register("frame_batch", t)
            self.con.execute("INSERT INTO frame SELECT * FROM frame_batch")
            self.con.unregister("frame_batch")
            for v in batch.values():
                v.clear()


def _rows_of(reader) -> Iterator[tuple]:
    for rb in reader:
        cols = [rb.column(i).to_pylist() for i in range(rb.num_columns)]
        yield from zip(*cols, strict=True)


def _smoke_one(rec: dict) -> dict:
    specs = [s for s in rec.get("specimens") or [] if s.get("body")]
    bodies = [(f"specimen-{i}", s["body"]) for i, s in enumerate(specs)]
    ctx = hc.hit_contexts(rec["expression"], rec["leaf_patterns"], bodies)
    return {
        "record": record_key(rec),
        "contexts": len(ctx),
        "docs_hit": len({c.doc_id for c in ctx}),
        "specimen_bodies": len(bodies),
    }


def smoke(records: list[dict], only_first: bool = True) -> list[dict]:
    """The standing smoke form: records over their own
    specimen bodies, through the harness itself
    (hit_contexts)."""
    chosen = records[:1] if only_first else records
    return [_smoke_one(rec) for rec in chosen]
