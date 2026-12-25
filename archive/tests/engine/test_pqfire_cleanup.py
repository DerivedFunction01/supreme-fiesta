"""The fire engine's disk discipline: scratch bounded while
the engine lives, removed when it closes. Synthetic only.
"""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from derivative_user.engine.pqfire import FireEngine
from derivative_user.engine.pqfire_base import (
    _limit_bytes,
    open_db,
    remove_scratch,
    scratch_paths,
)


def _part(path: Path) -> Path:
    table = pa.table(
        {
            "doc_id": ["doc-1", "doc-1"],
            "seg_index": [0, 1],
            "seg_kind": ["body", "body"],
            "text_raw": ["alpha beta", "gamma delta"],
            "text_canon": ["alpha beta", "gamma delta"],
        }
    )
    pq.write_table(table, path)
    return path


def test_limit_bytes_parses_duckdb_forms():
    assert _limit_bytes("2GiB") == 2 * (1 << 30)
    assert _limit_bytes("512MB") == 512 * 1000**2
    assert _limit_bytes("1024") == 1024


def test_open_db_removes_a_dead_engines_scratch(tmp_path):
    workdir = tmp_path / "work"
    (workdir / "ducktmp").mkdir(parents=True)
    (workdir / "sqltmp").mkdir()
    (workdir / "fire.db").write_bytes(b"stale")
    (workdir / "fire.db.wal").write_bytes(b"stale" * 100)
    (workdir / "hitcache-sql.db").write_bytes(b"stale")
    (workdir / "ducktmp" / "spill.tmp").write_bytes(b"stale")
    (workdir / "keep.txt").write_text("not the engine's")

    con = open_db(workdir, "64MB", 1, disk_limit="4GiB")
    try:
        assert not (workdir / "ducktmp" / "spill.tmp").exists()
        assert not (workdir / "hitcache-sql.db").exists()
        assert (workdir / "keep.txt").read_text() == "not the engine's"
        # The standing fire.db is the fresh engine's, not the
        # stale bytes adopted.
        assert con.execute("SELECT count(*) FROM duckdb_tables()").fetchone()[0] >= 0
    finally:
        con.close()


def test_open_db_bounds_the_temp_directory(tmp_path):
    con = open_db(tmp_path / "work", "64MB", 1, disk_limit="4GiB")
    try:
        value = con.execute(
            "SELECT value FROM duckdb_settings() WHERE name = 'max_temp_directory_size'"
        ).fetchone()[0]
        # 8 x 64MB, not the unbounded 90%-of-disk default.
        assert "90%" not in value
    finally:
        con.close()


def test_open_db_honours_a_spec_spill_limit(tmp_path):
    con = open_db(tmp_path / "work", "64MB", 1, spill_limit="2GiB", disk_limit="4GiB")
    try:
        value = con.execute(
            "SELECT value FROM duckdb_settings() WHERE name = 'max_temp_directory_size'"
        ).fetchone()[0]
        # The spec's own disk term, not the 8x coupling
        # (8 x 64MB renders in MiB).
        assert _limit_bytes(value) == 2 * (1 << 30)
    finally:
        con.close()
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work2",
        "64MB",
        1,
        spill_limit="2GiB",
        disk_limit="4GiB",
    )
    try:
        value = engine.con.execute(
            "SELECT value FROM duckdb_settings() WHERE name = 'max_temp_directory_size'"
        ).fetchone()[0]
        assert _limit_bytes(value) == 2 * (1 << 30)
    finally:
        engine.close()


def test_engine_close_removes_its_scratch(tmp_path):
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work",
        "64MB",
        1,
        disk_limit="4GiB",
    )
    assert (tmp_path / "work" / "fire.db").exists()
    engine.close()
    for path in scratch_paths(tmp_path / "work"):
        assert not path.exists(), path
    # A fresh engine over the same workdir starts clean.
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work",
        "64MB",
        1,
        disk_limit="4GiB",
    )
    engine.close()


def test_remove_scratch_leaves_other_files(tmp_path):
    (tmp_path / "fire.db").write_bytes(b"x")
    (tmp_path / "other.txt").write_text("y")
    remove_scratch(tmp_path)
    assert not (tmp_path / "fire.db").exists()
    assert (tmp_path / "other.txt").exists()


def test_delta_write_reclaims_the_records_rows(tmp_path):
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work",
        "64MB",
        1,
        disk_limit="4GiB",
    )
    try:
        engine.con.execute(
            "INSERT INTO postings VALUES "
            "('REC', 0, 'doc-1', 'sentence', NULL, -1, 0, 1, "
            "'alpha beta', 0, 2)"
        )
        engine.con.execute(
            "INSERT INTO legs VALUES "
            "('REC', 0, 'doc-1', -1, 0, 0, 2, 0, 'leaf-1', 0, 1, 'alpha')"
        )
        out = tmp_path / "out"
        out.mkdir()
        engine.write_postings_delta(out, "postings--delta-REC", "REC")
        assert (out / "postings--delta-REC.parquet").exists()
        assert (out / "postings--delta-REC-legs.parquet").exists()
        assert engine.con.execute("SELECT count(*) FROM postings").fetchone()[0] == 0
        assert engine.con.execute("SELECT count(*) FROM legs").fetchone()[0] == 0
        wal = tmp_path / "work" / "fire.db.wal"
        assert not wal.exists() or wal.stat().st_size <= 1024
    finally:
        engine.close()
