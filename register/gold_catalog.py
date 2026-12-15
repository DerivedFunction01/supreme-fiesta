"""Consumer wrapper over the published gold-register catalog.

The gold register's published home is the Hugging Face bucket
open-edgar-sec/derivative-gold-register (see register/PUBLISHED.md). This
wrapper reads the bucket's catalog.json and stands one DuckDB view per
catalog relation over its Parquet file, plus the catalog's join edges as
convenience views, so consumers query the published relations directly
instead of reading the register store through the lifecycle machinery.

The wrapper reads the catalog, never a hardcoded relation list: additions
land in the new form — new flag rows inside flags, new relations as new
catalog nodes — and an added node is consumable through this wrapper
without a wrapper change.

Usage:
    from register.gold_catalog import connect
    con = connect()                      # hub copy (cached download)
    con = connect("path/to/register")    # a local register directory
    con.execute("SELECT ... FROM cells WHERE risk_class = 'IR'")

Views: one per catalog relation (cells, filings, accession_bridge,
flags, counts), plus cells_filings (cells ⋈ filings) and flags_cells
(flags ⋈ cells) when those relations stand in the catalog. A relation
whose node carries a "files" list instead of a single "file" is a
Parquet shard set: its view reads the shard set entire.
"""

import json
import os
import urllib.request

import duckdb

HUB_REPO = "open-edgar-sec/derivative-gold-register"
HUB_BASE = "https://huggingface.co/buckets/" + HUB_REPO + "/resolve"


def _dataset_dir(local_dir=None):
    if local_dir:
        return local_dir
    cache = os.path.join(os.path.expanduser("~"), ".cache", "gold-register")
    os.makedirs(cache, exist_ok=True)
    if not os.path.exists(os.path.join(cache, "catalog.json")):
        urllib.request.urlretrieve(HUB_BASE + "/catalog.json", os.path.join(cache, "catalog.json"))
    return cache


def _fetch(base_dir, name):
    path = os.path.join(base_dir, name)
    if not os.path.exists(path):
        urllib.request.urlretrieve(HUB_BASE + "/" + name, path)
    return path


def connect(local_dir=None, memory_limit=None):
    """Return a DuckDB connection with one view per catalog relation."""
    base = _dataset_dir(local_dir)
    catalog = json.load(open(os.path.join(base, "catalog.json")))
    con = duckdb.connect()
    con.execute("SET enable_progress_bar=false")
    if memory_limit:
        con.execute(f"SET memory_limit='{memory_limit}'")
    views = {}
    for name, rel in catalog["relations"].items():
        view = name.removesuffix(".parquet")
        if "files" in rel:
            paths = [_fetch(base, shard) for shard in rel["files"]]
            file_list = ", ".join(f"'{p}'" for p in paths)
            con.execute(
                f"CREATE VIEW {view} AS SELECT * FROM read_parquet([{file_list}])"
            )
        else:
            path = _fetch(base, rel["file"])
            con.execute(f"CREATE VIEW {view} AS SELECT * FROM read_parquet('{path}')")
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
        n = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"{name}: {n}")
