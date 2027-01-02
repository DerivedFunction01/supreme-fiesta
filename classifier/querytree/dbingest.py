"""Sources of record load into the fresh database. The intake
relation set is built from the compiled list set and the consumer's
hit store, never from seed content. Jsonl is read here, once, at
build or intake, and nowhere else in the engine paths."""


import json
import pathlib

from . import build as build_mod
from .db import _append_rows, _q, _read_conn, _write_conn, stands
from .dbstate import (load_era_bands, load_width_vocabularies,
                      set_document)
from .store import canon, sha

LISTS_DIR = pathlib.Path(__file__).parent / "lists"


def read_jsonl_rows(path):
    """Parse a jsonl source file into row dicts. This is the
    ingest reader: build-time and intake loads only."""
    return [json.loads(line) for line in
            pathlib.Path(path).read_text().splitlines()
            if line.strip()]


def list_set_identity(lists_dir=None):
    """The compiled list set's identity, from its manifest."""
    lists_dir = pathlib.Path(lists_dir or LISTS_DIR)
    manifest = json.loads((lists_dir / "manifest.json").read_text())
    identity = manifest.get("set_hash")
    if not identity:
        raise ValueError("list set manifest carries no set_hash")
    return identity


def load_list_tables(store, lists_dir=None):
    """Load the list set's tables and documents at init, from the
    list data. Returns the list-set identity."""
    lists_dir = pathlib.Path(lists_dir or LISTS_DIR)
    identity = list_set_identity(lists_dir)
    load_era_bands(store, build_mod.load_era_bands())
    windows = json.loads((lists_dir / "windows.json").read_text())
    load_width_vocabularies(store, {
        "between_widths": windows.get("between_widths") or [],
        "near_widths": windows.get(
            "near_widths_ranked_strictest_first") or [],
        "governing_widths": windows.get("governing_widths") or [],
    })
    for doc_name, file_name in (
            ("strictness_ordering", "strictness.json"),
            ("open_slots", "slots.json")):
        set_document(store, doc_name, json.loads(
            (lists_dir / file_name).read_text()))
    markers_path = lists_dir / "section_markers.json"
    if markers_path.exists():
        set_document(store, "section_markers", json.loads(
            markers_path.read_text()))
    set_document(store, "context_sets",
                 {"sets": {}, "source": "list set context terms"})
    return identity


def _hit_row_values(row):
    return (_text(row.get("filing_key") or row.get("doc")),
            _text(row.get("entry_id") or row.get("form_id")),
            _text(row.get("gold")), _text(row.get("body")))


def ingest_hit_rows(store, rows):
    """Load hit rows already read through the consumer into the
    hits table. Returns the rows' fingerprint. The engine's
    legs then read the table, never the source."""
    rows = list(rows)
    fingerprint = sha(canon(rows))
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM hits")
            conn.execute("DELETE FROM hits_meta")
            _append_rows(conn, "hits",
                         [(i,) + _hit_row_values(r)
                          for i, r in enumerate(rows)])
            conn.execute("INSERT INTO hits_meta VALUES (?,?)",
                         (fingerprint, len(rows)))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()
    return fingerprint


def ingest_coverage_rows(store, rows):
    """Load per-document coverage rows into doc_coverage, keyed by
    filing_key. Duplicate keys collapse to the last row seen."""
    rows = list(rows)
    by_key = {}
    for r in rows:
        key = _text(r.get("filing_key"))
        if key is None:
            continue
        count = r.get("sentence_count")
        by_key[key] = (
            key,
            bool(r.get("fully_read", False)),
            int(count) if count is not None else None,
        )
    fingerprint = sha(canon(rows))
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM doc_coverage")
            _append_rows(
                conn, "doc_coverage",
                [by_key[k] for k in sorted(by_key)],
            )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()
    return fingerprint


def ingest_hit_store(store, hit_root, corpus_identity,
                     list_set_identity, cache_root):
    """Load the consumer's hit store for one pair identity into the
    hits and doc_coverage tables, through the consumer's pinned read
    form. A pre-cure root with no coverage relation leaves
    doc_coverage empty."""
    from corpus.consumer import store as consumer_store

    rows = consumer_store.read_local(
        hit_root, corpus_identity, list_set_identity, cache_root)
    coverage_rows = consumer_store.read_local_coverage(
        hit_root, corpus_identity, list_set_identity, cache_root)
    fingerprint = ingest_hit_rows(store, rows)
    ingest_coverage_rows(store, coverage_rows)
    record = {
        "corpus_identity": corpus_identity,
        "list_set_identity": list_set_identity,
        "rows": len(rows),
        "coverage_rows": len(coverage_rows),
        "fingerprint": fingerprint,
    }
    set_document(store, "hit_store", record)
    return record


def ingest_hits(store, hits_path):
    """Load a supplied hits source into the hits table, once per
    distinct source content. Returns the source fingerprint.
    The engine's legs then read the table, never the file."""
    text = pathlib.Path(hits_path).read_text()
    fingerprint = sha(text)
    if stands(store):
        conn, owned = _read_conn(store)
        try:
            row = conn.execute(
                "SELECT fingerprint FROM hits_meta").fetchone()
            if row and row[0] == fingerprint:
                return fingerprint
        finally:
            if owned:
                conn.close()
    rows = [json.loads(line) for line in text.splitlines()
            if line.strip()]
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM hits")
            conn.execute("DELETE FROM hits_meta")
            _append_rows(conn, "hits",
                         [(i, _text(r.get("doc")),
                           _text(r.get("form_id")),
                           _text(r.get("gold")), _text(r.get("body")))
                          for i, r in enumerate(rows)])
            conn.execute("INSERT INTO hits_meta VALUES (?,?)",
                         (fingerprint, len(rows)))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()
    return fingerprint


def _text(value):
    return None if value is None else str(value)


def hits_fingerprint(store):
    if not stands(store):
        return None
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            "SELECT fingerprint FROM hits_meta").fetchone()
        return row[0] if row else None
    finally:
        if owned:
            conn.close()


def stream_hits(store):
    """Stream the loaded hits rows, in source order."""
    if not stands(store):
        return
    conn, owned = _read_conn(store)
    try:
        cursor = conn.execute(
            _q(['SELECT', 'doc,', 'form_id,', 'gold,', 'body', 'FROM', 'hits', 'ORDER', 'BY', 'pos']))
        while True:
            rows = cursor.fetchmany(256)
            if not rows:
                break
            for doc, form_id, gold, body in rows:
                yield {"doc": doc, "form_id": form_id,
                       "gold": gold, "body": body}
    finally:
        if owned:
            conn.close()


def stage_hit_cache(store, candidates):
    """Stage one batch of hit-cache candidates into the hit_cache
    table, in one transaction. Returns the batch id. The batch is a
    build-time or intake load, never a file."""
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            row = conn.execute(
                "SELECT value FROM counters WHERE name='hit_cache'"
            ).fetchone()
            batch = (row[0] if row else 0) + 1
            conn.execute(
                _q(['INSERT', 'INTO', 'counters', 'VALUES', "('hit_cache',?)", 'ON', 'CONFLICT(name)', 'DO', 'UPDATE', 'SET', 'value=excluded.value']), (batch,))
            _append_rows(conn, "hit_cache",
                         [(batch, i, c.get("body"),
                           c.get("source_risk_class"),
                           *_span(c.get("span")),
                           c.get("boundary_form"),
                           c.get("filing_key"),
                           c.get("source_family"),
                           c.get("source_stem"))
                          for i, c in enumerate(candidates)])
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()
    return batch


def _span(span):
    if isinstance(span, (list, tuple)) and len(span) >= 2:
        return int(span[0]), int(span[1])
    return None, None


def hit_cache_candidates(store, batch=None):
    """Staged hit-cache candidates as dicts, in staged order.
    With no batch named, every staged batch serves, in order."""
    if not stands(store):
        return []
    conn, owned = _read_conn(store)
    try:
        sql = (_q(['SELECT', 'body,', 'source_risk_class,', 'span_start,', 'span_end,', 'boundary_form,', 'filing_key,', 'source_family,', 'source_stem', 'FROM', 'hit_cache']))
        params = []
        if batch is not None:
            sql += " WHERE batch=?"
            params.append(batch)
        rows = conn.execute(sql + " ORDER BY batch, pos",
                            params).fetchall()
        out = []
        for body, cls, span_start, span_end, boundary, key, \
                family, stem in rows:
            cand = {}
            if body is not None:
                cand["body"] = body
            if cls is not None:
                cand["source_risk_class"] = cls
            if span_start is not None:
                cand["span"] = [span_start, span_end]
            if boundary is not None:
                cand["boundary_form"] = boundary
            if key is not None:
                cand["filing_key"] = key
            if family is not None:
                cand["source_family"] = family
            if stem is not None:
                cand["source_stem"] = stem
            out.append(cand)
        return out
    finally:
        if owned:
            conn.close()
