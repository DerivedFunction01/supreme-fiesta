"""Thin read-only DuckDB analytical query helper for Fiesta (SCHEMA.md §13).

DuckDB is single-writer and therefore is never used for concurrent transactional
state mutations — SQLite WAL (classifier/state_store.py) remains the primary
transactional store for rounds, jobs, proposals, and slice metrics.

This module exposes read-only analytical helpers over:
- Parquet shards (gold register, EDGAR shards, screening tables)
- Exported JSONL ledger snapshots (classifier/rounds/ledger.jsonl)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

try:
    import duckdb as _duckdb  # type: ignore[import-not-found]
except Exception:  # pragma: no cover - optional dependency
    _duckdb = None


def is_duckdb_available() -> bool:
    """Return True if the duckdb package is importable in this environment."""
    return _duckdb is not None


def duckdb_version() -> Optional[str]:
    """Return installed DuckDB version string, or None if unavailable."""
    if _duckdb is None:
        return None
    return str(getattr(_duckdb, "__version__", "unknown"))


def _require_duckdb() -> Any:
    if _duckdb is None:
        raise RuntimeError(
            "duckdb is not installed; install duckdb for read-only analytical queries"
        )
    return _duckdb


def _rows_to_dicts(cursor: Any) -> List[Dict[str, Any]]:
    cols = [desc[0] for desc in (cursor.description or ())]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def _sql_quote_path(path: Path | str) -> str:
    return "'" + str(path).replace("'", "''") + "'"


def query_parquet(
    parquet_path: Path | str,
    sql: str = "SELECT * FROM data",
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Run a read-only SQL query over a Parquet file or glob aliased as `data`."""
    ddb = _require_duckdb()
    conn = ddb.connect(database=":memory:")
    try:
        conn.execute(
            f"CREATE VIEW data AS SELECT * FROM read_parquet({_sql_quote_path(parquet_path)})"
        )
        stmt = sql.strip().rstrip(";")
        if limit is not None:
            stmt = f"SELECT * FROM ({stmt}) AS _q LIMIT {int(limit)}"
        cur = conn.execute(stmt)
        return _rows_to_dicts(cur)
    finally:
        conn.close()


def query_jsonl(
    jsonl_path: Path | str,
    sql: str = "SELECT * FROM data",
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Run a read-only SQL query over an exported JSONL snapshot aliased as `data`."""
    ddb = _require_duckdb()
    conn = ddb.connect(database=":memory:")
    try:
        conn.execute(
            "CREATE VIEW data AS SELECT * FROM read_json_auto("
            f"{_sql_quote_path(jsonl_path)}, format='newline_delimited')"
        )
        stmt = sql.strip().rstrip(";")
        if limit is not None:
            stmt = f"SELECT * FROM ({stmt}) AS _q LIMIT {int(limit)}"
        cur = conn.execute(stmt)
        return _rows_to_dicts(cur)
    finally:
        conn.close()


def summarize_parquet(parquet_path: Path | str) -> Dict[str, Any]:
    """Return row count and column schema for a Parquet file or glob."""
    ddb = _require_duckdb()
    conn = ddb.connect(database=":memory:")
    try:
        quoted = _sql_quote_path(parquet_path)
        conn.execute(f"CREATE VIEW data AS SELECT * FROM read_parquet({quoted})")
        row_count = int(conn.execute("SELECT COUNT(*) FROM data").fetchone()[0])
        schema_rows = conn.execute("DESCRIBE data").fetchall()
        columns = [{"name": str(r[0]), "type": str(r[1])} for r in schema_rows]
        return {
            "path": str(parquet_path),
            "row_count": row_count,
            "columns": columns,
        }
    finally:
        conn.close()


def summarize_ledger_jsonl(
    jsonl_path: Path | str = Path("classifier/rounds/ledger.jsonl"),
) -> Dict[str, Any]:
    """Return fast cross-round summary over an exported JSONL ledger snapshot."""
    ddb = _require_duckdb()
    conn = ddb.connect(database=":memory:")
    try:
        quoted = _sql_quote_path(jsonl_path)
        conn.execute(
            f"CREATE VIEW data AS SELECT * FROM read_json_auto({quoted}, format='newline_delimited')"
        )
        row_count = int(conn.execute("SELECT COUNT(*) FROM data").fetchone()[0])
        round_rows = conn.execute("SELECT round_id FROM data ORDER BY round_id").fetchall()
        round_ids = [str(r[0]) for r in round_rows]
        schema_rows = conn.execute("DESCRIBE data").fetchall()
        return {
            "path": str(jsonl_path),
            "row_count": row_count,
            "round_ids": round_ids,
            "columns": [str(r[0]) for r in schema_rows],
        }
    finally:
        conn.close()


def _main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only DuckDB analytical helper for Fiesta Parquet shards and JSONL snapshots"
    )
    parser.add_argument("--status", action="store_true", help="Print DuckDB availability and version")
    parser.add_argument("--parquet", help="Parquet file or glob to inspect/query")
    parser.add_argument("--jsonl", help="Exported JSONL ledger snapshot to inspect/query")
    parser.add_argument("--sql", default="SELECT * FROM data", help="Read-only SQL query over `data` view")
    parser.add_argument("--limit", type=int, help="Optional row limit for --sql")
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.status:
        print(
            json.dumps(
                {
                    "duckdb_available": is_duckdb_available(),
                    "duckdb_version": duckdb_version(),
                }
            )
        )
        return 0
    if args.parquet is not None:
        if args.sql == "SELECT * FROM data" and args.limit is None:
            print(json.dumps(summarize_parquet(args.parquet), indent=2))
        else:
            print(json.dumps(query_parquet(args.parquet, args.sql, args.limit), indent=2, default=str))
        return 0
    if args.jsonl is not None:
        if args.sql == "SELECT * FROM data" and args.limit is None:
            print(json.dumps(summarize_ledger_jsonl(args.jsonl), indent=2))
        else:
            print(json.dumps(query_jsonl(args.jsonl, args.sql, args.limit), indent=2, default=str))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(_main())
