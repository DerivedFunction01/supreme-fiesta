"""Fire-engine primitives: the output schemas, the RSS
watchdog, the DuckDB opener and the streamed-read helpers
every fire leg shares."""

from __future__ import annotations

import glob
import hashlib
import os
import re
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow as pa
from edgar_sec.infra.storage import duckdb as edgar_duckdb

SEGMENT_SCHEMA = pa.schema(
    [
        ("doc_id", pa.string()),
        ("seg_index", pa.int32()),
        ("seg_kind", pa.string()),
        ("text_raw", pa.string()),
        ("text_canon", pa.string()),
    ]
)

POSTING_SCHEMA = pa.schema(
    [
        ("record_id", pa.string()),
        ("posting_seq", pa.int64()),
        ("doc_id", pa.string()),
        ("unit_kind", pa.string()),
        ("chunk_kind", pa.string()),
        ("chunk_index", pa.int32()),
        ("sentence_index", pa.int32()),
        ("sentence_count", pa.int32()),
        ("unit_text", pa.string()),
        ("unit_start_tok", pa.int32()),
        ("unit_end_tok", pa.int32()),
    ]
)

LEG_SCHEMA = pa.schema(
    [
        ("record_id", pa.string()),
        ("posting_seq", pa.int64()),
        ("doc_id", pa.string()),
        ("chunk_index", pa.int32()),
        ("sentence_index", pa.int32()),
        ("unit_start_tok", pa.int32()),
        ("unit_end_tok", pa.int32()),
        ("leg_index", pa.int32()),
        ("leaf_id", pa.string()),
        ("start_tok", pa.int32()),
        ("end_tok", pa.int32()),
        ("text", pa.string()),
    ]
)

# The postings/legs output selects, defined once: the monolithic
# write (write_postings) and the chunked delta write
# (_write_face_chunked) issue the identical column lists, so the


class RssWatchdog:
    """Abort the process if its RSS crosses the stated bound."""

    def __init__(self, bound_bytes: int):
        self.bound = bound_bytes
        self.stop = False
        self.peak = 0

    def _rss(self) -> int:
        with open("/proc/self/status", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
        return 0

    def run(self) -> None:
        while not self.stop:
            rss = self._rss()
            self.peak = max(self.peak, rss)
            if rss > self.bound:
                print(f"RSS BOUND EXCEEDED: {rss} > {self.bound}", flush=True)
                os._exit(3)
            time.sleep(2.0)

    def start(self) -> None:
        threading.Thread(target=self.run, daemon=True).start()


# The engine's disk discipline: its database, WAL and spill
# are per-part scratch, never a product — the products are the
# Parquet faces written out of it. Scratch left standing is a
# dead run's residue, and an unbounded spill or an
# uncheckpointed WAL converts one part's churn into a venue's
# disk exhaustion, so the scratch is bounded while it lives
# and removed when its engine closes.
TEMP_DIRECTORY_SIZE_FACTOR = 8

_LIMIT_UNITS = {
    "b": 1,
    "kb": 1000,
    "mb": 1000**2,
    "gb": 1000**3,
    "tb": 1000**4,
    "kib": 1 << 10,
    "mib": 1 << 20,
    "gib": 1 << 30,
    "tib": 1 << 40,
}


def _limit_bytes(memory_limit: str) -> int:
    text = str(memory_limit).strip().lower().replace(" ", "")
    for unit in sorted(_LIMIT_UNITS, key=len, reverse=True):
        if text.endswith(unit):
            return int(float(text[: -len(unit)]) * _LIMIT_UNITS[unit])
    return int(float(text))


def scratch_paths(workdir: Path) -> list[Path]:
    """Every file and directory the engine creates inside its
    workdir: the fire database and its WAL, the SQL store and
    its WAL, and both temp directories."""
    return [
        workdir / "fire.db",
        workdir / "fire.db.wal",
        workdir / "hitcache-sql.db",
        workdir / "hitcache-sql.db.wal",
        workdir / "ducktmp",
        workdir / "sqltmp",
    ]


def remove_scratch(workdir: Path) -> None:
    """Remove the engine's scratch from a workdir, standing or
    live-closed; anything else in the workdir is not the
    engine's and is left alone."""
    import shutil

    for path in scratch_paths(workdir):
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        elif path.exists():
            path.unlink()


def checkpoint(con) -> None:
    """Fold the WAL into the database file and truncate it.
    DuckDB's autocheckpoint cannot run while a leg holds the
    connection's churn open, so the legs checkpoint explicitly
    at their boundaries; a checkpoint that cannot run (a
    result still open) is skipped, never fatal — the next
    boundary retries it."""
    try:
        con.execute("FORCE CHECKPOINT")
    except Exception:
        pass


def open_db(workdir: Path, memory_limit: str, threads: int):
    workdir.mkdir(parents=True, exist_ok=True)
    # A fire database standing in the workdir is a previous,
    # dead engine's residue: this engine never resumes one, so
    # it is removed, not adopted — residue adopted is how a
    # killed run's WAL and spill enter the next run's disk face.
    remove_scratch(workdir)
    con = edgar_duckdb.connect(
        database=str(workdir / "fire.db"),
        threads=threads,
        memory_limit=memory_limit,
        temp_directory=str(workdir / "ducktmp"),
    )
    # Spill is the memory limit's overflow, not a second,
    # disk-sized memory: bound the temp directory at a fixed
    # multiple of the limit the fire was priced under, so a
    # sort that would spill without bound fails its own part
    # instead of filling the venue.
    spill_cap = TEMP_DIRECTORY_SIZE_FACTOR * _limit_bytes(memory_limit)
    con.execute(f"SET max_temp_directory_size = '{spill_cap}B'")
    return con


def stream_batches(con, sql: str, batch_size: int):
    """Stream a query's record batches from a dedicated cursor, so
    the main connection stays free for inserts (DuckDB blocks other
    work on a connection with an unfinished result)."""
    cur = con.cursor()
    try:
        yield from cur.sql(sql).to_arrow_reader(batch_size)
    finally:
        cur.close()


# ---------------------------------------------------------------------
# Corpus conversion: bodies.jsonl (the plant of record) -> Parquet.


def part_files(parquet_path) -> list[Path]:
    """Resolve a corpus face — a single Parquet file, a glob over
    part files, a directory of parts, or a list of files — to the
    ordered part files the import streams, one at a time."""
    if isinstance(parquet_path, (list, tuple)):
        return [Path(p) for p in parquet_path]
    text = str(parquet_path)
    if any(c in text for c in "*?["):
        return [Path(p) for p in sorted(glob.glob(text))]
    path = Path(text)
    if path.is_dir():
        return sorted(path.glob("*.parquet"))
    return [path]


def scalar(con, sql: str, params: tuple = ()) -> Any:
    """One scalar from a query, its result drained in bounded
    batches: an unfinished result blocks the connection's
    other work, so the read always runs to exhaustion."""
    result = con.execute(sql, list(params)) if params else con.execute(sql)
    value = None
    seen = False
    while batch := result.fetchmany(1024):
        for row in batch:
            if not seen:
                value, seen = row[0], True
    return value


def query_rows(con, sql: str, params: tuple = ()) -> Iterator[tuple]:
    """A query's rows, streamed in bounded batches off the
    connection's own result; the result is never read whole."""
    result = con.execute(sql, list(params)) if params else con.execute(sql)
    while batch := result.fetchmany(4096):
        yield from batch


_SLUG_FOLD = re.compile(r"[^A-Za-z0-9._-]")


def delta_slug(record_id: str) -> str:
    """Filename face of a record id: every character outside
    [A-Za-z0-9._-] folds to '_'; the driver writes a record's
    deltas under it and the aggregation rebuilds the paths."""
    return _SLUG_FOLD.sub("_", record_id)


def pat_key(leaf_id: str, pattern: str) -> str:
    return leaf_id + ":" + hashlib.sha256(pattern.encode("utf-8")).hexdigest()[:16]


def record_key(rec: dict) -> str:
    k = rec["form_id"]
    if rec.get("variant"):
        k += "::" + rec["variant"]
    if rec.get("branch"):
        k += "--" + rec["branch"]
    return k
