"""Corpus publication: the built parts and manifest to the bucket.
Uploads ride the package's bucket provider, ordered: parts first,
the manifest last, so a torn upload leaves readers on the previous
corpus. The bucket stands before any publish, administratively."""

from __future__ import annotations

import json
import pathlib


def _catalog_names():
    """The catalog file name and its sidecar names, from the
    published package's DAG paths module, the name's owning home:
    this module restates neither."""
    from edgar_sec.infra.storage.dag.paths import CATALOG_DB_NAME

    return CATALOG_DB_NAME, (
        CATALOG_DB_NAME + "-wal",
        CATALOG_DB_NAME + "-shm",
    )


def _provider(bucket, token=None):
    """The published package's bucket provider over one bucket:
    the upload surface every publication in this package rides."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    return build_provider("huggingface-bucket", bucket, token=token)


def ordered_adds(local_dir, manifest, previous_manifest=None):
    """The upload list for a corpus directory, in publish order:
    raw documents and new corpus parts first, in path order. The
    manifest is never in this list; it uploads last, alone."""
    local_dir = pathlib.Path(local_dir)
    covered = set()
    if previous_manifest is not None:
        covered = {part["path"] for part in previous_manifest["parts"]}
    adds = []
    raw_dir = local_dir / "raw"
    if raw_dir.is_dir():
        for path in sorted(raw_dir.rglob("*")):
            if path.is_file():
                adds.append(
                    (str(path), "raw/" + path.relative_to(raw_dir).as_posix())
                )
    for part in manifest["parts"]:
        if part["path"] not in covered:
            adds.append((str(local_dir / part["path"]), part["path"]))
    return adds


def publish_dir(local_dir, bucket=None, token=None, provider=None,
                previous_manifest=None):
    """Publish a built corpus directory to its bucket and return the
    manifest as published. Uploads order parts first and the manifest
    last; the provider is injectable for fixture runs."""
    local_dir = pathlib.Path(local_dir)
    manifest = json.loads((local_dir / "catalog.json").read_text())
    from . import build as build_mod

    bucket, prefix = build_mod.bucket_parts(bucket or manifest["bucket"])
    provider = provider or _provider(bucket, token)
    adds = []
    for local, dest in ordered_adds(local_dir, manifest, previous_manifest):
        if dest.startswith("raw/"):
            adds.append((dest, pathlib.Path(local)))
        elif prefix:
            adds.append((prefix + "/" + dest, pathlib.Path(local)))
        else:
            adds.append((dest, pathlib.Path(local)))
    if adds:
        provider.put_many(adds)
    manifest_dest = prefix + "/catalog.json" if prefix else "catalog.json"
    provider.put(manifest_dest, local_dir / "catalog.json")
    return manifest


def _checkpoint_catalog(catalog_path):
    """Fold the catalog's WAL sidecar into the catalog file itself:
    the committed catalog file is the index every reader fetches,
    so it must carry the whole committed state before it uploads."""
    import sqlite3

    with sqlite3.connect(str(catalog_path)) as con:
        con.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def upload_dag_root(local_root, bucket, token=None, provider=None,
                    prefix=""):
    """Upload one DAG snapshots root to a bucket, ordered: every part
    and node file first, then the catalog file last in its own call.
    Returns the destination paths in upload order."""
    local_root = pathlib.Path(local_root)
    db_name, sidecars = _catalog_names()
    catalog_path = local_root / db_name
    if not catalog_path.is_file():
        raise FileNotFoundError(
            "DAG snapshots root carries no catalog: " + str(local_root)
        )
    _checkpoint_catalog(catalog_path)
    provider = provider or _provider(bucket, token)
    adds = []
    for path in sorted(local_root.rglob("*")):
        if not path.is_file() or path.name in sidecars:
            continue
        if path.name.endswith(".lock"):
            continue
        if path == catalog_path:
            continue
        dest = prefix + path.relative_to(local_root).as_posix()
        adds.append((dest, path))
    if adds:
        provider.put_many(adds)
    provider.put(prefix + db_name, catalog_path)
    return [dest for dest, _ in adds] + [prefix + db_name]
