"""Pins for the vendored edgar exposure: identity and surface.
The cone must match its manifest byte for byte, and the driver
and format machinery must import and run from the extraction.
"""

from __future__ import annotations

import json
import shutil
import threading
from pathlib import Path

from derivative_user.foundation.bootstrap import ensure_edgar_pkg_on_path
from derivative_user.foundation.hashing import file_sha256, is_sha256_hex
from derivative_user.foundation.paths import RootPaths

ROOT = Path(__file__).resolve().parents[2]


def _manifest() -> dict:
    paths = RootPaths(root=ROOT)
    return json.loads(paths.edgar_pkg_manifest.read_text(encoding="utf-8"))


def test_manifest_names_the_exposure() -> None:
    ensure_edgar_pkg_on_path()
    from edgar_sec.infra.storage import duckdb as driver
    from edgar_sec.infra.storage import parquet as formats

    manifest = _manifest()
    assert len(manifest["source_git_head"]) == 40
    assert manifest["roots"] == [driver.__name__, formats.__name__]
    assert manifest["files"]
    for entry in manifest["files"]:
        assert is_sha256_hex(entry["sha256"])
        assert entry["path"].startswith("edgar_sec/")


def test_extracted_cone_matches_manifest() -> None:
    target = ensure_edgar_pkg_on_path()
    for entry in _manifest()["files"]:
        path = target / entry["path"]
        assert path.is_file()
        assert path.stat().st_size == entry["bytes"]
        assert file_sha256(path) == entry["sha256"]


def test_driver_import_surface() -> None:
    target = ensure_edgar_pkg_on_path()
    import edgar_sec
    from edgar_sec.infra.storage import duckdb as driver

    assert Path(driver.__file__).is_relative_to(target)
    assert edgar_sec.__version__ == "2.0.0"
    assert driver.STORAGE_COMPATIBILITY_VERSION == "v1.5.0"
    for name in driver.__all__:
        assert hasattr(driver, name)
    con = driver.connect()
    table = driver.arrow_table(con, "SELECT 42 AS x")
    assert table.to_pylist() == [{"x": 42}]


def test_driver_writes_parquet_out_of_core(tmp_path: Path) -> None:
    ensure_edgar_pkg_on_path()
    from edgar_sec.infra.storage import duckdb as driver
    from edgar_sec.infra.storage import parquet as formats

    con = driver.connect()
    out = tmp_path / "counts.parquet"
    rows = driver.copy_query_to_parquet(
        con, "SELECT * FROM (VALUES (1), (2), (3)) AS t(v)", out
    )
    assert rows == 3
    assert formats.read_parquet_table(out).to_pylist() == [
        {"v": 1},
        {"v": 2},
        {"v": 3},
    ]


def test_format_machinery_round_trip(tmp_path: Path) -> None:
    ensure_edgar_pkg_on_path()
    import pyarrow as pa
    from edgar_sec.infra.storage import parquet as formats

    table = pa.table({"doc_id": ["a", "b"], "hits": [3, 5]})
    path = tmp_path / "bodies.parquet"
    assert formats.write_parquet_table(table, path) == 2
    assert formats.read_parquet_table(path).to_pylist() == table.to_pylist()
    assert formats.count_parquet_rows(path) == 2
    staged = tmp_path / "postings.parquet"
    with formats.StagedParquetWriter(staged, table.schema) as writer:
        for batch in table.to_batches():
            writer.write_batch(batch)
        assert writer.commit() == 2
    assert formats.read_parquet_table(staged).to_pylist() == table.to_pylist()


def test_extraction_is_concurrency_safe(tmp_path: Path) -> None:
    paths = RootPaths(root=tmp_path)
    shutil.copy(ROOT / "pkg.tar.gz", paths.edgar_pkg_archive)
    shutil.copy(ROOT / "pkg-manifest.json", paths.edgar_pkg_manifest)
    results: list[Path] = []
    errors: list[Exception] = []

    def call() -> None:
        try:
            results.append(ensure_edgar_pkg_on_path(paths))
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=call) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    assert len(results) == 8
    target = results[0]
    assert all(result == target for result in results)
    manifest = json.loads(paths.edgar_pkg_manifest.read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        path = target / entry["path"]
        assert path.is_file()
        assert file_sha256(path) == entry["sha256"]
    assert [entry.name for entry in paths.edgar_pkg_dir.iterdir()] == [target.name]
