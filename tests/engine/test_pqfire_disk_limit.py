"""The job-level disk term: the watchdog, the sub-term
discipline, the spans-cache census, and the caller-supply
check. Synthetic only."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from derivative_user.engine.pqfire import FireEngine
from derivative_user.engine.pqfire_base import (
    DiskWatchdog,
    _limit_bytes,
    open_db,
    tree_size,
)
from derivative_user.engine.pqfire_cache import evict_spans_cache
from derivative_user.engine.pqfire_sql import SQL_TEMP_FRACTION

REPO_ROOT = Path(__file__).resolve().parents[2]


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


def _temp_cap(con) -> int:
    value = con.execute(
        "SELECT value FROM duckdb_settings() WHERE name = 'max_temp_directory_size'"
    ).fetchone()[0]
    return _limit_bytes(value)


def test_tree_size_reads_a_missing_root_as_zero(tmp_path):
    assert tree_size(tmp_path / "absent") == 0
    (tmp_path / "a.bin").write_bytes(b"x" * 100)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.bin").write_bytes(b"y" * 50)
    assert tree_size(tmp_path) == 150


def test_disk_watchdog_charges_roots_and_growth_over_baseline(tmp_path):
    charged = tmp_path / "charged"
    charged.mkdir()
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "standing.bin").write_bytes(b"c" * 1000)
    wd = DiskWatchdog(1 << 30, roots=[charged], growth_roots=[cache])
    # The cache's standing mass is the baseline, not a charge.
    assert wd.usage() == 0
    (charged / "a.bin").write_bytes(b"a" * 300)
    (cache / "grown.bin").write_bytes(b"g" * 500)
    assert wd.usage() == 800


def test_disk_watchdog_conviction_dies_alone(tmp_path):
    root = tmp_path / "charged"
    root.mkdir()
    sentinel = tmp_path / "sentinel.txt"
    sentinel.write_text("outside the charged roots")
    script = textwrap.dedent(
        """
        import sys
        import time
        from pathlib import Path

        from derivative_user.engine.pqfire_base import DiskWatchdog

        root = Path(sys.argv[1])
        wd = DiskWatchdog(4096, roots=[root])
        wd.start()
        payload = b"x" * 2048
        for i in range(20):
            (root / f"chunk-{i:02d}.bin").write_bytes(payload)
            time.sleep(0.3)
        print("SURVIVED", flush=True)
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", script, str(root)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 3
    assert "DISK BOUND EXCEEDED" in result.stdout
    assert "SURVIVED" not in result.stdout
    assert sentinel.read_text() == "outside the charged roots"


def test_open_db_refuses_a_spill_cap_over_the_disk_limit(tmp_path):
    try:
        open_db(
            tmp_path / "work",
            "64MB",
            1,
            spill_limit="2GiB",
            disk_limit="1GiB",
        )
    except AssertionError as exc:
        assert "disk" in str(exc)
    else:
        raise AssertionError("the over-term spill cap was accepted")


def test_open_db_accepts_a_spill_cap_within_the_disk_limit(tmp_path):
    con = open_db(
        tmp_path / "work",
        "64MB",
        1,
        spill_limit="512MiB",
        disk_limit="1GiB",
    )
    try:
        assert _temp_cap(con) == 512 * (1 << 20)
    finally:
        con.close()


def test_sql_store_temp_is_a_sub_term_of_the_disk_limit(tmp_path):
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work",
        "64MB",
        1,
        disk_limit="1GiB",
    )
    try:
        engine._build_sql_store({})
        con = engine.sql_cache._con
        assert _temp_cap(con) == (1 << 30) // SQL_TEMP_FRACTION
        memory = con.execute(
            "SELECT value FROM duckdb_settings() WHERE name = 'memory_limit'"
        ).fetchone()[0]
        # The spec's memory term (DuckDB renders it in MiB),
        # not the hardcoded 2GB face.
        rendered = _limit_bytes(memory)
        assert abs(rendered - _limit_bytes("64MB")) < (1 << 20)
        assert rendered < _limit_bytes("1GiB")
    finally:
        engine.close()


def _generation(home: Path, name: str, size: int, mtime: float) -> Path:
    gen = home / name
    gen.mkdir(parents=True)
    shard = gen / "shard.parquet"
    shard.write_bytes(b"s" * size)
    os.utime(shard, (mtime, mtime))
    os.utime(gen, (mtime, mtime))
    return gen


def test_spans_cache_census_evicts_the_orphaned_generation(tmp_path):
    home = tmp_path / "phase3-spans-cache"
    home.mkdir()
    now = time.time()
    _generation(home, "gen-old", 3000, now - 10_000)
    _generation(home, "gen-new", 3000, now)
    evicted = evict_spans_cache(home, 4000)
    assert evicted == 1
    assert not (home / "gen-old").exists()
    assert (home / "gen-new").exists()


def test_engine_construction_runs_the_spans_cache_census(tmp_path, monkeypatch):
    home = tmp_path / "phase3-spans-cache"
    home.mkdir()
    now = time.time()
    _generation(home, "gen-old", 3000, now - 10_000)
    _generation(home, "gen-new", 3000, now)
    monkeypatch.setenv("PQFIRE_SPANS_CACHE_HOME", str(home))
    engine = FireEngine(
        _part(tmp_path / "part.parquet"),
        tmp_path / "work",
        "64MB",
        1,
        spans_cache_limit="4KB",
        disk_limit="1GiB",
    )
    try:
        assert not (home / "gen-old").exists()
        assert (home / "gen-new").exists()
    finally:
        engine.close()


def test_open_db_requires_the_disk_term(tmp_path):
    try:
        open_db(tmp_path / "work", "64MB", 1)
    except TypeError:
        pass
    else:
        raise AssertionError("open_db accepted an unsupplied disk term")


def test_sql_leg_refuses_an_unsupplied_disk_term(tmp_path):
    from derivative_user.engine.pqfire_sql import SqlEngagementLeg

    leg = object.__new__(SqlEngagementLeg)
    leg.workdir = tmp_path
    leg.memory_limit = "64MB"
    leg.disk_limit = None
    try:
        leg._build_sql_store({})
    except ValueError as exc:
        assert "disk_limit" in str(exc)
    else:
        raise AssertionError("the SQL leg built its store without a disk term")


def test_no_unsupplied_fallback_remains_in_the_sql_leg():
    text = (REPO_ROOT / "derivative_user/engine/pqfire_sql.py").read_text()
    assert "if self.disk_limit is not None" not in text
    base = (REPO_ROOT / "derivative_user/engine/pqfire_base.py").read_text()
    assert "if disk_limit is not None" not in base


def test_hitcache_supplied_term_caps_its_temp_face(tmp_path):
    from derivative_user.infra.stores.hitcache import HitCache

    cache = HitCache(tmp_path / "cache.db", disk_limit="1GiB")
    try:
        assert _temp_cap(cache._con) == (1 << 30) // SQL_TEMP_FRACTION
    finally:
        cache.close()


def test_proof_build_batch_caps_its_store_from_the_term():
    from derivative_user.engine.families.proof import proof

    store = proof.build_batch([], {}, disk_limit="1GiB")
    try:
        assert _temp_cap(store.cache._con) == (1 << 30) // SQL_TEMP_FRACTION
    finally:
        store.close()


def test_bakeoff_requires_and_applies_the_disk_term(tmp_path):
    from derivative_user.infra.stores.bakeoff import run_bakeoff

    try:
        run_bakeoff(tmp_path / "unsupplied", specimens=2, body_chars=10)
    except TypeError:
        pass
    else:
        raise AssertionError("run_bakeoff accepted an unsupplied disk term")
    report = run_bakeoff(
        tmp_path / "supplied", specimens=4, body_chars=100, disk_limit="64MiB"
    )
    assert report["duckdb"]["fetch_ok"]
    assert report["duckdb"]["streamed_rows"] == 4


_FIRE_ENGINE_CALL = re.compile(r"FireEngine\(")


def test_production_callers_supply_the_disk_term():
    """The caller-supply check: every production FireEngine
    construction carries disk_limit in its argument span."""
    offenders = []
    for base in (REPO_ROOT / "derivative_user", REPO_ROOT / "tools"):
        for path in sorted(base.rglob("*.py")):
            text = path.read_text()
            for match in _FIRE_ENGINE_CALL.finditer(text):
                if text[max(0, match.start() - 6) : match.start()] == ("class "):
                    continue
                depth = 0
                end = match.end() - 1
                while end < len(text):
                    if text[end] == "(":
                        depth += 1
                    elif text[end] == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    end += 1
                span = text[match.start() : end + 1]
                if "disk_limit" not in span:
                    offenders.append(f"{path}: {span[:80]}")
    assert offenders == []
