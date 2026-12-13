"""Validation bakeoff for the adopted DAG store contract.
This standing instrument builds one specimen set in three forms:
the DAG store, a zstd sqlite baseline, a DuckDB baseline. It scores
each on size, peak memory per fetch and chunked stream, and latency.
"""

from __future__ import annotations

import sqlite3
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import pyarrow as pa

from derivative_user.infra.stores.build import build_node
from derivative_user.infra.stores.catalog import Catalog
from derivative_user.infra.stores.publish import publish_node
from derivative_user.infra.stores.relations import RelationSpec

BODY_SCHEMA = pa.schema([("key", pa.string()), ("body", pa.string())])
BODY_SPEC = RelationSpec(
    name="bodies", key_column="key", schema=BODY_SCHEMA, max_rows_per_part=8
)

T = TypeVar("T")


def _measure[T](fn: Callable[[], T]) -> tuple[T, float, int]:
    tracemalloc.start()
    started = time.perf_counter()
    result = fn()
    latency_ms = (time.perf_counter() - started) * 1000.0
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, latency_ms, peak


def _dir_bytes(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def _dag_form(base: Path, specimens: list[tuple[str, str]], fetch_key: str) -> dict:
    root = base / "dag"
    table = pa.Table.from_pylist(
        [{"key": k, "body": b} for k, b in specimens], schema=BODY_SCHEMA
    )
    manifest, staged = build_node(
        root, relations={"bodies": table}, specs={"bodies": BODY_SPEC}
    )
    publish_node(root, manifest, staged)
    catalog = Catalog(root, specs={"bodies": BODY_SPEC})
    row, latency, peak = _measure(lambda: catalog.fetch("bodies", fetch_key))

    def _stream() -> int:
        return sum(
            chunk.num_rows for chunk in catalog.iter_chunks("bodies", chunk_rows=4)
        )

    streamed, _lat, stream_peak = _measure(_stream)
    return {
        "disk_bytes": _dir_bytes(root),
        "fetch_latency_ms": round(latency, 3),
        "fetch_peak_bytes": peak,
        "stream_peak_bytes": stream_peak,
        "fetch_ok": row is not None and row["key"] == fetch_key,
        "streamed_rows": streamed,
    }


def _sqlite_form(base: Path, specimens: list[tuple[str, str]], fetch_key: str) -> dict:
    import zstandard

    path = base / "baseline.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE bodies (key TEXT PRIMARY KEY, body BLOB)")
    compressor = zstandard.ZstdCompressor(level=3)
    con.executemany(
        "INSERT INTO bodies VALUES (?, ?)",
        [(k, compressor.compress(b.encode())) for k, b in specimens],
    )
    con.commit()

    def _fetch() -> str:
        blob = con.execute(
            "SELECT body FROM bodies WHERE key = ?", (fetch_key,)
        ).fetchone()[0]
        return zstandard.ZstdDecompressor().decompress(blob).decode()

    body, latency, peak = _measure(_fetch)

    def _stream() -> int:
        cursor = con.execute("SELECT body FROM bodies")
        total = 0
        while rows := cursor.fetchmany(4):
            total += len(rows)
        return total

    streamed, _lat, stream_peak = _measure(_stream)
    con.close()
    return {
        "disk_bytes": path.stat().st_size,
        "fetch_latency_ms": round(latency, 3),
        "fetch_peak_bytes": peak,
        "stream_peak_bytes": stream_peak,
        "fetch_ok": body.startswith("body-of-"),
        "streamed_rows": streamed,
    }


def _duckdb_form(
    base: Path, specimens: list[tuple[str, str]], fetch_key: str, disk_limit: str
) -> dict:
    import duckdb

    from derivative_user.engine.diskterm import apply_temp_cap

    path = base / "baseline-duck.db"
    con = duckdb.connect(str(path))
    apply_temp_cap(con, disk_limit)
    con.execute("CREATE TABLE bodies (key VARCHAR, body VARCHAR)")
    con.executemany("INSERT INTO bodies VALUES (?, ?)", [(k, b) for k, b in specimens])

    def _fetch() -> str:
        return con.execute(
            "SELECT body FROM bodies WHERE key = ?", [fetch_key]
        ).fetchone()[0]

    body, latency, peak = _measure(_fetch)

    def _stream() -> int:
        cursor = con.execute("SELECT body FROM bodies")
        total = 0
        while rows := cursor.fetchmany(4):
            total += len(rows)
        return total

    streamed, _lat, stream_peak = _measure(_stream)
    con.close()
    return {
        "disk_bytes": path.stat().st_size,
        "fetch_latency_ms": round(latency, 3),
        "fetch_peak_bytes": peak,
        "stream_peak_bytes": stream_peak,
        "fetch_ok": body.startswith("body-of-"),
        "streamed_rows": streamed,
    }


def run_bakeoff(
    base: Path, *, specimens: int = 24, body_chars: int = 8000, disk_limit: str
) -> dict:
    """Build all three forms over one specimen set and measure
    them. The job's disk term is required: the DuckDB baseline's
    connection takes its temp cap from it."""
    base.mkdir(parents=True, exist_ok=True)
    data = [
        (f"specimen-{i:04d}", f"body-of-{i:04d}-" + "x" * body_chars)
        for i in range(specimens)
    ]
    fetch_key = data[-1][0]
    return {
        "specimens": specimens,
        "dag": _dag_form(base, data, fetch_key),
        "zstd-sqlite": _sqlite_form(base, data, fetch_key),
        "duckdb": _duckdb_form(base, data, fetch_key, disk_limit),
    }
