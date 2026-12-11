"""The output leg: counts, totals, and the postings/legs
writes — the monolithic form and the per-record delta form
whose windowed COPYs the write-shape cure shapes."""

from __future__ import annotations

import shutil
from pathlib import Path

from edgar_sec.infra.storage import duckdb as edgar_duckdb

from derivative_user.engine.pqfire_base import query_rows, scalar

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
            f"SELECT {cols} FROM postings p JOIN frame f "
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
            f"FROM postings{where} GROUP BY record_id"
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

    def _seq_windows(
        self, table: str, where: str, text_col: str
    ) -> list[tuple[int, int]]:
        """Posting-seq windows over one record's staged rows:
        at most WRITE_CHUNK_ROWS rows each, halved by seq midpoint
        while the text column exceeds WRITE_CHUNK_TEXT_BYTES."""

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
                end = scalar(self.con, end_sql, (start, WRITE_CHUNK_ROWS))
                while end > start:
                    bytes_sql = (
                        f"SELECT coalesce(sum(length({text_col})), 0)"
                        f" FROM {table}{where}"
                        " AND posting_seq BETWEEN ? AND ?"
                    )
                    nbytes = scalar(self.con, bytes_sql, (start, end))
                    if nbytes <= WRITE_CHUNK_TEXT_BYTES:
                        break
                    end = (start + end) // 2
                yield (start, end)
                next_sql = (
                    f"SELECT min(posting_seq) FROM {table}{where} AND posting_seq > ?"
                )
                start = scalar(self.con, next_sql, (end,))

        return list(gen())

    def _write_face_chunked(
        self,
        table: str,
        select_cols: str,
        order_tail: str,
        key_cols: str,
        text_col: str,
        record_id: str,
        out_path: Path,
    ) -> None:
        """One face of one record's delta, written in posting_seq windows:
        each window's COPY carries only its window's rows, sorted on the
        face's narrow keys; chunk files land first, then stream together."""
        import pyarrow.parquet as _pq

        where = f" WHERE record_id = {edgar_duckdb.sql_literal(record_id)}"
        windows = self._seq_windows(table, where, text_col)
        if len(windows) <= 1:
            w = where
            if windows:
                a, b = windows[0]
                w += f" AND posting_seq BETWEEN {a} AND {b}"
            edgar_duckdb.copy_query_to_parquet(
                self.con,
                f"SELECT {select_cols} FROM {table}{w} ORDER BY {order_tail}",
                out_path,
            )
            return
        tmp = out_path.parent / f".{out_path.name}.chunks"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        paths = [tmp / f"chunk-{i:04d}.parquet" for i in range(len(windows))]
        try:
            prev_last = None
            for i, (a, b) in enumerate(windows):
                p = paths[i]
                edgar_duckdb.copy_query_to_parquet(
                    self.con,
                    f"SELECT {select_cols} FROM {table}{where}"
                    f" AND posting_seq BETWEEN {a} AND {b}"
                    f" ORDER BY {order_tail}",
                    p,
                )
                keys_sql = f"SELECT {key_cols} FROM " + edgar_duckdb.sql_literal(str(p))
                keys = [tuple(r) for r in query_rows(self.con, keys_sql)]
                if prev_last is not None and keys and not prev_last < keys[0]:
                    raise AssertionError(
                        f"chunk order break at {out_path.name} "
                        f"window {i}: {prev_last} !< {keys[0]}"
                    )
                if keys:
                    prev_last = keys[-1]
            writer = None
            try:
                for p in paths:
                    with _pq.ParquetFile(p) as pf:
                        if writer is None:
                            writer = _pq.ParquetWriter(
                                out_path, pf.schema_arrow, compression="zstd"
                            )
                        for batch in pf.iter_batches(batch_size=WRITE_CHUNK_ROWS):
                            writer.write_batch(batch)
            finally:
                if writer is not None:
                    writer.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def write_postings_delta(self, out_dir: Path, stem: str, record_id: str) -> None:
        """Delta form of the postings write: one record's postings
        and legs land as its delta face under `stem`, and the
        record's rows then leave the engine's tables."""
        self._write_face_chunked(
            "postings",
            _POSTINGS_SELECT,
            "record_id, posting_seq",
            "posting_seq",
            "unit_text",
            record_id,
            out_dir / f"{stem}.parquet",
        )
        self._write_face_chunked(
            "legs",
            _LEGS_SELECT,
            "record_id, posting_seq, leg_index",
            "posting_seq, leg_index",
            "text",
            record_id,
            out_dir / f"{stem}-legs.parquet",
        )
        lit = edgar_duckdb.sql_literal(record_id)
        delete_postings = f"DELETE FROM postings WHERE record_id = {lit}"
        delete_legs = f"DELETE FROM legs WHERE record_id = {lit}"
        self.con.execute(delete_postings)
        self.con.execute(delete_legs)
