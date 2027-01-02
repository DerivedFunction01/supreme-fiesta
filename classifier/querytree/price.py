"""PRICE: the interlock reads the operator's hold at fire time.
Under an operator-set hold the stage refuses; past it, it prices per
label over a named basis. The faces are SQL aggregates over the flat
hits relation; Python receives aggregate rows only."""
from . import dbingest
from . import dbread
from . import dbstate
from .db import _q, _read_conn

LABELS = ("ACTIVE_YE", "EXITED_YE", "EXPLICIT_NONE", "NON_MENTION")
POSITIVE = ("ACTIVE_YE", "EXITED_YE")

_GOLD = _q(['WITH', 'gold', 'AS', '(SELECT', 'doc,',
            'arg_max(gold,', 'pos)', 'AS', 'g', 'FROM', 'hits',
            'WHERE', 'gold', 'IS', 'NOT', 'NULL', 'AND', "gold<>''",
            'GROUP', 'BY', 'doc)'])


def _part(col):
    """The DEV/OOS partition of a document column, in SQL: the parity
    form of cells.partition_of. The fixture tests pin this expression
    against partition_of."""
    return _q(['CASE', 'WHEN', 'contains(', "'02468ace',",
               'right(md5(', "'lane14-sep-split:'", '||', col + '),',
               '1))', 'THEN', "'dev'", 'ELSE', "'oos'", 'END'])


def hold_state(store):
    """The operator's hold state for a store, read at fire time
    from the database's operator-state document. Absent means
    open."""
    return dbstate.get_hold(store)


def store_population(store):
    """The store's priced population: its nodes' form ids."""
    return sorted(n["form_id"] for n in dbread.nodes(store))


def price(store, hits_path, node_ids=None):
    """Price nodes over a hits slice, or refuse under the hold.

    Faces are per label: precision is the share of the node's hits
    carrying the label, recall the share of its gold claimed.
    """
    hold = hold_state(store)
    if hold.get("price_mine_hold"):
        return {"state": "refused-held", "basis": hold.get("basis")}
    dbingest.ingest_hits(store, hits_path)
    if node_ids:
        population = "option --node-ids"
    else:
        node_ids = store_population(store)
        population = "store nodes"
    node_ids = list(dict.fromkeys(node_ids))
    fingerprint = dbingest.hits_fingerprint(store)
    faces = _faces(store, node_ids) if node_ids else {}
    degenerate = _degenerate(store)
    config = dbstate.get_config(store)
    return {"state": "priced", "faces": faces,
            "node_population": population,
            "basis": {"frame_fingerprint": fingerprint,
                      "degenerate_documents": degenerate,
                      "bar_slice_match": (
                          fingerprint == config["bar_slice"])
                      if config.get("bar_slice") else None}}


def _degenerate(store):
    conn, owned = _read_conn(store)
    try:
        row = conn.execute(
            _q(['SELECT', 'COUNT(*)', 'FROM', 'hits', 'WHERE',
                'body', 'IS', 'NULL', 'OR', "body=''"])).fetchone()
        return int(row[0])
    finally:
        if owned:
            conn.close()


def _faces(store, node_ids):
    """Every priced node's face, from aggregate passes over the
    hits relation. Gold is the last gold row per document, the
    standing dictionary form expressed as arg_max over pos."""
    marks = ",".join("?" for _ in node_ids)
    in_pop = f"form_id IN ({marks})"
    conn, owned = _read_conn(store)
    try:
        gold_totals = {label: 0 for label in LABELS}
        for g, n in conn.execute(_q([
                _GOLD, 'SELECT', 'g,', 'COUNT(*)', 'FROM', 'gold',
                'GROUP', 'BY', 'g']), ()).fetchall():
            if g in gold_totals:
                gold_totals[g] = int(n)
        claimed = {}
        tp = {}
        for form_id, n in conn.execute(_q([
                'SELECT', 'form_id,', 'COUNT(DISTINCT', 'doc)',
                'FROM', 'hits', 'WHERE', in_pop, 'GROUP', 'BY',
                'form_id']), node_ids).fetchall():
            claimed[form_id] = int(n)
        for form_id, g, n in conn.execute(_q([
                _GOLD, 'SELECT', 'h.form_id,', 'g.g,',
                'COUNT(DISTINCT', 'h.doc)', 'FROM', 'hits', 'h',
                'JOIN', 'gold', 'g', 'ON', 'g.doc=h.doc', 'WHERE',
                'h.' + in_pop, 'GROUP', 'BY', 'h.form_id,', 'g.g']),
                node_ids).fetchall():
            tp[(form_id, g)] = int(n)
        unique = {}
        for form_id, n, u_tp, u_fp in conn.execute(_q([
                _GOLD + ',',
                'shared', 'AS', '(SELECT', 'doc', 'FROM', 'hits',
                'WHERE', in_pop, 'GROUP', 'BY', 'doc', 'HAVING',
                'COUNT(DISTINCT', 'form_id)=1)',
                'SELECT', 'h.form_id,', 'COUNT(DISTINCT', 'h.doc),',
                'COUNT(DISTINCT', 'CASE', 'WHEN', 'g.g', 'IN',
                "('ACTIVE_YE','EXITED_YE')", 'THEN', 'h.doc', 'END),',
                'COUNT(DISTINCT', 'CASE', 'WHEN', 'g.g', 'IS', 'NULL',
                'OR', 'g.g', 'NOT', 'IN',
                "('ACTIVE_YE','EXITED_YE')", 'THEN', 'h.doc', 'END)',
                'FROM', 'hits', 'h', 'JOIN', 'shared', 's', 'ON',
                's.doc=h.doc', 'LEFT', 'JOIN', 'gold', 'g', 'ON',
                'g.doc=h.doc', 'WHERE', 'h.' + in_pop, 'GROUP', 'BY',
                'h.form_id']), node_ids + node_ids).fetchall():
            unique[form_id] = (int(n), int(u_tp), int(u_fp))
        part_pos = {}
        for part, n in conn.execute(_q([
                _GOLD, 'SELECT', _part('g.doc') + ',', 'COUNT(*)',
                'FROM', 'gold', 'g', 'WHERE', 'g.g', 'IN',
                "('ACTIVE_YE','EXITED_YE')", 'GROUP', 'BY', '1']),
                ()).fetchall():
            part_pos[part] = int(n)
        parts = {}
        for form_id, part, n, p_tp in conn.execute(_q([
                _GOLD, 'SELECT', 'h.form_id,', _part('h.doc') + ',',
                'COUNT(DISTINCT', 'h.doc),', 'COUNT(DISTINCT',
                'CASE', 'WHEN', 'g.g', 'IN',
                "('ACTIVE_YE','EXITED_YE')", 'THEN', 'h.doc', 'END)',
                'FROM', 'hits', 'h', 'LEFT', 'JOIN', 'gold', 'g',
                'ON', 'g.doc=h.doc', 'WHERE', 'h.' + in_pop,
                'GROUP', 'BY', 'h.form_id,', '2']),
                node_ids).fetchall():
            parts[(form_id, part)] = (int(n), int(p_tp))
    finally:
        if owned:
            conn.close()
    faces = {}
    for nid in node_ids:
        n_claimed = claimed.get(nid, 0)
        face = {}
        for label in LABELS:
            n_tp = tp.get((nid, label), 0)
            face[label] = {
                "tp": n_tp, "claimed": n_claimed,
                "precision": n_tp / n_claimed if n_claimed else 0.0,
                "recall": n_tp / gold_totals[label]
                if gold_totals[label] else 0.0,
            }
        u_claimed, u_tp, u_fp = unique.get(nid, (0, 0, 0))
        face["unique"] = {"tp": u_tp, "fp": u_fp,
                          "claimed": u_claimed}
        face["partitions"] = {}
        for part in ("dev", "oos"):
            p_claimed, p_tp = parts.get((nid, part), (0, 0))
            p_pos = part_pos.get(part, 0)
            face["partitions"][part] = {
                "claimed": p_claimed, "tp": p_tp,
                "precision": p_tp / p_claimed if p_claimed else 0.0,
                "recall": p_tp / p_pos if p_pos else 0.0}
        faces[nid] = face
    return faces
