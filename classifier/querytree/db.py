"""The fresh database: one DuckDB file, built from zero from the
intake relation set. Schema form is flat throughout; one transaction
lands each append batch entire, under one writer; hashes are
verified only by the verify_hashes verb on demand, never before a read."""
import fcntl
import pathlib

import duckdb

from .store import node_hash

def _q(words):
    """Assemble one SQL statement from its words."""
    return " ".join(words)


DB_NAME = "engine.db"
LOCK_NAME = ".writer.lock"

CHAINS = ("nodes", "constructions", "frontier", "candidates",
          "rounds", "dispatch", "screens", "cells")

BUDGET_KEYS = ("round_node_budget", "ceiling_budget", "pairs_budget",
               "ceiling_beam", "ceiling_depth",
               "ceiling_alpha", "exploration_share",
               "repricing_tenure")
FLOAT_BUDGET_KEYS = ("ceiling_alpha", "exploration_share")

_SCHEMA = (
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'entries(chain', 'VARCHAR,', 'seq', 'BIGINT,', 'entry_hash', 'VARCHAR,', 'prev_hash', 'VARCHAR,', 'kind', 'VARCHAR,', 'form_id', 'VARCHAR,', 'parent', 'VARCHAR,', 'delta', 'VARCHAR,', 'state', 'VARCHAR,', 'candidate', 'VARCHAR,', 'cell', 'VARCHAR,', 'risk_class', 'VARCHAR,', 'bound', 'BOOLEAN,', 'round_text', 'VARCHAR,', 'tick', 'BIGINT,', 'PRIMARY', 'KEY(chain,', 'seq))']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'fields(chain', 'VARCHAR,', 'seq', 'BIGINT,', 'field_id', 'INTEGER,', 'parent_id', 'INTEGER,', 'name', 'VARCHAR,', 'pos', 'INTEGER,', 'vtype', 'VARCHAR,', 'vtext', 'VARCHAR,', 'PRIMARY', 'KEY(chain,', 'seq,', 'field_id))']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'entry_eras(chain', 'VARCHAR,', 'seq', 'BIGINT,', 'pos', 'INTEGER,', 'era', 'VARCHAR)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'chain_stats(chain', 'VARCHAR', 'PRIMARY', 'KEY,', 'entry_count', 'BIGINT,', 'tip', 'VARCHAR)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'latest_cells(cell', 'VARCHAR', 'PRIMARY', 'KEY,', 'seq', 'BIGINT,', 'state', 'VARCHAR,', 'tick', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'candidate_index(entry_hash', 'VARCHAR', 'PRIMARY', 'KEY,', 'seq', 'BIGINT,', 'parent', 'VARCHAR,', 'delta', 'VARCHAR)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'screen_index(candidate', 'VARCHAR', 'PRIMARY', 'KEY,', 'seq', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'spent_by_cell(cell', 'VARCHAR', 'PRIMARY', 'KEY,', 'spent', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'latest_ceiling_price(candidate', 'VARCHAR', 'PRIMARY', 'KEY,', 'seq', 'BIGINT,', 'cell', 'VARCHAR,', 'alpha_pruned', 'BOOLEAN,', 'reentered', 'BOOLEAN,', 'priced_count', 'BIGINT,', 'face_precision', 'DOUBLE,', 'face_recall', 'DOUBLE)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'documents(doc_name', 'VARCHAR,', 'field_id', 'INTEGER,', 'parent_id', 'INTEGER,', 'name', 'VARCHAR,', 'pos', 'INTEGER,', 'vtype', 'VARCHAR,', 'vtext', 'VARCHAR,', 'PRIMARY', 'KEY(doc_name,', 'field_id))']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'era_bands(pos', 'INTEGER,', 'era', 'VARCHAR,', 'min_year', 'BIGINT,', 'max_year', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'width_vocabularies(kind', 'VARCHAR,', 'width', 'BIGINT,', 'PRIMARY', 'KEY(kind,', 'width))']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'hits(pos', 'BIGINT,', 'doc', 'VARCHAR,', 'form_id', 'VARCHAR,', 'gold', 'VARCHAR,', 'body', 'VARCHAR)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'hits_meta(fingerprint', 'VARCHAR,', 'row_count', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'doc_coverage(filing_key', 'VARCHAR', 'PRIMARY', 'KEY,', 'fully_read', 'BOOLEAN,', 'sentence_count', 'BIGINT)']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'hit_cache(batch', 'BIGINT,', 'pos', 'BIGINT,', 'body', 'VARCHAR,', 'source_risk_class', 'VARCHAR,', 'span_start', 'BIGINT,', 'span_end', 'BIGINT,', 'boundary_form', 'VARCHAR,', 'filing_key', 'VARCHAR,', 'source_family', 'VARCHAR,', 'source_stem', 'VARCHAR,', 'PRIMARY', 'KEY(batch,', 'pos))']),
    _q(['CREATE', 'TABLE', 'IF', 'NOT', 'EXISTS', 'counters(name', 'VARCHAR', 'PRIMARY', 'KEY,', 'value', 'BIGINT)']),
)


def db_path(store):
    return pathlib.Path(store) / DB_NAME


def stands(store):
    """Whether the store's database stands."""
    return db_path(store).exists()


def _ensure_schema(conn):
    for stmt in _SCHEMA:
        conn.execute(stmt)


def connect(store, read_only=False):
    """Open a connection to the store's database: inside a writer's
    own process, the writer's registered connection; elsewhere a
    fresh one the caller owns and closes."""
    registered = _CONNS.get(str(db_path(store)))
    if registered is not None:
        return registered
    conn = duckdb.connect(str(db_path(store)), read_only=read_only)
    if not read_only:
        _ensure_schema(conn)
    return conn


_CONNS = {}


def _read_conn(store):
    """(connection, owned) for a read: the writer's registered
    connection when one stands in this process, else a fresh
    read-only connection the caller closes."""
    registered = _CONNS.get(str(db_path(store)))
    if registered is not None:
        return registered, False
    return duckdb.connect(str(db_path(store)), read_only=True), True


def build_fresh(store):
    """Create the database from zero: any standing file is
    removed and the schema is written empty. Sources of record
    load after this, through the Writer and the intake loads."""
    store = pathlib.Path(store)
    store.mkdir(parents=True, exist_ok=True)
    for suffix in ("", ".wal"):
        path = pathlib.Path(str(db_path(store)) + suffix)
        if path.exists():
            path.unlink()
    conn = duckdb.connect(str(db_path(store)))
    try:
        _ensure_schema(conn)
    finally:
        conn.close()


# Flat encoding: every value becomes field rows. A dict or list
# value is a container row whose children carry its members,
# keyed by parent field id plus position.

def _flatten(obj, rows, parent_id=-1, name=None, pos=0):
    field_id = len(rows)
    if isinstance(obj, bool):
        rows.append((field_id, parent_id, name, pos, "b", "1"
                     if obj else "0"))
    elif isinstance(obj, int):
        rows.append((field_id, parent_id, name, pos, "i", str(obj)))
    elif isinstance(obj, float):
        rows.append((field_id, parent_id, name, pos, "f", repr(obj)))
    elif isinstance(obj, str):
        rows.append((field_id, parent_id, name, pos, "s", obj))
    elif obj is None:
        rows.append((field_id, parent_id, name, pos, "n", None))
    elif isinstance(obj, dict):
        rows.append((field_id, parent_id, name, pos, "d", None))
        for i, (key, value) in enumerate(obj.items()):
            _flatten(value, rows, field_id, str(key), i)
    elif isinstance(obj, (list, tuple)):
        rows.append((field_id, parent_id, name, pos, "l", None))
        for i, value in enumerate(obj):
            _flatten(value, rows, field_id, None, i)
    else:
        raise TypeError(f"unflattenable value: {type(obj).__name__}")
    return rows


def _decode(vtype, vtext):
    if vtype == "s":
        return vtext
    if vtype == "i":
        return int(vtext)
    if vtype == "f":
        return float(vtext)
    if vtype == "b":
        return vtext == "1"
    return None


def _reconstruct(rows):
    """Rebuild one record from its field rows, in field order."""
    by_id = {}
    children = {}
    for field_id, parent_id, name, pos, vtype, vtext in rows:
        by_id[field_id] = (name, pos, vtype, vtext)
        children.setdefault(parent_id, []).append(field_id)

    def ordered(field_id):
        return sorted(children.get(field_id, []),
                      key=lambda c: by_id[c][1])

    def build(field_id):
        _name, _pos, vtype, vtext = by_id[field_id]
        if vtype == "d":
            return {by_id[c][0]: build(c) for c in ordered(field_id)}
        if vtype == "l":
            return [build(c) for c in ordered(field_id)]
        return _decode(vtype, vtext)

    kids = ordered(-1)
    if len(kids) == 1:
        return build(kids[0])
    return {by_id[c][0]: build(c) for c in kids}


def _load_fields(conn, table, key_cols, key_vals):
    """Fetch and reconstruct one record from a fields-shaped
    table (`fields` for entries, `documents` for documents)."""
    where = " AND ".join(f"{c}=?" for c in key_cols)
    sql = _q(["SELECT", "field_id,", "parent_id,", "name,", "pos,",
              "vtype,", "vtext", "FROM", table, "WHERE", where,
              "ORDER", "BY", "field_id"])
    rows = conn.execute(sql, key_vals).fetchall()
    if not rows:
        return None
    return _reconstruct(rows)


def _append_rows(conn, table, rows):
    """Bulk-load rows through the table's appender: the one
    fast bulk path DuckDB serves (executemany is not)."""
    if not rows:
        return
    appender = conn.appender(table)
    for row in rows:
        appender.append_row(*row)
    appender.flush()


def _entry_node(conn, chain, seq):
    return _load_fields(conn, "fields", ("chain", "seq"),
                        (chain, seq))


def _extract(chain, node):
    """The typed key columns an entry carries, from its record."""
    def text(key):
        value = node.get(key)
        return value if isinstance(value, str) else None

    tick = node.get("tick")
    return {
        "kind": text("kind"), "form_id": text("form_id"),
        "parent": text("parent"), "delta": text("delta"),
        "state": text("state"), "candidate": text("candidate"),
        "cell": text("cell"), "risk_class": text("risk_class"),
        "bound": node.get("bound") if isinstance(
            node.get("bound"), bool) else None,
        "round_text": str(node["round"]) if "round" in node
        else None,
        "tick": tick if isinstance(tick, int)
        and not isinstance(tick, bool) else None,
    }


def _maintain_state(conn, chain, seq, entry_hash, node):
    """Latest-state relations and write-time aggregates, inside
    the append's own transaction."""
    if chain == "cells" and isinstance(node.get("cell"), str):
        conn.execute(
            _q(['INSERT', 'INTO', 'latest_cells', 'VALUES', '(?,?,?,?)', 'ON', 'CONFLICT(cell)', 'DO', 'UPDATE', 'SET', 'seq=excluded.seq,', 'state=excluded.state,', 'tick=excluded.tick']),
            (node["cell"], seq, node.get("state"),
             node.get("tick") if isinstance(node.get("tick"), int)
             else None))
    elif chain == "candidates":
        conn.execute(
            _q(['INSERT', 'INTO', 'candidate_index', 'VALUES', '(?,?,?,?)', 'ON', 'CONFLICT(entry_hash)', 'DO', 'UPDATE', 'SET', 'seq=excluded.seq']),
            (entry_hash, seq, node.get("parent"), node.get("delta")))
    elif chain == "screens" and isinstance(node.get("candidate"), str):
        conn.execute(
            _q(['INSERT', 'INTO', 'screen_index', 'VALUES', '(?,?)', 'ON', 'CONFLICT(candidate)', 'DO', 'UPDATE', 'SET', 'seq=excluded.seq']),
            (node["candidate"], seq))
        _maintain_spent(conn, node["candidate"])
    elif chain == "dispatch" and node.get("kind") == "ceiling-price" \
            and isinstance(node.get("candidate"), str):
        face = node.get("face") or {}
        conn.execute(
            _q(['INSERT', 'INTO', 'latest_ceiling_price', 'VALUES', '(?,?,?,?,?,?,?,?)', 'ON', 'CONFLICT(candidate)', 'DO', 'UPDATE', 'SET', 'seq=excluded.seq,', 'cell=excluded.cell,', 'alpha_pruned=excluded.alpha_pruned,', 'reentered=excluded.reentered,', 'priced_count=excluded.priced_count,', 'face_precision=excluded.face_precision,', 'face_recall=excluded.face_recall']),
            (node["candidate"], seq, node.get("cell"),
             bool(node.get("alpha_pruned")),
             bool(node.get("reentered")),
             node.get("priced_count") if isinstance(
                 node.get("priced_count"), int) else None,
             face.get("precision") if isinstance(
                 face.get("precision"), (int, float)) else None,
             face.get("recall") if isinstance(
                 face.get("recall"), (int, float)) else None))


def _maintain_spent(conn, candidate_hash):
    """Spent per cell: a screen charges each era cell of the
    screened candidate's parent node, at write time."""
    row = conn.execute(
        "SELECT parent FROM candidate_index WHERE entry_hash=?",
        (candidate_hash,)).fetchone()
    if not row or row[0] is None:
        return
    parent = conn.execute(
        _q(['SELECT', 'seq,', 'risk_class', 'FROM', 'entries', 'WHERE', "chain='nodes'", 'AND', 'form_id=?', 'ORDER', 'BY', 'seq', 'DESC', 'LIMIT', '1']),
        (row[0],)).fetchone()
    if not parent:
        return
    seq, risk_class = parent
    eras = [r[0] for r in conn.execute(
        _q(['SELECT', 'era', 'FROM', 'entry_eras', 'WHERE', "chain='nodes'", 'AND', 'seq=?', 'ORDER', 'BY', 'pos']), (seq,)).fetchall()]
    for era in eras:
        conn.execute(
            _q(['INSERT', 'INTO', 'spent_by_cell', 'VALUES', '(?,?)', 'ON', 'CONFLICT(cell)', 'DO', 'UPDATE', 'SET', 'spent=spent_by_cell.spent', '+', '1']),
            (f"{risk_class}|{era}", 1))


class Writer:
    """The store's one writer: exclusive lock, ordered fold. Appends
    land one transaction per batch; `repairs` stands empty, as the
    crash recovery rule admits no repair act."""

    def __init__(self, store):
        self.store = pathlib.Path(store)
        self.store.mkdir(parents=True, exist_ok=True)
        self.lock = self.store / LOCK_NAME
        self._lock_fh = open(self.lock, "a+")
        try:
            fcntl.flock(self._lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self._lock_fh.close()
            raise SystemExit(f"writer lock held: {self.lock}")
        self.repairs = []
        self._conn = duckdb.connect(str(db_path(self.store)))
        _ensure_schema(self._conn)
        _CONNS[str(db_path(self.store))] = self._conn
        self._stats = {r[0]: (r[1], r[2]) for r in self._conn.execute(
            "SELECT chain, entry_count, tip FROM chain_stats").fetchall()}

    def append(self, chain, node):
        return self.append_many(chain, [node])[0]

    def append_many(self, chain, nodes):
        """Append a batch in one transaction: the batch lands entire
        or not at all. Latest-state maintenance runs per entry inside
        the same transaction."""
        hashes = []
        self._conn.execute("BEGIN TRANSACTION")
        try:
            count, tip = self._stats.get(chain, (0, ""))
            seq, prev = count, tip or ""
            entry_rows, field_rows, era_rows = [], [], []
            for node in nodes:
                entry_hash = node_hash(node)
                cols = _extract(chain, node)
                entry_rows.append(
                    (chain, seq, entry_hash, prev, cols["kind"],
                     cols["form_id"], cols["parent"], cols["delta"],
                     cols["state"], cols["candidate"], cols["cell"],
                     cols["risk_class"], cols["bound"],
                     cols["round_text"], cols["tick"]))
                rows = []
                _flatten(node, rows)
                field_rows += [(chain, seq) + row for row in rows]
                eras = node.get("era_branches")
                if isinstance(eras, list):
                    era_rows += [(chain, seq, i, era)
                                 for i, era in enumerate(eras)
                                 if isinstance(era, str)]
                hashes.append(entry_hash)
                prev = entry_hash
                seq += 1
            _append_rows(self._conn, "entries", entry_rows)
            _append_rows(self._conn, "fields", field_rows)
            _append_rows(self._conn, "entry_eras", era_rows)
            if nodes:
                self._conn.execute(
                    _q(['INSERT', 'INTO', 'chain_stats', 'VALUES', '(?,?,?)', 'ON', 'CONFLICT(chain)', 'DO', 'UPDATE', 'SET', 'entry_count=chain_stats.entry_count', '+', 'excluded.entry_count,', 'tip=excluded.tip']),
                    (chain, len(nodes), prev))
                self._stats[chain] = (seq, prev)
                for i, node in enumerate(nodes):
                    _maintain_state(self._conn, chain, count + i,
                                    hashes[i], node)
            self._conn.execute("COMMIT")
        except Exception:
            self._conn.execute("ROLLBACK")
            raise
        return hashes

    def close(self):
        conn = getattr(self, "_conn", None)
        if conn is not None:
            self._conn = None
            _CONNS.pop(str(db_path(self.store)), None)
            conn.close()
        lock_fh = getattr(self, "_lock_fh", None)
        if lock_fh is not None:
            self._lock_fh = None
            try:
                fcntl.flock(lock_fh, fcntl.LOCK_UN)
            finally:
                lock_fh.close()

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def _write_conn(store):
    """(connection, owned) for a write outside a Writer."""
    registered = _CONNS.get(str(db_path(store)))
    if registered is not None:
        return registered, False
    conn = duckdb.connect(str(db_path(store)))
    _ensure_schema(conn)
    return conn, True
