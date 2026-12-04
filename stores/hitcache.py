"""The hit cache store: harvested leaf postings, cached once.

One DuckDB database holding, per (leaf, source, snapshot), the
document-grain postings a harvest produced — so boolean combinations
of already-harvested leaves are merges over the cache, never another
fire. Postings sit at the finest grain (one row per leaf x document,
document attributes carried on the row), and form / date / file_type
restrictions compile to predicates over the posting rows.

Sources are the strings "efts" and "regex", and they are different
instruments: an EFTS posting and a regex posting for the same leaf
are never interchangeable. Only the regex source carries positions,
so only regex rows enter `spans`; the store refuses span rows for
source "efts" outright — an EFTS NEAR is not reconstructible from
postings and must never degrade silently to co-occurrence.

`universe` holds the snapshot's document set, the domain a unary
NOT complements against.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import duckdb

SOURCES = ("efts", "regex")

_POSTING_COLUMNS = (
    "leaf_id",
    "source",
    "snapshot_id",
    "doc_id",
    "adsh",
    "cik",
    "file_date",
    "form_doc",
    "file_type",
)
_SPAN_COLUMNS = ("leaf_id", "source", "snapshot_id", "doc_id", "start_tok", "end_tok")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS postings (
    leaf_id VARCHAR NOT NULL,
    source VARCHAR NOT NULL,
    snapshot_id VARCHAR NOT NULL,
    doc_id VARCHAR NOT NULL,
    adsh VARCHAR,
    cik VARCHAR,
    file_date DATE,
    form_doc VARCHAR,
    file_type VARCHAR
);
CREATE TABLE IF NOT EXISTS spans (
    leaf_id VARCHAR NOT NULL,
    source VARCHAR NOT NULL,
    snapshot_id VARCHAR NOT NULL,
    doc_id VARCHAR NOT NULL,
    start_tok BIGINT NOT NULL,
    end_tok BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS leaves (
    leaf_id VARCHAR NOT NULL,
    expression VARCHAR NOT NULL,
    source VARCHAR NOT NULL,
    snapshot_id VARCHAR NOT NULL,
    harvested_at TIMESTAMP NOT NULL,
    hit_count BIGINT NOT NULL,
    PRIMARY KEY (leaf_id, source, snapshot_id)
);
CREATE TABLE IF NOT EXISTS universe (
    snapshot_id VARCHAR NOT NULL,
    doc_id VARCHAR NOT NULL,
    PRIMARY KEY (snapshot_id, doc_id)
);
"""


def _check_source(source: str) -> None:
    if source not in SOURCES:
        raise ValueError(f"unknown source: {source!r} (expected one of {SOURCES})")


def _as_timestamp(value: str | datetime) -> datetime:
    """Coerce a harvest stamp to a datetime: a datetime passes
    through; an ISO-8601 string is parsed. Anything else is a
    ValueError from the parser — a stamp is never stored untyped."""
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)


def _posting_row(row: Mapping[str, Any] | Sequence[Any]) -> tuple[Any, ...]:
    if isinstance(row, Mapping):
        return tuple(row.get(column) for column in _POSTING_COLUMNS)
    values = tuple(row)
    if len(values) != len(_POSTING_COLUMNS):
        raise ValueError(f"posting row needs {len(_POSTING_COLUMNS)} fields: {row!r}")
    return values


def _span_row(row: Mapping[str, Any] | Sequence[Any]) -> tuple[Any, ...]:
    if isinstance(row, Mapping):
        return tuple(row[column] for column in _SPAN_COLUMNS)
    values = tuple(row)
    if len(values) != len(_SPAN_COLUMNS):
        raise ValueError(f"span row needs {len(_SPAN_COLUMNS)} fields: {row!r}")
    return values


class HitCache:
    """A DuckDB-backed cache of harvested leaf postings.

    Create or open at a filesystem path, or at ":memory:" for an
    ephemeral cache. All reads are sorted: postings by doc_id, spans
    by (doc_id, start_tok) — the merge evaluators rely on it.
    """

    def __init__(self, path: str | Path = ":memory:") -> None:
        self._con = duckdb.connect(str(path))
        self._con.execute(_SCHEMA)

    def close(self) -> None:
        self._con.close()

    def __enter__(self) -> HitCache:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # -- writes -----------------------------------------------------

    def register_leaf(
        self,
        leaf_id: str,
        expression: str,
        source: str,
        snapshot_id: str,
        harvested_at: str | datetime,
        hit_count: int,
    ) -> None:
        """Record (or refresh) one harvested leaf set. The stamp is
        stored as a typed TIMESTAMP; pass a datetime or an ISO-8601
        string."""
        _check_source(source)
        stamp = _as_timestamp(harvested_at)
        self._con.execute(
            """
            INSERT INTO leaves VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (leaf_id, source, snapshot_id) DO UPDATE SET
                expression = excluded.expression,
                harvested_at = excluded.harvested_at,
                hit_count = excluded.hit_count
            """,
            [leaf_id, expression, source, snapshot_id, stamp, hit_count],
        )

    def add_postings(self, rows: Iterable[Mapping[str, Any] | Sequence[Any]]) -> None:
        """Append document-grain posting rows (mappings keyed by the
        postings column names, or sequences in column order)."""
        values = [_posting_row(row) for row in rows]
        for value in values:
            _check_source(str(value[1]))
        if values:
            self._con.executemany(
                "INSERT INTO postings VALUES (?, ?, ?, ?, ?, ?, CAST(? AS DATE), ?, ?)",
                values,
            )

    def add_spans(self, rows: Iterable[Mapping[str, Any] | Sequence[Any]]) -> None:
        """Append span rows. Regex source only: a span row for
        source "efts" is refused — EFTS postings carry no positions
        and never enter `spans`."""
        values = [_span_row(row) for row in rows]
        for value in values:
            _check_source(str(value[1]))
            if value[1] == "efts":
                raise ValueError(
                    "span rows are regex-source only; EFTS postings carry no positions"
                )
        if values:
            self._con.executemany("INSERT INTO spans VALUES (?, ?, ?, ?, ?, ?)", values)

    def set_universe(self, snapshot_id: str, doc_ids: Iterable[str]) -> None:
        """Replace the snapshot's universe document set."""
        self._con.execute("DELETE FROM universe WHERE snapshot_id = ?", [snapshot_id])
        values = [(snapshot_id, doc_id) for doc_id in doc_ids]
        if values:
            self._con.executemany("INSERT INTO universe VALUES (?, ?)", values)

    # -- reads ------------------------------------------------------

    def leaf_status(self, leaf_id: str, source: str, snapshot_id: str) -> int | None:
        """The leaf set's hit count, or None — a cache miss."""
        row = self._con.execute(
            "SELECT hit_count FROM leaves "
            "WHERE leaf_id = ? AND source = ? AND snapshot_id = ?",
            [leaf_id, source, snapshot_id],
        ).fetchone()
        return None if row is None else int(row[0])

    def registered_sources(self, leaf_id: str, snapshot_id: str) -> tuple[str, ...]:
        """Every source the leaf is registered under for the
        snapshot, sorted — the compiler's provenance lookup."""
        rows = self._con.execute(
            "SELECT DISTINCT source FROM leaves "
            "WHERE leaf_id = ? AND snapshot_id = ? ORDER BY source",
            [leaf_id, snapshot_id],
        ).fetchall()
        return tuple(str(row[0]) for row in rows)

    def leaf_info(
        self, leaf_id: str, source: str, snapshot_id: str
    ) -> dict[str, Any] | None:
        """The leaf's registration row (expression, harvested_at as
        a datetime, hit_count), or None if the leaf is not in the
        cache for that source and snapshot."""
        row = self._con.execute(
            "SELECT expression, harvested_at, hit_count FROM leaves "
            "WHERE leaf_id = ? AND source = ? AND snapshot_id = ?",
            [leaf_id, source, snapshot_id],
        ).fetchone()
        if row is None:
            return None
        return {
            "leaf_id": leaf_id,
            "source": source,
            "snapshot_id": snapshot_id,
            "expression": str(row[0]),
            "harvested_at": row[1],
            "hit_count": int(row[2]),
        }

    def fetch_postings(
        self,
        leaf_id: str,
        source: str,
        snapshot_id: str,
        filters: Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """The leaf's posting rows, sorted by doc_id. `filters`
        predicates are pushed into the SQL WHERE: "form_doc" and
        "file_type" (a value, or a list of values), and the inclusive
        date range "file_date_min" / "file_date_max"."""
        clauses = ["leaf_id = ?", "source = ?", "snapshot_id = ?"]
        params: list[Any] = [leaf_id, source, snapshot_id]
        for key in ("form_doc", "file_type"):
            if filters and key in filters:
                value = filters[key]
                if isinstance(value, (list, tuple, set)):
                    options = sorted(str(v) for v in value)
                    marks = ", ".join("?" for _ in options)
                    clauses.append(f"{key} IN ({marks})")
                    params.extend(options)
                else:
                    clauses.append(f"{key} = ?")
                    params.append(str(value))
        if filters and "file_date_min" in filters:
            clauses.append("file_date >= CAST(? AS DATE)")
            params.append(str(filters["file_date_min"]))
        if filters and "file_date_max" in filters:
            clauses.append("file_date <= CAST(? AS DATE)")
            params.append(str(filters["file_date_max"]))
        sql = (
            "SELECT leaf_id, source, snapshot_id, doc_id, adsh, cik, "
            "file_date, form_doc, file_type FROM postings "
            f"WHERE {' AND '.join(clauses)} ORDER BY doc_id"
        )
        cursor = self._con.execute(sql, params)
        names = [col[0] for col in cursor.description]
        return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]

    def fetch_spans(
        self, leaf_id: str, source: str, snapshot_id: str
    ) -> list[tuple[str, int, int]]:
        """The leaf's spans as (doc_id, start_tok, end_tok), sorted
        by (doc_id, start_tok)."""
        rows = self._con.execute(
            "SELECT doc_id, start_tok, end_tok FROM spans "
            "WHERE leaf_id = ? AND source = ? AND snapshot_id = ? "
            "ORDER BY doc_id, start_tok",
            [leaf_id, source, snapshot_id],
        ).fetchall()
        return [(str(doc), int(start), int(end)) for doc, start, end in rows]

    def universe(self, snapshot_id: str) -> list[str]:
        """The snapshot's universe document set, sorted."""
        rows = self._con.execute(
            "SELECT doc_id FROM universe WHERE snapshot_id = ? ORDER BY doc_id",
            [snapshot_id],
        ).fetchall()
        return [str(row[0]) for row in rows]
