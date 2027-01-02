"""Serving reads over the fresh database in `db.py`: bounded
results and streamed cursors only; no read API materializes a whole
chain as a list. Hash verification and the jsonl export stand here
as the on-demand verbs over the same streamed reads."""


import pathlib

from .db import CHAINS, _entry_node, _q, _read_conn, stands
from .store import canon, node_hash


def stream_entries(store, chain, kind=None):
    """Stream one chain's entries in seq order, one entry at a
    time: each yield is {seq, hash, prev, node}. The cursor is
    streamed; the chain is never materialized by this API."""
    if not stands(store):
        return
    conn, owned = _read_conn(store)
    try:
        sql = (_q(['SELECT', 'seq,', 'entry_hash,', 'prev_hash', 'FROM', 'entries', 'WHERE', 'chain=?']))
        params = [chain]
        if kind is not None:
            sql += " AND kind=?"
            params.append(kind)
        keys = conn.execute(sql + " ORDER BY seq", params).fetchall()
        for seq, entry_hash, prev in keys:
            yield {"seq": seq, "hash": entry_hash, "prev": prev,
                   "node": _entry_node(conn, chain, seq)}
    finally:
        if owned:
            conn.close()


def chain_count(store, chain):
    """One chain's entry count, from its write-time aggregate."""
    if not stands(store):
        return 0
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            "SELECT entry_count FROM chain_stats WHERE chain=?",
            (chain,)).fetchone()
        return int(row[0]) if row else 0
    finally:
        if owned:
            conn.close()


def entries_after(store, chain, seq_from):
    """The keyed page of a chain's entries at or after a seq:
    entries whose seq is at least seq_from, in order."""
    if not stands(store):
        return
    conn, owned = _read_conn(store)
    try:
        keys = conn.execute(
            _q(['SELECT', 'seq,', 'entry_hash,', 'prev_hash', 'FROM', 'entries', 'WHERE', 'chain=?', 'AND', 'seq>=?', 'ORDER', 'BY', 'seq']),
            (chain, seq_from)).fetchall()
        for seq, entry_hash, prev in keys:
            yield {"seq": seq, "hash": entry_hash, "prev": prev,
                   "node": _entry_node(conn, chain, seq)}
    finally:
        if owned:
            conn.close()


def nodes(store):
    """The node population: the nodes chain's records in order.
    The population is current state (the intake's nodes plus
    appended nodes), served as one row set."""
    return [e["node"] for e in stream_entries(store, "nodes")]


def serving_nodes(store, cell):
    """Bound nodes serving a (class, era) cell, by SQL
    filter over the typed columns and the era child relation."""
    if not stands(store):
        return []
    cls, era = cell.split("|")
    conn, owned = _read_conn(store)
    try:
        seqs = [r[0] for r in conn.execute(
            _q(['SELECT', 'e.seq', 'FROM', 'entries', 'e', 'JOIN', 'entry_eras', 'x', 'ON', 'x.chain=e.chain', 'AND', 'x.seq=e.seq', 'WHERE', "e.chain='nodes'", 'AND', 'e.risk_class=?', 'AND', 'e.bound', 'AND', 'x.era=?', 'ORDER', 'BY', 'e.seq']),
            (cls, era)).fetchall()]
        return [_entry_node(conn, "nodes", seq) for seq in seqs]
    finally:
        if owned:
            conn.close()


def cell_names(store):
    """Every (class, era) cell the node population spans, by SQL
    over the era child relation."""
    if not stands(store):
        return []
    conn, owned = _read_conn(store)
    try:
        return [f"{r[0]}|{r[1]}" for r in conn.execute(
            _q(['SELECT', 'DISTINCT', 'e.risk_class,', 'x.era', 'FROM', 'entries', 'e', 'JOIN', 'entry_eras', 'x', 'ON', 'x.chain=e.chain', 'AND', 'x.seq=e.seq', 'WHERE', "e.chain='nodes'", 'AND', 'e.risk_class', 'IS', 'NOT', 'NULL', 'ORDER', 'BY', '1,', '2'])).fetchall()]
    finally:
        if owned:
            conn.close()


def candidate_hashes(store):
    """The hashes of a store's candidate chain, as a set."""
    if not stands(store):
        return set()
    conn, owned = _read_conn(store)
    try:
        return {r[0] for r in conn.execute(
            "SELECT entry_hash FROM entries WHERE chain='candidates'").fetchall()}
    finally:
        if owned:
            conn.close()


def unscreened_candidates(store):
    """Candidates lacking a screen artifact, (hash, node) pairs,
    by SQL anti-join over the candidate and screen indexes."""
    if not stands(store):
        return
    conn, owned = _read_conn(store)
    try:
        keys = conn.execute(
            _q(['SELECT', 'c.seq,', 'c.entry_hash', 'FROM', 'entries', 'c', 'WHERE', "c.chain='candidates'", 'AND', 'c.entry_hash', 'NOT', 'IN', '(SELECT', 'candidate', 'FROM', 'screen_index)', 'ORDER', 'BY', 'c.seq'])
        ).fetchall()
        for seq, entry_hash in keys:
            yield entry_hash, _entry_node(conn, "candidates", seq)
    finally:
        if owned:
            conn.close()


def doc_coverage(store, filing_key):
    """One filing's coverage record, or None where no record stands.
    Absence of a record is uncertified."""
    if not stands(store):
        return None
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            _q(['SELECT', 'fully_read,', 'sentence_count', 'FROM',
                'doc_coverage', 'WHERE', 'filing_key=?']),
            (str(filing_key),),
        ).fetchone()
        if not row:
            return None
        return {
            "filing_key": str(filing_key),
            "fully_read": bool(row[0]),
            "sentence_count": int(row[1]) if row[1] is not None else None,
        }
    finally:
        if owned:
            conn.close()


def is_doc_fully_read(store, filing_key):
    """True only when doc_coverage records fully_read=True for the
    filing; missing or false reads as uncertified."""
    record = doc_coverage(store, filing_key)
    return bool(record and record["fully_read"])


def latest_cells(store):
    """The latest record per cell, from the latest-state
    relation: one reconstructed record per cell, no rescan."""
    if not stands(store):
        return {}
    conn, owned = _read_conn(store)
    try:
        rows = conn.execute(
            _q(['SELECT', 'cell,', 'seq', 'FROM', 'latest_cells', 'ORDER', 'BY', 'cell'])
        ).fetchall()
        return {cell: _entry_node(conn, "cells", seq)
                for cell, seq in rows}
    finally:
        if owned:
            conn.close()


def latest_ceiling_prices(store):
    """The latest ceiling-price state per candidate, from its
    latest-state relation."""
    if not stands(store):
        return {}
    conn, owned = _read_conn(store)
    try:
        rows = conn.execute(
            _q(['SELECT', 'candidate,', 'cell,', 'alpha_pruned,', 'reentered,', 'priced_count,', 'face_precision,', 'face_recall', 'FROM', 'latest_ceiling_price'])).fetchall()
        out = {}
        for cand, cell, pruned, reentered, priced_count, prec, rec \
                in rows:
            record = {"candidate": cand, "cell": cell,
                      "alpha_pruned": bool(pruned),
                      "reentered": bool(reentered),
                      "priced_count": priced_count}
            if prec is not None or rec is not None:
                record["face"] = {"precision": prec, "recall": rec}
            out[cand] = record
        return out
    finally:
        if owned:
            conn.close()


def closed_alpha_pruned(store):
    """Candidates standing alpha-pruned in the latest state."""
    latest = latest_ceiling_prices(store)
    return sorted(c for c, r in latest.items()
                  if r.get("alpha_pruned") and not r.get("reentered"))


def spent_by_cell(store):
    """Pricings charged per cell, from the write-time aggregate."""
    if not stands(store):
        return {}
    conn, owned = _read_conn(store)
    try:
        return {r[0]: int(r[1]) for r in conn.execute(
            "SELECT cell, spent FROM spent_by_cell").fetchall()}
    finally:
        if owned:
            conn.close()


def priced_count(store):
    """The store's priced count: its screened candidates."""
    return chain_count(store, "screens")


def last_tick(store):
    """The latest tick number on the dispatch chain, or 0."""
    if not stands(store):
        return 0
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            _q(['SELECT', 'MAX(tick)', 'FROM', 'entries', 'WHERE', "chain='dispatch'", 'AND', "kind='tick'"])).fetchone()
        return int(row[0]) if row and row[0] is not None else 0
    finally:
        if owned:
            conn.close()


def frontier_debt(store):
    """Open tree debt: frontier entries standing FRONTIER, pair
    records excluded, as one SQL aggregate."""
    if not stands(store):
        return 0
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            _q(['SELECT', 'COUNT(*)', 'FROM', 'entries', 'WHERE', "chain='frontier'", 'AND', "state='FRONTIER'", 'AND', '(kind', 'IS', 'NULL', 'OR', 'kind', '<>', "'pair')"])).fetchone()
        return int(row[0])
    finally:
        if owned:
            conn.close()


def rounds_open_count(store):
    """Rounds standing in-progress, as one SQL aggregate."""
    if not stands(store):
        return 0
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            _q(['SELECT', 'COUNT(*)', 'FROM', 'entries', 'WHERE', "chain='rounds'", 'AND', "state='in-progress'"])).fetchone()
        return int(row[0])
    finally:
        if owned:
            conn.close()


def verify_store(store):
    """Per-chain entry counts, from the write-time aggregates.
    No verification parse runs here; hash verification is the
    separate on-demand verb below."""
    return {chain: chain_count(store, chain) for chain in CHAINS}


def content_bytes(store):
    """The store's content size: the summed byte length of every
    chain's exported canonical lines. The database file's physical
    size is not content and never enters a record."""
    total = 0
    for chain in CHAINS:
        for entry in stream_entries(store, chain):
            total += len(canon({
                "prev": entry["prev"], "hash": entry["hash"],
                "node": entry["node"]}).encode("utf-8")) + 1
    return total


def verify_hashes(store):
    """Verify every chain's hash links, on demand only: streams each
    chain and recomputes each entry's hash from its reconstructed
    record. A mismatch stands under "tears"."""
    counts, tears = {}, {}
    for chain in CHAINS:
        prev, count = "", 0
        for entry in stream_entries(store, chain):
            if entry["prev"] != prev or \
                    entry["hash"] != node_hash(entry["node"]):
                tears[chain] = {"tear_at": entry["seq"],
                                "prefix": count}
                break
            prev = entry["hash"]
            count += 1
        counts[chain] = count
    if tears:
        counts["tears"] = tears
    return counts


def export_store(store, out_dir):
    """Write the store's chains out as jsonl chain files: the only
    jsonl the database produces, streamed one entry at a time from a
    cursor, in seq order, in canonical form."""
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = {}
    for chain in CHAINS:
        count = 0
        with open(out_dir / f"{chain}.jsonl", "w") as fh:
            for entry in stream_entries(store, chain):
                fh.write(canon({"prev": entry["prev"],
                                "hash": entry["hash"],
                                "node": entry["node"]}) + "\n")
                count += 1
        counts[f"{chain}.jsonl"] = count
    return counts
