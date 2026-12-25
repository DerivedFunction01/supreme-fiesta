"""Pins for the vendored filings package: identity and surface.
The cone must match its manifest byte for byte, and the driver
and format machinery must import and run from the extraction.
The package and its foundation entry points are discovered from
the manifest and the foundation modules, never named here, so the
pins stand whether the manifest is regenerated or fixture-fed and
under a rename of the exposure itself.
"""

from __future__ import annotations

import importlib
import json
import shutil
import threading
from pathlib import Path

from derivative_user.foundation import bootstrap
from derivative_user.foundation.hashing import file_sha256, is_sha256_hex
from derivative_user.foundation.paths import RootPaths

ROOT = Path(__file__).resolve().parents[2]


def _pkg_path(paths: RootPaths, suffix: str) -> Path:
    matches = [name for name in dir(paths) if name.endswith(suffix)]
    assert len(matches) == 1, matches
    return getattr(paths, matches[0])


def _ensure_pkg_on_path(paths: RootPaths | None = None) -> Path:
    matches = [name for name in dir(bootstrap) if name.endswith("_pkg_on_path")]
    assert len(matches) == 1, matches
    return getattr(bootstrap, matches[0])(paths)


def _manifest() -> dict:
    paths = RootPaths(root=ROOT)
    return json.loads(_pkg_path(paths, "_pkg_manifest").read_text(encoding="utf-8"))


def _root_modules() -> dict:
    modules = {}
    for name in _manifest()["roots"]:
        modules[name.rsplit(".", 1)[-1]] = importlib.import_module(name)
    return modules


def _top_name() -> str:
    return _manifest()["roots"][0].split(".")[0]


def test_manifest_names_the_exposure() -> None:
    _ensure_pkg_on_path()
    modules = _root_modules()
    driver = modules["duckdb"]
    formats = modules["parquet"]
    dag_catalog = modules["catalog"]
    dag_manifest = modules["manifest"]
    dag_spec = modules["spec"]

    manifest = _manifest()
    assert len(manifest["source_git_head"]) == 40
    assert manifest["roots"] == [
        driver.__name__,
        formats.__name__,
        dag_catalog.__name__,
        dag_manifest.__name__,
        dag_spec.__name__,
    ]
    assert manifest["files"]
    for entry in manifest["files"]:
        assert is_sha256_hex(entry["sha256"])
        assert entry["path"].startswith(_top_name() + "/")


def test_extracted_cone_matches_manifest() -> None:
    target = _ensure_pkg_on_path()
    for entry in _manifest()["files"]:
        path = target / entry["path"]
        assert path.is_file()
        assert path.stat().st_size == entry["bytes"]
        assert file_sha256(path) == entry["sha256"]


def test_driver_import_surface() -> None:
    target = _ensure_pkg_on_path()
    pkg = importlib.import_module(_top_name())
    driver = _root_modules()["duckdb"]

    assert Path(driver.__file__).is_relative_to(target)
    assert pkg.__version__ == "2.0.0"
    assert driver.STORAGE_COMPATIBILITY_VERSION == "v1.5.0"
    for name in driver.__all__:
        assert hasattr(driver, name)
    con = driver.connect()
    table = driver.arrow_table(con, "SELECT 42 AS x")
    assert table.to_pylist() == [{"x": 42}]


def test_driver_writes_parquet_out_of_core(tmp_path: Path) -> None:
    _ensure_pkg_on_path()
    modules = _root_modules()
    driver = modules["duckdb"]
    formats = modules["parquet"]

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
    _ensure_pkg_on_path()
    import pyarrow as pa

    formats = _root_modules()["parquet"]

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
    shutil.copy(ROOT / "pkg.tar.gz", _pkg_path(paths, "_pkg_archive"))
    shutil.copy(ROOT / "pkg-manifest.json", _pkg_path(paths, "_pkg_manifest"))
    results: list[Path] = []
    errors: list[Exception] = []

    def call() -> None:
        try:
            results.append(_ensure_pkg_on_path(paths))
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
    manifest = json.loads(_pkg_path(paths, "_pkg_manifest").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        path = target / entry["path"]
        assert path.is_file()
        assert file_sha256(path) == entry["sha256"]
    assert [entry.name for entry in _pkg_path(paths, "_pkg_dir").iterdir()] == [
        target.name
    ]


def test_dag_catalog_multi_part_incremental_publish(tmp_path: Path) -> None:
    target = _ensure_pkg_on_path()
    import pyarrow as pa

    modules = _root_modules()
    formats = modules["parquet"]
    dag_catalog_module = modules["catalog"]
    dag_manifest_module = modules["manifest"]
    DAGCatalog = dag_catalog_module.DAGCatalog
    DAGNodeManifest = dag_manifest_module.DAGNodeManifest
    ParentRef = dag_manifest_module.ParentRef
    PartDescriptor = dag_manifest_module.PartDescriptor
    ordered_parts_fingerprint = dag_manifest_module.ordered_parts_fingerprint

    catalog = DAGCatalog(tmp_path / "snapshots")
    parts_dir = tmp_path / "snapshots" / "parts"
    parts_dir.mkdir()

    def publish(snapshot_id: str, rows: list[dict], parents: tuple) -> str:
        path = parts_dir / f"{snapshot_id}.parquet"
        table = pa.table(
            {"doc_id": [r["doc_id"] for r in rows], "hits": [r["hits"] for r in rows]}
        )
        formats.write_parquet_table(table, path)
        part = PartDescriptor(
            path=f"parts/{snapshot_id}.parquet",
            sha256=file_sha256(path),
            row_count=len(rows),
            byte_size=path.stat().st_size,
            key_min=rows[0]["doc_id"],
            key_max=rows[-1]["doc_id"],
        )
        node = DAGNodeManifest(
            snapshot_id=snapshot_id,
            kind="delta",
            parents=parents,
            checkpoint_anchor_id="snap-1",
            lineage_depth=len(parents),
            created_at="2026-01-01T00:00:00+00:00",
            relations={"postings": (part,)},
            logical_fingerprint=ordered_parts_fingerprint([part.sha256]),
        )
        catalog.publish_node(node)
        return catalog.get_manifest_sha256(snapshot_id)

    first = publish(
        "snap-1", [{"doc_id": "a1", "hits": 3}, {"doc_id": "a2", "hits": 5}], ()
    )
    second = publish(
        "snap-2",
        [{"doc_id": "n1", "hits": 7}, {"doc_id": "n2", "hits": 11}],
        (ParentRef(snapshot_id="snap-1", manifest_sha256=first),),
    )
    assert catalog.read_pointer("main")["snapshot_id"] == "snap-2"
    assert catalog.get_manifest_sha256("snap-2") == second
    resolved = catalog.resolve_active_relation("snap-2", "postings")
    assert [p.name for p in resolved] == ["snap-1.parquet", "snap-2.parquet"]
    rows = []
    for part_path in resolved:
        rows.extend(formats.read_parquet_table(part_path).to_pylist())
    assert rows == [
        {"doc_id": "a1", "hits": 3},
        {"doc_id": "a2", "hits": 5},
        {"doc_id": "n1", "hits": 7},
        {"doc_id": "n2", "hits": 11},
    ]
    pruned = catalog.prune_parts_for_range("snap-2", "postings", "n0", "zz")
    assert [p.path for p in pruned] == ["parts/snap-2.parquet"]
    assert Path(dag_catalog_module.__file__).is_relative_to(target)
