"""Operator state and build-time tables for the store: documents in
the same flat fields form as entries, with the budget and hold verbs
over the config and hold documents. All of it rides the store core
in `db.py` for connections and the flat encoding."""


import json
import pathlib

from .db import (BUDGET_KEYS, FLOAT_BUDGET_KEYS, _append_rows,
                 _flatten, _load_fields, _q, _read_conn,
                 _write_conn, stands)


def set_document(store, name, obj):
    """Replace one document entire, in one transaction."""
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM documents WHERE doc_name=?",
                         (name,))
            rows = []
            _flatten(obj, rows)
            _append_rows(conn, "documents",
                         [(name,) + row for row in rows])
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()


def get_document(store, name, default=None):
    """One document's reconstructed value, or the default."""
    if not stands(store):
        return default
    conn, owned = _read_conn(store)
    try:
        doc = _load_fields(conn, "documents", ("doc_name",), (name,))
        return default if doc is None else doc
    finally:
        if owned:
            conn.close()


def delete_document(store, name):
    conn, owned = _write_conn(store)
    try:
        conn.execute("DELETE FROM documents WHERE doc_name=?",
                     (name,))
    finally:
        if owned:
            conn.close()


def read_budgets(store):
    """Every budget the engine reads, at its standing value."""
    config = get_document(store, "config") or {}
    return {
        "round_node_budget": config.get("round_node_budget", 50),
        "ceiling_budget": config.get("ceiling_budget", 10000),
        "pairs_budget": config.get("pairs_budget")
                        or config.get("round_node_budget", 50),
        "ceiling_beam": config.get("ceiling_beam", 1),
        "ceiling_depth": config.get("ceiling_depth", 0),
        "ceiling_alpha": config.get("ceiling_alpha", 0),
        "exploration_share": float(config.get("exploration_share", 0)),
        "repricing_tenure": config.get("repricing_tenure"),
    }


def set_budget(store, key, value):
    """Set one operator budget in the store's config document.
    Budgets are operator state: the verbs read them at fire
    time, so a raised bound serves from the next launch."""
    if key not in BUDGET_KEYS:
        raise ValueError(f"unknown budget: {key}")
    config = get_document(store, "config") or {}
    if key in FLOAT_BUDGET_KEYS:
        config[key] = float(value)
    else:
        config[key] = int(value)
    set_document(store, "config", config)
    return read_budgets(store)


def get_config(store):
    """The store's config document, as a dict."""
    return get_document(store, "config") or {}


def set_config_value(store, key, value):
    config = get_config(store)
    config[key] = value
    set_document(store, "config", config)
    return config


def get_hold(store):
    """The operator's hold state, read at fire time. Absent
    means open."""
    doc = get_document(store, "hold")
    if doc is None:
        return {"price_mine_hold": False,
                "basis": "no operator hold set"}
    return doc


def set_hold(store, basis):
    doc = {"price_mine_hold": True, "basis": basis}
    set_document(store, "hold", doc)
    return doc


def clear_hold(store):
    delete_document(store, "hold")


def get_fixtures(store):
    """The store's fixture sentences, in intake order."""
    doc = get_document(store, "fixtures") or {}
    return doc.get("sentences") or []


def load_era_bands(store, bands):
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM era_bands")
            _append_rows(conn, "era_bands",
                         [(i, b["era"], b.get("min_year"),
                           b.get("max_year"))
                          for i, b in enumerate(bands)])
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()


def era_bands(store):
    """The era bands: the store's build-time table, or the
    programme era rule in build.py for a store that predates
    the table."""
    rows = []
    if stands(store):
        conn, owned = _read_conn(store)
        try:
            rows = conn.execute(
                _q(['SELECT', 'era,', 'min_year,', 'max_year', 'FROM', 'era_bands', 'ORDER', 'BY', 'pos'])).fetchall()
        finally:
            if owned:
                conn.close()
    if not rows:
        from . import build as build_mod
        return build_mod.load_era_bands()
    bands = []
    for era, min_year, max_year in rows:
        band = {"era": era}
        if min_year is not None:
            band["min_year"] = min_year
        if max_year is not None:
            band["max_year"] = max_year
        bands.append(band)
    return bands


def load_width_vocabularies(store, data):
    conn, owned = _write_conn(store)
    try:
        conn.execute("BEGIN TRANSACTION")
        try:
            conn.execute("DELETE FROM width_vocabularies")
            rows = []
            for kind, key in (("between", "between_widths"),
                              ("near", "near_widths"),
                              ("governing", "governing_widths")):
                rows += [(kind, w) for w in data.get(key) or []]
            _append_rows(conn, "width_vocabularies", rows)
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    finally:
        if owned:
            conn.close()


def width_vocabularies(store):
    """The store's width vocabularies, as attested sets. A store
    with no table reads the list set's window forms."""
    out = {"between": set(), "near": set(), "governing": set()}
    if stands(store):
        conn, owned = _read_conn(store)
        try:
            for kind, width in conn.execute(
                    "SELECT kind, width FROM width_vocabularies").fetchall():
                out[kind].add(width)
        finally:
            if owned:
                conn.close()
    if not out["between"] and not out["near"]:
        data = json.loads((pathlib.Path(__file__).parent / "lists"
                           / "windows.json").read_text())
        return {"between": set(data["between_widths"]),
                "near": set(data["near_widths_ranked_strictest_first"]),
                "governing": set(data.get("governing_widths") or [])}
    return out


def governing_widths(store):
    """The governing width vocabulary, sorted, for measure."""
    return sorted(width_vocabularies(store)["governing"])
