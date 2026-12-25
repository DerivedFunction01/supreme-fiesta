"""Unit tests for SQLite WAL primary state store and read-only DuckDB helper."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import sqlite3
import tempfile
import threading

from classifier.analytics_duckdb import (
    duckdb_version,
    is_duckdb_available,
    query_jsonl,
    query_parquet,
    summarize_ledger_jsonl,
    summarize_parquet,
)
from classifier.state_store import (
    StateStore,
    _main as state_store_main,
    verify_ledger_export,
)


def test_sqlite_wal_pragmas_and_status() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "state.db"
        with StateStore(db_path) as store:
            st = store.status(rotate_max_rows=5)
            assert st["journal_mode"].lower() == "wal"
            assert st["busy_timeout"] == 5000
            assert st["foreign_keys"] == 1
            assert st["rotation_recommended"] is False
            assert st["table_counts"]["rounds_index"] == 0
            assert st["table_counts"]["round_dispositions"] == 0


def test_sqlite_primary_round_trip_and_determinism() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_a = tmp_path / "a.db"
        db_b = tmp_path / "b.db"
        out_1 = tmp_path / "snap1.jsonl"
        out_2 = tmp_path / "snap2.jsonl"

        sample_rounds = [
            {"round_id": "r001", "z": 1, "a": 2},
            {"round_id": "r002", "frame": {"run_id": "f2"}, "prices": {}},
        ]
        with StateStore(db_a) as store:
            pk1 = store.insert_round(sample_rounds[0])
            pk2 = store.insert_round(sample_rounds[1])
            assert pk1 == 1 and pk2 == 2
            store.upsert_job("job-1", "batch-price", "DONE", frame_hash="abc123")
            store.add_heartbeat("job-1", "2026-01-01T00:00:00Z", {"pct": 100})
            store.upsert_proposal("prop-1", "staged", round_id="r001", class_id="ir")
            store.upsert_slice_metric("r001", "locked", "ir", "fas133", 10, 8, 1, 1)

            res1 = store.export_snapshot(out_1, rotate_max_rows=2)
            assert res1["exported_rounds"] == 2
            assert res1["rotation_recommended"] is True
            assert len(store.query_rounds(round_id="r002")) == 1
            assert len(store.query_rounds(limit=1)) == 1
            assert store.status(rotate_max_rows=2)["rotation_recommended"] is True
            assert verify_ledger_export(out_1, db_path=db_a) == []

        with StateStore(db_b) as store2:
            imp = store2.import_jsonl(out_1, replace=True)
            assert imp["imported_rounds"] == 2
            assert imp["total_rounds"] == 2
            res2 = store2.export_snapshot(out_2, rotate_max_rows=10)
            assert res2["sha256"] == res1["sha256"]
            assert res2["rotation_recommended"] is False

        assert out_1.read_bytes() == out_2.read_bytes()


def test_sqlite_uniqueness_and_fk_cascade() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "uniq.db"
        with StateStore(db_path) as store:
            r1 = {
                "round_id": "r-a",
                "frame": {"run_id": "run-a"},
                "dispositions": [{"payload_sha256": "aaa111"}],
            }
            pk1 = store.insert_round(r1)
            assert pk1 == 1

            # Duplicate round_id rejected
            try:
                store.insert_round(
                    {
                        "round_id": "r-a",
                        "frame": {"run_id": "run-other"},
                        "dispositions": [],
                    }
                )
                assert False, "expected IntegrityError on duplicate round_id"
            except sqlite3.IntegrityError:
                pass

            # Duplicate frame.run_id rejected
            try:
                store.insert_round(
                    {
                        "round_id": "r-b",
                        "frame": {"run_id": "run-a"},
                        "dispositions": [],
                    }
                )
                assert False, "expected IntegrityError on duplicate run_id"
            except sqlite3.IntegrityError:
                pass

            # Duplicate disposition payload_sha256 rejected
            try:
                store.insert_round(
                    {
                        "round_id": "r-c",
                        "frame": {"run_id": "run-c"},
                        "dispositions": [{"payload_sha256": "aaa111"}],
                    }
                )
                assert False, "expected IntegrityError on duplicate payload_sha256"
            except sqlite3.IntegrityError:
                pass

            # Cascade delete cleans child dispositions
            assert len(store.get_dispositions()) == 1
            with store.conn:
                store.conn.execute("DELETE FROM rounds_index WHERE id = ?", (pk1,))
            assert len(store.get_dispositions()) == 0


def test_verify_ledger_export_detects_drift_and_dups() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_path = tmp_path / "drift.db"
        out = tmp_path / "ledger.jsonl"
        with StateStore(db_path) as store:
            store.insert_round(
                {
                    "round_id": "r1",
                    "frame": {"run_id": "run1"},
                    "dispositions": [{"payload_sha256": "sha1"}],
                }
            )
            store.export_snapshot(out)
            assert verify_ledger_export(out, db_path=db_path) == []

            # Duplicate run_id & payload_sha256 + DB drift
            bad_line = json.dumps(
                {
                    "round_id": "r2",
                    "frame": {"run_id": "run1"},
                    "dispositions": [{"payload_sha256": "sha1"}],
                },
                sort_keys=True,
                separators=(",", ":"),
            )
            out.write_text(out.read_text(encoding="utf-8") + bad_line + "\n", encoding="utf-8")
            probs = verify_ledger_export(out, db_path=db_path)
            assert any("duplicate frame.run_id" in p for p in probs)
            assert any("duplicate disposition payload_sha256" in p for p in probs)
            assert any("ledger export drift" in p for p in probs)


def test_sqlite_readonly_query_blocks_writes() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "ro.db"
        with StateStore(db_path) as store:
            store.insert_round({"round_id": "r010", "ok": True})
            rows = store.execute_readonly("SELECT round_id FROM rounds_index")
            assert rows == [{"round_id": "r010"}]
            blocked = False
            try:
                store.execute_readonly("DELETE FROM rounds_index")
            except sqlite3.OperationalError:
                blocked = True
            assert blocked, "read-only query must reject DELETE"


def test_sqlite_concurrent_writers_wal() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "conc.db"
        with StateStore(db_path):
            pass

        errors: list[Exception] = []

        def worker(idx: int) -> None:
            try:
                with StateStore(db_path) as s:
                    for j in range(5):
                        s.insert_round({"round_id": f"w{idx}-r{j}", "w": idx, "j": j})
            except Exception as exc:  # pragma: no cover - surfaced by assert
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors, f"concurrent SQLite WAL writers failed: {errors}"
        with StateStore(db_path) as store:
            assert len(store.get_rounds()) == 20


def test_cli_status_and_export_jsonl() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "cli.db"
        ledger = Path("classifier/rounds/ledger.jsonl")
        assert ledger.is_file()
        assert verify_ledger_export(ledger) == []
        rc = state_store_main(["--db", str(db_path), "--import-jsonl", str(ledger)])
        assert rc == 0
        rc2 = state_store_main(["--db", str(db_path), "--status"])
        assert rc2 == 0
        out = Path(tmp) / "exported.jsonl"
        rc3 = state_store_main(["--db", str(db_path), "--export-jsonl", str(out)])
        assert rc3 == 0
        assert out.is_file() and out.stat().st_size > 0
        rc4 = state_store_main(["--db", str(db_path), "--verify-export", str(out)])
        assert rc4 == 0


def test_duckdb_readonly_analytics_smoke() -> None:
    assert is_duckdb_available(), "duckdb should be available in this environment"
    ver = duckdb_version()
    assert ver is not None and len(ver) > 0

    ledger = Path("classifier/rounds/ledger.jsonl")
    summary = summarize_ledger_jsonl(ledger)
    assert summary["row_count"] >= 19
    assert "round_id" in summary["columns"]

    rows = query_jsonl(
        ledger,
        sql="SELECT round_id FROM data ORDER BY round_id",
        limit=3,
    )
    assert len(rows) == 3

    # Parquet smoke check against a real repo parquet shard when present.
    pq_candidates = sorted(Path(".").rglob("*.parquet"))
    if pq_candidates:
        pq = pq_candidates[0]
        pq_sum = summarize_parquet(pq)
        assert pq_sum["row_count"] >= 0
        assert len(pq_sum["columns"]) > 0
        pq_rows = query_parquet(pq, sql="SELECT * FROM data", limit=2)
        assert len(pq_rows) <= 2


if __name__ == "__main__":
    test_sqlite_wal_pragmas_and_status()
    test_sqlite_primary_round_trip_and_determinism()
    test_sqlite_uniqueness_and_fk_cascade()
    test_verify_ledger_export_detects_drift_and_dups()
    test_sqlite_readonly_query_blocks_writes()
    test_sqlite_concurrent_writers_wal()
    test_cli_status_and_export_jsonl()
    test_duckdb_readonly_analytics_smoke()
    print("test_state_store_analytics: all passed")
