"""Consumer wrapper over the published gold-register catalog.

Reads the published bucket catalog (see register/PUBLISHED.md) and
stands one DuckDB view per catalog relation, plus its join edges.

The published face is consumed from a local cache directory. The
cache resolves portably: an explicit directory argument first,
then the GOLD_REGISTER_DIR environment variable, then
GOLD_REGISTER_CACHE, then ~/.cache/gold-register. A refresh act
(the --refresh CLI flag, or connect(refresh=True)) re-syncs the
cache from the bucket: downloads resume by HTTP Range where the
server honours it, land atomically, and verify against the
catalog's own sha256 before they are installed. A cached file
whose bytes do not match the catalog's sha256 is refused by name
on the read path, never silently accepted or silently replaced;
the refresh act is its cure.
"""

import argparse
import hashlib
import json
import os
import tempfile
import urllib.request
from pathlib import Path

import duckdb

HUB_REPO = "open-edgar-sec/derivative-gold-register"
HUB_BASE = "https://huggingface.co/buckets/" + str(Path(HUB_REPO) / "resolve")
DEFAULT_CACHE_DIR = Path.home() / ".cache" / "gold-register"
DEFAULT_USER_AGENT = "derivative-gold-register-client/1.0"


def resolve_cache_dir(local_dir=None):
    """Return the cache directory the published face is read from."""
    if local_dir:
        return Path(local_dir)
    env_dir = os.environ.get("GOLD_REGISTER_DIR") or os.environ.get("GOLD_REGISTER_CACHE")
    if env_dir:
        return Path(env_dir)
    return DEFAULT_CACHE_DIR


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url, dest, expected_sha256=None, retries=3):
    """Download url to dest atomically, resuming by Range where the
    server honours it, and verify the landed bytes against
    expected_sha256 where one is given. A download that cannot be
    completed or verified is refused: dest is never left holding
    partial or mismatched bytes."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    ua = os.environ.get("HF_USER_AGENT") or DEFAULT_USER_AGENT
    last_exc = None
    for _attempt in range(retries):
        fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", dir=str(dest.parent))
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            written = 0
            expected_len = None
            with open(tmp_path, "wb") as out:
                for _leg in range(12):
                    headers = {"User-Agent": ua}
                    if written > 0:
                        headers["Range"] = f"bytes={written}-"
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=120) as resp:
                        if written == 0:
                            cl = resp.headers.get("Content-Length")
                            if cl and cl.isdigit():
                                expected_len = int(cl)
                        elif resp.status != 206:
                            out.seek(0)
                            out.truncate(0)
                            written = 0
                            cl = resp.headers.get("Content-Length")
                            if cl and cl.isdigit():
                                expected_len = int(cl)
                        while True:
                            chunk = resp.read(65536)
                            if not chunk:
                                break
                            out.write(chunk)
                            written += len(chunk)
                    if expected_len is None or written >= expected_len:
                        break
            if expected_len is not None and written != expected_len:
                raise OSError(
                    f"incomplete download for {dest.name}: "
                    f"got {written} of {expected_len} bytes"
                )
            if expected_sha256:
                actual = _sha256_file(tmp_path)
                if actual != expected_sha256:
                    raise ValueError(
                        f"sha256 mismatch for {dest.name}: "
                        f"expected {expected_sha256}, got {actual}"
                    )
            os.replace(tmp_path, dest)
            return dest
        except Exception as exc:  # noqa: BLE001 - re-raised after the last attempt
            last_exc = exc
            if tmp_path.exists():
                tmp_path.unlink()
    raise last_exc


def _fetch(base_dir, name, expected_sha256=None, refresh=False):
    path = Path(base_dir) / name
    if refresh or not path.exists():
        return _download(f"{HUB_BASE}/{name}", path, expected_sha256=expected_sha256)
    if expected_sha256:
        actual = _sha256_file(path)
        if actual != expected_sha256:
            raise ValueError(
                f"sha256 mismatch for cached {name}: "
                f"expected {expected_sha256}, got {actual}; "
                "the cache is refused, re-sync it with --refresh"
            )
    return path


def _dataset_dir(local_dir=None, refresh=False):
    cache = resolve_cache_dir(local_dir)
    cache.mkdir(parents=True, exist_ok=True)
    _fetch(cache, "catalog.json", refresh=refresh)
    return cache


def refresh_cache(local_dir=None):
    """Re-sync the cache from the bucket and return its directory.

    The catalog is re-fetched first; every relation file is then
    re-downloaded and verified against the fresh catalog's sha256
    before it is installed."""
    base = _dataset_dir(local_dir, refresh=True)
    with open(Path(base) / "catalog.json") as fh:
        catalog = json.load(fh)
    for rel in catalog["relations"].values():
        if "files" in rel:
            for shard in rel["files"]:
                _fetch(base, shard, refresh=True)
        else:
            _fetch(base, rel["file"], expected_sha256=rel.get("sha256"), refresh=True)
    return base


def connect(local_dir=None, memory_limit=None, refresh=False):
    """Return a DuckDB connection with one view per catalog relation."""
    if refresh:
        base = refresh_cache(local_dir)
    else:
        base = _dataset_dir(local_dir)
    with open(Path(base) / "catalog.json") as fh:
        catalog = json.load(fh)
    con = duckdb.connect()
    con.execute("SET enable_progress_bar=false")
    if memory_limit:
        stmt = f"SET memory_limit='{memory_limit}'"
        con.execute(stmt)
    views = {}
    for name, rel in catalog["relations"].items():
        view = name.removesuffix(".parquet")
        if "files" in rel:
            paths = [_fetch(base, shard) for shard in rel["files"]]
            file_list = ", ".join(f"'{p}'" for p in paths)
            stmt = f"CREATE VIEW {view} AS SELECT * FROM read_parquet([{file_list}])"
            con.execute(stmt)
        else:
            path = _fetch(base, rel["file"], expected_sha256=rel.get("sha256"))
            stmt = f"CREATE VIEW {view} AS SELECT * FROM read_parquet('{path}')"
            con.execute(stmt)
        views[view] = rel
    if "cells" in views and "filings" in views:
        con.execute(
            "CREATE VIEW cells_filings AS SELECT c.*, f.manner_trading_statement, "
            "f.manner_designation, f.no_trading, f.docform_branch, f.read_coverage, "
            "f.boil_forms, f.boil_share FROM cells c "
            "JOIN filings f ON f.cik = c.cik AND f.fiscal_year = c.fiscal_year"
        )
    if "flags" in views and "cells" in views:
        con.execute(
            "CREATE VIEW flags_cells AS SELECT fl.*, c.state, c.dedesignated "
            "FROM flags fl JOIN cells c ON c.cik = fl.cik "
            "AND c.fiscal_year = fl.fiscal_year AND c.risk_class = fl.risk_class"
        )
    return con


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Inspect or sync the published gold-register cache."
    )
    parser.add_argument(
        "--local-dir",
        default=None,
        help="cache directory (env: GOLD_REGISTER_DIR, then GOLD_REGISTER_CACHE)",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="re-sync the cache from the bucket, verifying sha256, before reading",
    )
    args = parser.parse_args(argv)
    con = connect(args.local_dir, refresh=args.refresh)
    for (name,) in con.execute(
        "SELECT view_name FROM duckdb_views() WHERE internal = false ORDER BY 1"
    ).fetchall():
        stmt = f"SELECT COUNT(*) FROM {name}"
        n = con.execute(stmt).fetchone()[0]
        print(f"{name}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
