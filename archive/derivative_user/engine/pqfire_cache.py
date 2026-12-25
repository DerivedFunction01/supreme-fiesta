"""The spans-cache leg: the part digest, the cache home,
and the shard standing/manifest reads. A shard serves only
its own (part_digest, pat_key) key; invalidation is by key
mismatch only."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from edgar_sec.infra.storage import duckdb as storage_duckdb

from derivative_user.engine.pqfire_base import (
    delta_slug,
    part_files,
    query_rows,
    stream_batches,
)

# The staging layout's own names: an input ancestor carrying
# the anchor name (or the anchor as a per-run prefix) names
# the staging root, and the cache home is its sibling.
_STAGING_ANCHOR = "phase3-input"
_CACHE_DIRNAME = "phase3-spans-cache"


def _generation_face(gen: Path) -> tuple[int, float]:
    """A cache generation's (size, newest mtime) in one walk."""
    size = 0
    newest = gen.stat().st_mtime
    for dirpath, _dirs, files in os.walk(gen):
        for name in files:
            try:
                st = os.stat(os.path.join(dirpath, name))
            except OSError:
                continue
            size += st.st_size
            newest = max(newest, st.st_mtime)
    return size, newest


def evict_spans_cache(home: Path, limit_bytes: int) -> int:
    """Evict whole part_digest generations, least-recently-
    touched first, until the cache home stands under its
    limit; returns the evicted count."""
    import shutil

    if not home.exists():
        return 0
    total = sum(_generation_face(gen)[0] for gen in home.iterdir() if gen.is_dir())
    evicted = 0
    while total > limit_bytes:
        oldest: tuple[Path, float, int] | None = None
        for gen in home.iterdir():
            if not gen.is_dir():
                continue
            size, newest = _generation_face(gen)
            if oldest is None or newest < oldest[1]:
                oldest = (gen, newest, size)
        if oldest is None:
            break
        gen, _newest, size = oldest
        shutil.rmtree(gen, ignore_errors=True)
        total -= size
        evicted += 1
    return evicted


class SpansCacheLeg:
    """The hit-cache wiring's read side, mixed into the
    fire engine."""

    def _compute_part_digest(self) -> str:
        """Digest-of-digests over this engine's documents, in two
        streaming levels so no sort materializes over segment
        text; a re-plant changes it and orphans the shards."""
        per_doc: dict[str, list[tuple[int, str]]] = {}
        reader = stream_batches(
            self.con, "SELECT doc_id, seg_index, seg_kind, text_raw FROM segments", 1024
        )
        for rb in reader:
            for doc_id, seg_index, kind, raw in zip(
                rb.column("doc_id").to_pylist(),
                rb.column("seg_index").to_pylist(),
                rb.column("seg_kind").to_pylist(),
                rb.column("text_raw").to_pylist(),
                strict=True,
            ):
                sd = hashlib.sha256()
                sd.update(kind.encode("utf-8"))
                sd.update(b"\x00")
                sd.update(raw.encode("utf-8"))
                sd.update(b"\x00")
                per_doc.setdefault(doc_id, []).append((seg_index, sd.hexdigest()))
        h = hashlib.sha256()
        for doc_id in sorted(per_doc):
            dh = hashlib.sha256()
            for seg_index, sd in sorted(per_doc[doc_id]):
                dh.update(str(seg_index).encode("utf-8"))
                dh.update(b"\x00")
                dh.update(sd.encode("utf-8"))
                dh.update(b"\x00")
            h.update(doc_id.encode("utf-8"))
            h.update(b"\x00")
            h.update(dh.hexdigest().encode("utf-8"))
            h.update(b"\x00")
        print(f"part digest: {len(per_doc)} docs", flush=True)
        return h.hexdigest()

    def _spans_cache_home(self, parquet_path) -> Path | None:
        """The spans cache home: PQFIRE_SPANS_CACHE_HOME when set;
        else the staging sibling named by the anchor constants.
        None when neither stands: the cache is inert."""
        env = os.environ.get("PQFIRE_SPANS_CACHE_HOME")
        if env:
            return Path(env)
        parts = part_files(parquet_path)
        if parts:
            for anc in parts[0].resolve().parents:
                if anc.name == _STAGING_ANCHOR or anc.name.startswith(
                    _STAGING_ANCHOR + "-"
                ):
                    return anc.parent / _CACHE_DIRNAME
        return None

    def _shard_path(self, key: str) -> Path:
        return self.cache_home / self.part_digest / (delta_slug(key) + ".parquet")

    def _shard_stands(self, key: str, manifest: dict[str, int]) -> bool:
        """A shard serves only its own key: with rows it proves
        itself (its sole distinct pat_key is the key); a zero-span
        leaf's shard is vouched for by the part's manifest."""
        shard = self._shard_path(key)
        if not shard.exists():
            return False
        if manifest.get(key) == 0:
            return True
        shard_sql = "SELECT DISTINCT pat_key FROM " + storage_duckdb.sql_literal(
            str(shard)
        )
        rows = list(query_rows(self.con, shard_sql))
        return len(rows) == 1 and rows[0][0] == key

    def _cache_manifest(self) -> tuple[Path, dict[str, int]]:
        """The part's cache manifest path and its standing
        contents ({} when none stands)."""
        mpath = self.cache_home / self.part_digest / "manifest.json"
        if mpath.exists():
            try:
                return mpath, json.loads(mpath.read_text())
            except Exception:
                return mpath, {}
        return mpath, {}

    # -- pass 1: leaf spans for the union leaf set, one corpus pass --
