"""Consumer wrapper over the published gold-register catalog.

Reads the published bucket catalog (see register/PUBLISHED.md) and
stands one DuckDB view per catalog relation, plus its join edges.
"""

import json
import os
import urllib.request
from pathlib import Path

import duckdb

HUB_REPO = "open-edgar-sec/derivative-gold-register"
HUB_BASE = "https://huggingface.co/buckets/" + str(Path(HUB_REPO) / "resolve")


def _dataset_dir(local_dir=None):
    if local_dir:
        return local_dir
    cache = Path.home() / ".cache" / "gold-register"
    cache.mkdir(parents=True, exist_ok=True)
    if not (cache / "catalog.json").exists():
        urllib.request.urlretrieve(f"{HUB_BASE}/catalog.json", str(cache / "catalog.json"))
    return cache


def _fetch(base_dir, name):
    path = Path(base_dir) / name
    if not path.exists():
        urllib.request.urlretrieve(f"{HUB_BASE}/{name}", str(path))
    return path


def connect(local_dir=None, memory_limit=None):
    """Return a DuckDB connection with one view per catalog relation."""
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
            path = _fetch(base, rel["file"])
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


if __name__ == "__main__":
    con = connect(os.environ.get("GOLD_REGISTER_DIR") or None)
    for (name,) in con.execute(
        "SELECT view_name FROM duckdb_views() WHERE internal = false ORDER BY 1"
    ).fetchall():
        stmt = f"SELECT COUNT(*) FROM {name}"
        n = con.execute(stmt).fetchone()[0]
        print(f"{name}: {n}")
