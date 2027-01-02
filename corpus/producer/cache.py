"""The producer's two cache forms, over one build.

Both forms run build.build_corpus over the same rows, fetcher, and
cleaner, and produce the identical artifact: the same parts and the
same manifest, byte for byte. They differ in the corpus cache only.

The bucket-cached form reads the working bucket's corpus/ manifest
first, which is the corpus identity: it materializes the manifest
and the parts it names into its local cache directory, verifying
each part's sha256, and the build then resumes from that standing
manifest, producing only what the identity does not cover. New
fetches land in the bucket's raw/ prefix as they are fetched; new
parts publish parts first and the manifest last (publish.py), so a
torn publish leaves the previous manifest as the identity.

The local form reads its own output directory as its cache, in the
same manifest and parts form, and uploads nothing: the fetched
documents land under the directory's raw/ tree, and a later publish
(publish.publish_dir) uploads the directory unchanged.
"""

from __future__ import annotations

import hashlib
import json
import pathlib

from . import build as build_mod
from . import clean as clean_mod
from . import publish as publish_mod


class BucketCorpusCache:
    """The bucket-cached form's cache: a local directory materialized
    from the bucket's standing corpus, manifest first, then the parts
    it names, each sha256-verified before the build reads it."""

    def __init__(self, bucket=None, api=None, token=None):
        self.bucket = bucket
        self.api = api
        self.token = token

    def _client(self):
        return self.api or publish_mod._api(self.token)

    def materialize(self, cache_dir):
        """Download the standing corpus into cache_dir and return its
        manifest, or None where the bucket carries no corpus yet. The
        download's missing-file behavior is the hub's own: it may
        raise, or it may skip the file and create nothing local, so
        the no-corpus case is read off whether the manifest stands
        after the call, not off the call's exceptions."""
        cache_dir = pathlib.Path(cache_dir)
        cache_dir.mkdir(parents=True, exist_ok=True)
        spec = build_mod.schema()
        bucket, prefix = build_mod.bucket_parts(self.bucket)
        api = self._client()
        manifest_dest = cache_dir / spec["manifest_path"]
        manifest_src = (
            prefix + "/" + spec["manifest_path"] if prefix
            else spec["manifest_path"]
        )
        try:
            api.download_bucket_files(
                bucket, [(manifest_src, str(manifest_dest))]
            )
        except (FileNotFoundError, KeyError):
            return None
        if not manifest_dest.exists():
            return None
        manifest = json.loads(manifest_dest.read_text())
        files = []
        for part in manifest["parts"]:
            dest = cache_dir / part["path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            src = prefix + "/" + part["path"] if prefix else part["path"]
            files.append((src, str(dest)))
        if files:
            api.download_bucket_files(bucket, files)
        for part in manifest["parts"]:
            data = (cache_dir / part["path"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != part["sha256"]:
                raise ValueError(
                    "bucket corpus part sha256 mismatch: " + part["path"]
                )
        return manifest


def build_bucket_cached(rows, fetcher, cache_dir, bucket=None, api=None,
                        token=None, part_rows=build_mod.PART_ROWS,
                        cleaner=clean_mod.clean_to_text, skipped=(),
                        retry_failed=False, workers=1,
                        fetcher_kind="local", fetcher_src=""):
    """The bucket-cached build: resume from the bucket's manifest,
    produce only the uncovered rows, publish the new parts and the
    manifest last. Returns the manifest as published. The skipped
    accessions are the intake's collected unfetchable rows; they
    land in the manifest's skip record, and recorded fetch failures
    count as covered under the manifest's fetch_failures record
    alone, re-fetched only under retry_failed (see
    build.build_corpus)."""
    cache_dir = pathlib.Path(cache_dir)
    cache = BucketCorpusCache(bucket=bucket, api=api, token=token)
    previous = cache.materialize(cache_dir)
    bucket_id, _prefix = build_mod.bucket_parts(bucket)
    raw_sink = build_mod.BucketRawSink(
        bucket_id, cache_dir / ".raw-stage", token=token
    )
    pool_spec = {
        "fetcher": fetcher_kind, "src": fetcher_src, "sink": "bucket",
        "sink_root": str(cache_dir / ".raw-stage"), "bucket": bucket_id,
        "token": token,
    }
    manifest = build_mod.build_corpus(
        rows, fetcher, cache_dir, part_rows=part_rows, cleaner=cleaner,
        raw_sink=raw_sink, skipped=skipped, retry_failed=retry_failed,
        workers=workers, pool_spec=pool_spec,
    )
    publish_mod.publish_dir(
        cache_dir, bucket=bucket, api=cache._client(),
        previous_manifest=previous,
    )
    return manifest


def build_local(rows, fetcher, out_dir, part_rows=build_mod.PART_ROWS,
                cleaner=clean_mod.clean_to_text, skipped=(),
                retry_failed=False, workers=1, fetcher_kind="local",
                fetcher_src=""):
    """The local build: the output directory is the cache, the build
    resumes from any standing manifest in it, the fetched documents
    land under its raw/ tree, and nothing uploads. Returns the
    manifest. The skipped accessions land in the manifest's skip
    record, as in the bucket-cached form, and recorded fetch
    failures count as covered under the fetch_failures record
    alone, re-fetched only under retry_failed."""
    out_dir = pathlib.Path(out_dir)
    raw_sink = build_mod.DirectoryRawSink(out_dir / "raw")
    pool_spec = {
        "fetcher": fetcher_kind, "src": fetcher_src,
        "sink": "directory", "sink_root": str(out_dir / "raw"),
        "bucket": None, "token": None,
    }
    return build_mod.build_corpus(
        rows, fetcher, out_dir, part_rows=part_rows, cleaner=cleaner,
        raw_sink=raw_sink, skipped=skipped, retry_failed=retry_failed,
        workers=workers, pool_spec=pool_spec,
    )
