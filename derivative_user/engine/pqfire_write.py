"""The output leg: counts, totals, and the postings/legs
writes — the monolithic form and the per-record delta form
the write-shape re-form shapes (batched, epoch-staged)."""

from __future__ import annotations

import gc
import os
import shutil
from pathlib import Path

from edgar_sec.infra.storage import duckdb as edgar_duckdb

from derivative_user.engine.pqfire_base import (
    LEG_SCHEMA,
    POSTING_SCHEMA,
    checkpoint,
    query_rows,
    scalar,
)

# The postings/legs output selects, defined once: the monolithic
# write and the delta write issue identical column lists, so the
# two forms' landed faces carry the same schema by construction.
_POSTINGS_SELECT = (
    "record_id, posting_seq, doc_id, unit_kind, chunk_kind, "
    "nullif(chunk_index, -1) AS chunk_index, "
    "nullif(sentence_index, -1) AS sentence_index, "
    "nullif(sentence_count, -1) AS sentence_count, unit_text, "
    "unit_start_tok, unit_end_tok"
)
_LEGS_SELECT = (
    "record_id, posting_seq, doc_id, "
    "nullif(chunk_index, -1) AS chunk_index, "
    "nullif(sentence_index, -1) AS sentence_index, "
    "unit_start_tok, unit_end_tok, leg_index, leaf_id, "
    "start_tok, end_tok, text"
)

# The delta write chunks one record's staged rows into
# posting_seq windows before any COPY: a window is capped in
# rows and in text bytes, never below one row.
WRITE_CHUNK_ROWS = 128_000
WRITE_CHUNK_TEXT_BYTES = 256 << 20

# The re-form's bounds: a write batch carries at most
# WRITE_BATCH_ROWS rows and WRITE_BATCH_TEXT_BYTES of text;
# staged postings rotate epochs at WRITE_EPOCH_TEXT_BYTES.
WRITE_BATCH_ROWS = 32_768
WRITE_BATCH_TEXT_BYTES = 32 << 20
WRITE_EPOCH_TEXT_BYTES = 64 << 20


class FireWriteLeg:
    """The engine's output writes, mixed into the fire
    engine."""

    def write_counts(
        self, out_path: Path, record_ids: list[str] | None = None, active: bool = True
    ) -> None:
        where = ""
        if record_ids is not None:
            where = (
                " WHERE p.record_id IN ("
                + ",".join(edgar_duckdb.sql_literal(r) for r in record_ids)
                + ")"
            )
        cols = (
            "p.record_id AS record_id, f.era AS era, "
            "count(*) AS hits, count(DISTINCT p.doc_id) AS docs_hit"
        )
        if active:
            cols += (
                ", count(*) FILTER (f.ir_state = 'ACTIVE_YE') "
                "AS active_hits, "
                "count(DISTINCT CASE WHEN f.ir_state = 'ACTIVE_YE' "
                "THEN p.doc_id END) AS active_docs_hit"
            )
        edgar_duckdb.copy_query_to_parquet(
            self.con,
            f"SELECT {cols} FROM {self._postings_source()} p "
            f"JOIN frame f "
            f"ON f.doc_id = p.doc_id{where} "
            f"GROUP BY p.record_id, f.era "
            f"ORDER BY p.record_id, f.era",
            out_path,
        )

    def record_totals(self, record_ids: list[str] | None = None) -> dict:
        where = ""
        if record_ids is not None:
            where = (
                " WHERE record_id IN ("
                + ",".join(edgar_duckdb.sql_literal(r) for r in record_ids)
                + ")"
            )
        totals_sql = (
            "SELECT record_id, count(*), count(DISTINCT doc_id) "
            f"FROM {self._postings_source()}{where} GROUP BY record_id"
        )
        return {
            r[0]: {"hits": r[1], "docs_hit": r[2]}
            for r in query_rows(self.con, totals_sql)
        }

    # -- outputs ------------------------------------------------------
    def write_postings(
        self, out_dir: Path, stem: str = "postings", record_ids: list[str] | None = None
    ) -> None:
        where = ""
        if record_ids is not None:
            where = (
                " WHERE record_id IN ("
                + ",".join(edgar_duckdb.sql_literal(r) for r in record_ids)
                + ")"
            )
        edgar_duckdb.copy_query_to_parquet(
            self.con,
            f"SELECT {_POSTINGS_SELECT} FROM postings"
            + where
            + " ORDER BY record_id, posting_seq",
            out_dir / f"{stem}.parquet",
        )
        edgar_duckdb.copy_query_to_parquet(
            self.con,
            f"SELECT {_LEGS_SELECT} FROM legs"
            + where
            + " ORDER BY record_id, posting_seq, leg_index",
            out_dir / f"{stem}-legs.parquet",
        )

    def _postings_source(self) -> str:
        """The staged postings face for the counts and totals reads:
        the union of the record's epoch tables in staging order
        while a record stands staged; else the base table."""
        epochs = getattr(self, "_stage_epochs", None)
        if epochs:
            return "(" + " UNION ALL ".join(f"SELECT * FROM {t}" for t in epochs) + ")"
        return "postings"

    def _seq_windows(
        self,
        table: str,
        where: str,
        text_col: str,
        max_rows: int,
        max_text_bytes: int,
    ) -> list[tuple[int, int]]:
        """Posting-seq ranges over one record's staged rows: at
        most max_rows rows and max_text_bytes of the text column
        each, halved by seq midpoint while the text bound binds."""

        def gen():
            bounds_sql = (
                f"SELECT min(posting_seq), max(posting_seq) FROM {table}{where}"
            )
            lo, hi = next(query_rows(self.con, bounds_sql))
            if lo is None:
                return
            start = lo
            while start is not None and start <= hi:
                end_sql = (
                    "SELECT max(posting_seq) FROM ("
                    f"SELECT posting_seq FROM {table}{where}"
                    " AND posting_seq >= ? ORDER BY posting_seq"
                    " LIMIT ?) _w"
                )
                end = scalar(self.con, end_sql, (start, max_rows))
                while end > start:
                    bytes_sql = (
                        f"SELECT coalesce(sum(length({text_col})), 0)"
                        f" FROM {table}{where}"
                        " AND posting_seq BETWEEN ? AND ?"
                    )
                    nbytes = scalar(self.con, bytes_sql, (start, end))
                    if nbytes <= max_text_bytes:
                        break
                    end = (start + end) // 2
                yield (start, end)
                next_sql = (
                    f"SELECT min(posting_seq) FROM {table}{where} AND posting_seq > ?"
                )
                start = scalar(self.con, next_sql, (end,))

        return list(gen())

    def _write_face_batched(
        self,
        sources: list[str],
        select_cols: str,
        key_cols: tuple[str, ...],
        text_col: str,
        record_id: str,
        out_path: Path,
        schema,
    ) -> None:
        """One face of one record's delta, written in bounded posting_seq batches
        per source table: no ORDER BY in any COPY, order established in pyarrow
        on the narrow keys, streamed under the declared schema, chunks cast to it."""
        import pyarrow.parquet as _pq

        where = f" WHERE record_id = {edgar_duckdb.sql_literal(record_id)}"
        batches = [
            (src, a, b)
            for src in sources
            for a, b in self._seq_windows(
                src, where, text_col, WRITE_BATCH_ROWS, WRITE_BATCH_TEXT_BYTES
            )
        ]
        if not batches:
            edgar_duckdb.copy_query_to_parquet(
                self.con,
                f"SELECT {select_cols} FROM {sources[0]}{where}",
                out_path,
            )
            return
        tmp = out_path.parent / f".{out_path.name}.chunks"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        stage = out_path.parent / f".{out_path.name}.stage"
        try:
            writer = None
            prev_last = None
            for i, (src, a, b) in enumerate(batches):
                p = tmp / f"chunk-{i:04d}.parquet"
                edgar_duckdb.copy_query_to_parquet(
                    self.con,
                    f"SELECT {select_cols} FROM {src}{where}"
                    f" AND posting_seq BETWEEN {a} AND {b}",
                    p,
                )
                with _pq.ParquetFile(p) as pf:
                    chunk = pf.read()
                chunk = chunk.sort_by([(c, "ascending") for c in key_cols])
                chunk = chunk.cast(schema)
                keys = list(
                    zip(
                        *(chunk.column(c).to_pylist() for c in key_cols),
                        strict=True,
                    )
                )
                if prev_last is not None and keys and not prev_last < keys[0]:
                    raise AssertionError(
                        f"batch order break at {out_path.name} "
                        f"batch {i}: {prev_last} !< {keys[0]}"
                    )
                if keys:
                    prev_last = keys[-1]
                if writer is None:
                    writer = _pq.ParquetWriter(str(stage), schema, compression="zstd")
                writer.write_table(chunk)
                p.unlink()
                del chunk, keys
                gc.collect()
            if writer is not None:
                writer.close()
            os.replace(stage, out_path)
        finally:
            if stage.exists():
                stage.unlink()
            shutil.rmtree(tmp, ignore_errors=True)

    def write_postings_delta(self, out_dir: Path, stem: str, record_id: str) -> None:
        """Delta form of the postings write: one record's postings
        and legs land as its delta face under `stem`; the record's
        epoch tables then drop and its legs rows leave the table."""
        epochs = getattr(self, "_stage_epochs", None)
        self._write_face_batched(
            epochs if epochs else ["postings"],
            _POSTINGS_SELECT,
            ("posting_seq",),
            "unit_text",
            record_id,
            out_dir / f"{stem}.parquet",
            POSTING_SCHEMA,
        )
        self._write_face_batched(
            ["legs"],
            _LEGS_SELECT,
            ("posting_seq", "leg_index"),
            "text",
            record_id,
            out_dir / f"{stem}-legs.parquet",
            LEG_SCHEMA,
        )
        lit = edgar_duckdb.sql_literal(record_id)
        if epochs:
            for t in epochs:
                drop_sql = f"DROP TABLE {t}"
                self.con.execute(drop_sql)
            self._stage_epochs = []
        else:
            delete_postings = f"DELETE FROM postings WHERE record_id = {lit}"
            self.con.execute(delete_postings)
        delete_legs = f"DELETE FROM legs WHERE record_id = {lit}"
        self.con.execute(delete_legs)
        # The record's rows have left the tables: fold the
        # churn now, while the part is still running, so the
        # WAL and the deleted pages are reclaimed per record
        # instead of accumulating to the part's clean close —
        # a part whose close never comes (a kill, a watchdog
        # exit) otherwise leaves its whole churn standing.
        checkpoint(self.con)
