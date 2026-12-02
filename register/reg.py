#!/usr/bin/env python3
"""Register CLI — the gold register's working store and sync surface.

The register's state lives in one DuckDB database at a canonical path
(register/register.duckdb beside this file's repo root, overridable with
REG_DB). Lanes never grep a checkout for register state again: every
question and every append goes through this CLI against the one store.

    reg.py import                 build/rebuild the store from knowns.csv
                                  (bulk load in one transaction, under
                                  the store lock)
    reg.py export                 write knowns.csv back from the store
    reg.py check CIK FY           register + claim state for one filing
    reg.py claim CIK FY --lane N  atomic claim; first claim wins
    reg.py audit-claim CIK FY --lane N
                                  claim a REGISTERED filing for a blind
                                  audit read; prints no register states
    reg.py authorize-completion CIK FY --basis TEXT
                                  lane 13 only: authorize one completion
                                  claim of a fully decided key whose
                                  heads were decided on an incomplete
                                  document set (document-set debt)
    reg.py blind-check CIK FY     claim state only; never prints states
    reg.py release CIK FY         drop a claim without depositing
    reg.py deposit FILE           validate + append one deposit file
    reg.py census                 era x class counts of current states
    reg.py open-head              residue filings neither registered nor claimed
    reg.py commission-list [--limit N]
                                  emit commissionable packet keys: no
                                  register rows, unclaimed, and
                                  accession-clean (the packet face's
                                  accession not decided under any
                                  key), in claim order

Entries are append-only events; the current state is the latest event
per (cik, fiscal_year, risk_class) — the supersession-chain semantics
knowns.csv carries by file order. The CSV stays the tracked artifact:
export reproduces it, and import rebuilds the store from it, so the
published repo carries everything needed (this CLI, the schema below,
and the CSVs) with no binary in git.

Deposit validation is the register's door: schema, state enum, and
payload form are checked before append, and a filing already in the
register is refused unless the deposit is an explicit supersession.
"""
import csv
import fcntl
import json
import os
import re
import sys

try:
    import duckdb
except ImportError:  # re-exec into the workspace venv that carries duckdb
    venv = os.path.expanduser("~/workspace/edgar-sec/.venv")
    venv_py = os.path.join(venv, "bin", "python")
    if os.path.exists(venv_py) and os.path.realpath(sys.prefix) != os.path.realpath(venv):
        os.execv(venv_py, [venv_py] + sys.argv)
    raise

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("REG_DB", os.path.join(REPO, "register", "register.duckdb"))
CSV_PATH = os.path.join(REPO, "register", "knowns.csv")
RESIDUE_PATH = os.path.join(REPO, "queue", "seen-pass1", "residue.jsonl")
CLASSES = ["ir", "fx", "cp", "cr", "eq"]
STATES = {"ACTIVE_YE", "INACTIVE", "EXITED_YE", "UNRESOLVED"}
DECIDED = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}
COLUMNS = ["cik", "fiscal_year", "risk_class", "state", "dedesignated", "accession",
           "document", "evidence_document", "location_in_filing", "panel_reading",
           "tree_reading", "resolving_lane", "resolver", "resolution_date",
           "supersedes", "features"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    entry_id BIGINT, cik VARCHAR, fiscal_year INTEGER, risk_class VARCHAR,
    state VARCHAR, dedesignated VARCHAR, accession VARCHAR, document VARCHAR,
    evidence_document VARCHAR, location_in_filing VARCHAR, panel_reading VARCHAR,
    tree_reading VARCHAR, resolving_lane VARCHAR, resolver VARCHAR,
    resolution_date VARCHAR, supersedes VARCHAR, features VARCHAR,
    entered_at TIMESTAMP DEFAULT current_timestamp
);
CREATE SEQUENCE IF NOT EXISTS entry_seq START 1;
CREATE TABLE IF NOT EXISTS claims (
    cik VARCHAR, fiscal_year INTEGER, lane VARCHAR,
    kind VARCHAR DEFAULT 'residue',
    claimed_at TIMESTAMP DEFAULT current_timestamp,
    PRIMARY KEY (cik, fiscal_year)
);
ALTER TABLE claims ADD COLUMN IF NOT EXISTS kind VARCHAR DEFAULT 'residue';
CREATE OR REPLACE VIEW current_state AS
SELECT * EXCLUDE (rn) FROM (
    SELECT *, row_number() OVER (
        PARTITION BY cik, fiscal_year, risk_class ORDER BY entry_id DESC) AS rn
    FROM entries) WHERE rn = 1;
"""


def connect(read_only=False):
    con = duckdb.connect(DB_PATH, read_only=read_only)
    if not read_only:
        con.execute(SCHEMA)
    return con


class StoreLockedError(RuntimeError):
    pass


class StoreLock:
    """The store's publication lock, in edgar's PublicationLock form:
    a dedicated lock file beside the store (register.lock beside
    register.duckdb), opened O_CREAT|O_RDWR mode 0600, flock
    LOCK_EX held across the whole mutation, released LOCK_UN +
    close on exit. The non-blocking attempt raises StoreLockedError
    ("publication lock is held") instead of queueing, so a caller
    never runs against a store another writer is mutating — the
    strike-3 mechanism (an export reading a mid-import store and
    overwriting knowns.csv with a partial count) is impossible for
    any caller, not only the actuator."""

    def __init__(self):
        self.path = os.path.join(
            os.path.dirname(os.path.abspath(DB_PATH)), "register.lock")
        self.fd = None

    def __enter__(self):
        self.fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(self.fd)
            self.fd = None
            raise StoreLockedError(f"publication lock is held: {self.path}")
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
            os.close(self.fd)
            self.fd = None
        return False


def cmd_import(_):
    """Rebuild the store from knowns.csv by native bulk load inside
    one transaction: a kill mid-import rolls back to the pre-import
    store whole, never a partial prefix. entry_id is the CSV's file
    order (row_number over a single-threaded read), the register's
    supersession semantics; every column loads as VARCHAR text so
    the store carries the CSV's values byte-for-byte."""
    con = connect()
    cols = ", ".join(COLUMNS)
    colspec = ", ".join(f"'{c}': 'VARCHAR'" for c in COLUMNS)
    path = CSV_PATH.replace("'", "''")
    con.execute("BEGIN TRANSACTION")
    con.execute("DELETE FROM entries")
    con.execute(
        f"INSERT INTO entries (entry_id, {cols}) "
        f"SELECT row_number() OVER () AS entry_id, {cols} "
        f"FROM read_csv('{path}', header = true, parallel = false, "
        f"columns = {{{colspec}}})")
    n = con.execute("SELECT count(*) FROM entries").fetchone()[0]
    con.execute(f"CREATE OR REPLACE SEQUENCE entry_seq START {n + 1}")
    con.execute("COMMIT")
    keys = con.execute("SELECT count(*) FROM current_state").fetchone()[0]
    print(f"imported {n} entry events; current state holds {keys} keys")
    con.close()


def cmd_export(_):
    con = connect(read_only=True)
    rows = con.execute(
        f"SELECT {', '.join(COLUMNS)} FROM entries ORDER BY entry_id").fetchall()
    con.close()
    with open(CSV_PATH, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        w.writerows(rows)
    print(f"exported {len(rows)} entry events to {CSV_PATH}")


PACKETS_DIR = os.path.join(REPO, "queue", "seen-pass1", "packets")


def packet_accession(cik, fy):
    """The accession a packet's face names for its document — the
    first accession-form token on PACKET.md, else packet.txt. None
    when the face carries no parseable accession (a measured
    residue class; such a packet's key is never certified clean)."""
    d = os.path.join(PACKETS_DIR, f"{cik}_{fy}")
    for name in ("PACKET.md", "packet.txt"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            text = open(p, errors="replace").read()
            m = re.search(r"(\d{10})-(\d{2})-(\d{6})", text)
            if m:
                return "".join(m.groups())
            m = re.search(r"\b(\d{20})\b", text)
            if m:
                return m.group(1)
    return None


def packet_accessions(cik, fy):
    """Every accession-form token a packet's faces name (PACKET.md
    then packet.txt), dashless, deduplicated, in face order. A face
    can name several accessions — a completed pair names its
    original and its amendment; a proven-gap face names the annuals
    its scan found — and the accession assertion must see them all:
    the first-token read let the 1518587_2020 proven-gap face pass
    because its first-named accession (the undecided FY2018 annual)
    was clean while its second-named (the decided FY2019 annual)
    was the convicting one."""
    d = os.path.join(PACKETS_DIR, f"{cik}_{fy}")
    out = []
    for name in ("PACKET.md", "packet.txt"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            text = open(p, errors="replace").read()
            for m in re.finditer(r"(\d{10})-(\d{2})-(\d{6})", text):
                a = "".join(m.groups())
                if a not in out:
                    out.append(a)
            for m in re.finditer(r"\b(\d{20})\b", text):
                a = m.group(1)
                if a not in out:
                    out.append(a)
    return out


def _packet_has_document(cik, fy):
    """A commissionable packet carries a readable document
    (primary.bin or packet.txt). A face-only directory — a
    proven-gap face, a struck packet's residue — has nothing to
    read and never emits: the 1518587_2020 proven-gap face stood
    alone in its directory and the verb kept emitting its key,
    because the accession assertion is blind where the register's
    CSV-era rows carry no accession for the decided filing the
    face names."""
    d = os.path.join(PACKETS_DIR, f"{cik}_{fy}")
    return any(os.path.exists(os.path.join(d, n))
               for n in ("primary.bin", "packet.txt"))


def packet_cover_year(cik, fy):
    """The fiscal year the packet's own cover designates, read
    from the face or the body head — the designation check the
    stale-packet census ran. packet.txt-era packets carry the
    filing body itself, whose cover names its year; issued faces
    state the designation in their accession lines. None when no
    designation is readable in the head (the named residue)."""
    d = os.path.join(PACKETS_DIR, f"{cik}_{fy}")
    texts = []
    for name in ("PACKET.md", "packet.txt"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            texts.append(open(p, errors="replace").read())
    # The cover's own designation form first, over the whole text:
    # converted-text packets scramble the body, so the cover can sit
    # deep in the file while comparative-year prose ("the pretax gain
    # for the year ended December 31, 2017...") sits at the head —
    # a first-match read of the loose patterns convicts the
    # comparative mention (the 773141_2019 specimen, cured here).
    def desig(month, year):
        # A fiscal year ending in January or February designates
        # the prior calendar year (the 52/53-week convention the
        # EDGAR index class and the filers' own naming use: the
        # year ended January 1, 2011 is "fiscal 2010" in the
        # filing's own text — the 769520 specimen; Dillard's year
        # ended February 3, 2001 is its fiscal 2000 — the 28917
        # specimen).
        return int(year) - 1 if month in ("January", "February") else int(year)

    for text in texts:
        m = re.search(r"For the fiscal year ended\s+([A-Z][a-z]+)\s+\d{1,2},\s+(\d{4})", text)
        if m:
            return desig(m.group(1), m.group(2))
    for text in texts:
        head = text[:6000]
        for pat in (r"fiscal year ended:?\s+([A-Z][a-z]+)\s+\d{1,2},\s+(\d{4})",
                    r"year ended:?\s+([A-Z][a-z]+)\s+\d{1,2},\s+(\d{4})",
                    r"period ended:?\s+([A-Z][a-z]+)\s+\d{1,2},\s+(\d{4})"):
            m = re.search(pat, head)
            if m:
                return desig(m.group(1), m.group(2))
    return None


def assert_cover_matches(cik, fy):
    """A packet whose cover designates a different year than its
    key does not carry the key year's report — the filing-year
    index class the census convicted (packets keyed by filing
    year holding the prior year's document, whose accession may
    itself be undecided and so invisible to the accession
    assertion). Returns the mismatched year or None."""
    y = packet_cover_year(cik, fy)
    if y is not None and y != int(fy):
        return y
    return None


def accession_keys(con, accession):
    """Register keys whose entries carry this accession, in either
    stored form (deposit entries store it dashless; CSV-era rows
    may carry dashes)."""
    dashed = f"{accession[:10]}-{accession[10:12]}-{accession[12:]}"
    return con.execute(
        "SELECT DISTINCT cik, fiscal_year FROM entries "
        "WHERE accession = ? OR accession = ?",
        [accession, dashed]).fetchall()


def assert_accession_clean(con, cik, fy):
    """The intake accession assertion, in the claim path: a packet
    whose face accession already stands decided under a DIFFERENT
    key is a duplicate read whoever commissions it — the packet key
    carries no rows because its document is keyed by designation
    year (the catch-up 265 form). Refuse by name. A face with no
    parseable accession cannot convict and does not block."""
    bad_year = assert_cover_matches(cik, fy)
    if bad_year is not None:
        print(f"REFUSED: {cik} FY{fy} — packet cover designates "
              f"FY{bad_year}, not FY{fy}; the packet does not carry "
              f"the key year's report (filing-year index class)")
        sys.exit(1)
    for acc in packet_accessions(cik, fy):
        for cik2, fy2 in accession_keys(con, acc):
            if not (cik2 == str(cik) and fy2 == int(fy)):
                print(f"REFUSED: {cik} FY{fy} — packet accession {acc} "
                      f"already decided under ({cik2}, {fy2}); duplicate "
                      f"reads are closed (owner order 2026-12-01)")
                sys.exit(1)


def filing_state(con, cik, fy):
    reg = con.execute(
        "SELECT risk_class, state FROM current_state WHERE cik = ? AND fiscal_year = ?",
        [cik, int(fy)]).fetchall()
    claim = con.execute(
        "SELECT lane FROM claims WHERE cik = ? AND fiscal_year = ?",
        [cik, int(fy)]).fetchone()
    return reg, claim


def cmd_check(args):
    con = connect(read_only=True)
    reg, claim = filing_state(con, args[0], args[1])
    con.close()
    if reg:
        print("REGISTERED:", ", ".join(f"{c}={s}" for c, s in sorted(reg)))
    else:
        print("not in register")
    print("CLAIMED by lane", claim[0]) if claim else print("unclaimed")


def cmd_claim(args):
    lane = args[args.index("--lane") + 1]
    cik, fy = args[0], int(args[1])
    con = connect()
    reg, claim = filing_state(con, cik, fy)
    if reg:
        print(f"REFUSED: {cik} FY{fy} is already in the register")
        sys.exit(1)
    if claim:
        print(f"REFUSED: {cik} FY{fy} is already claimed by lane {claim[0]}")
        sys.exit(1)
    assert_accession_clean(con, cik, fy)
    con.execute("INSERT INTO claims (cik, fiscal_year, lane) VALUES (?, ?, ?)", [cik, fy, lane])
    con.close()
    print(f"CLAIMED {cik} FY{fy} for lane {lane}")


AUTH_PATH = os.path.join(REPO, "register", "completion-authorizations.json")


def _load_authorizations():
    if not os.path.exists(AUTH_PATH):
        return []
    with open(AUTH_PATH) as f:
        return json.load(f)


def _take_completion_authorization(cik, fy, lane):
    """Consume the standing lane-13 authorization for (cik, fy), if any.

    Returns the authorization record (now marked consumed by this lane)
    or None. The file is the register's record of the document-set-debt
    class: each entry admits exactly one completion claim."""
    auths = _load_authorizations()
    for a in auths:
        if str(a["cik"]) == str(cik) and int(a["fiscal_year"]) == int(fy) \
                and not a.get("consumed"):
            a["consumed"] = {"lane": lane}
            with open(AUTH_PATH, "w") as f:
                json.dump(auths, f, indent=1)
            return a
    return None


def cmd_authorize_completion(args):
    """Record a lane-13 completion authorization for a decided key.

    Usage: reg.py authorize-completion CIK FY --basis TEXT. The basis
    names the document-set debt: which document was absent from the
    set the standing heads were decided on, and the evidence that the
    completed set carries deciding material. One unconsumed
    authorization per key at a time."""
    cik, fy = args[0], int(args[1])
    basis = args[args.index("--basis") + 1]
    auths = _load_authorizations()
    for a in auths:
        if str(a["cik"]) == str(cik) and int(a["fiscal_year"]) == int(fy) \
                and not a.get("consumed"):
            print(f"REFUSED: an unconsumed authorization already stands "
                  f"for {cik} FY{fy}")
            sys.exit(1)
    auths.append({"cik": str(cik), "fiscal_year": fy, "basis": basis,
                  "authorized_by": "lane13", "consumed": None})
    with open(AUTH_PATH, "w") as f:
        json.dump(auths, f, indent=1)
    print(f"AUTHORIZED completion of {cik} FY{fy}: {basis}")


def cmd_audit_claim(args):
    """Claim a REGISTERED filing for a blind completion read.

    The residue claim verb refuses registered filings by construction,
    and check discloses register states — both wrong for the completion
    rotation, whose readers must not see a filing's row before reading
    it. This verb records the assignment and prints nothing but the
    claim line: no states, in either direction.

    Scope (owner order 2026-12-01 — no multiple readers read the same
    filing): an audit-claim issues only a COMPLETION — a key whose
    standing heads are not all decided, i.e. at least one class stands
    UNRESOLVED or unentered because its document set was incomplete.
    A fully decided key refuses here, mechanically, whoever asks.

    One exception, equally mechanical (document-set-debt class, lane 13
    ruling at catch-up 585): a key fully decided on an INCOMPLETE
    document set — the deciding document delegated to an exhibit that
    was absent from the set read — may be completed once on the
    completed set, but only under a lane-13 authorization recorded in
    register/completion-authorizations.json via authorize-completion.
    The authorization names the key and its basis, is consumed by the
    claim it admits, and admits exactly one claim. No authorization,
    no claim: the refusal below stands for every other decided key."""
    lane = args[args.index("--lane") + 1]
    cik, fy = args[0], int(args[1])
    con = connect()
    reg, claim = filing_state(con, cik, fy)
    if not reg:
        print(f"REFUSED: {cik} FY{fy} is not in the register "
              f"(unregistered filings claim via claim)")
        sys.exit(1)
    if claim:
        print(f"REFUSED: {cik} FY{fy} is already claimed by lane {claim[0]}")
        sys.exit(1)
    decided = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}
    states = dict(reg)
    if len(states) == len(CLASSES) and all(s in decided for s in states.values()):
        auth = _take_completion_authorization(cik, fy, lane)
        if auth is None:
            print(f"REFUSED: {cik} FY{fy} is fully decided — duplicate reads "
                  f"are closed (owner order 2026-12-01); audit-claims serve "
                  f"completions of UNRESOLVED keys only")
            sys.exit(1)
        print(f"COMPLETION AUTHORIZED for {cik} FY{fy}: {auth['basis']}")
    assert_accession_clean(con, cik, fy)
    con.execute(
        "INSERT INTO claims (cik, fiscal_year, lane, kind) VALUES (?, ?, ?, 'audit')",
        [cik, fy, lane])
    con.close()
    print(f"AUDIT-CLAIMED {cik} FY{fy} for lane {lane}")


def cmd_blind_check(args):
    """Claim state only — never register states. Safe before a blind read."""
    con = connect(read_only=True)
    row = con.execute(
        "SELECT lane FROM claims WHERE cik = ? AND fiscal_year = ?",
        [args[0], int(args[1])]).fetchone()
    con.close()
    print("CLAIMED by lane", row[0]) if row else print("unclaimed")


def cmd_release(args):
    con = connect()
    con.execute("DELETE FROM claims WHERE cik = ? AND fiscal_year = ?", [args[0], int(args[1])])
    con.close()
    print(f"released {args[0]} FY{args[1]}")


def load_panel():
    panel = {}
    path = os.path.join(REPO, "data", "oracle", "derivatives_data.csv")
    for r in csv.DictReader(open(path)):
        panel[(r["cik"], r["year"])] = "user=%s fx=%s ir=%s cp=%s" % (
            r["user"], r["fx_user"], r["ir_user"], r["cp_user"])
    return panel


LANE_NAMES = {"03": "03-fixture-mining", "06": "06-cp-cascade", "09": "09-boil",
              "11": "11-nonuse", "14": "14-cr-cascade", "15": "15-eq-cascade"}


def cmd_deposit(args):
    path = args[0]
    data = json.loads(open(path).read())
    entries_in = data if isinstance(data, list) else [data]
    panel = load_panel()
    import datetime
    today = datetime.date.today().isoformat()
    file_lane = ""
    base = os.path.basename(path)
    if "-lane" in base:
        file_lane = base.rsplit("-lane", 1)[1].split(".")[0]
    con = connect()
    for entry in entries_in:
        cik, fy = str(entry["cik"]), int(entry["fiscal_year"])
        reg, claim = filing_state(con, cik, fy)
        if reg and not entry.get("supersede"):
            print(f"REFUSED: {cik} FY{fy} already registered (name supersede to replace)")
            sys.exit(1)
        missing = [c for c in CLASSES if c not in entry.get("classes", {})]
        if missing:
            print(f"REFUSED: deposit missing classes {missing}")
            sys.exit(1)
        for cls in CLASSES:  # validate the whole filing before any append
            v = entry["classes"][cls]
            if v["state"] not in STATES:
                print(f"REFUSED: {cls} state {v['state']} not in the register enum")
                sys.exit(1)
            for key in ("ccirs", "issuer"):
                if v.get(key) and not isinstance(v[key], str):
                    print(f"REFUSED: {cls}.{key} payload must be a string")
                    sys.exit(1)
            feats_in = v.get("features")
            if feats_in is not None and (
                    not isinstance(feats_in, dict)
                    or any(not isinstance(x, str) for x in feats_in.values())):
                print(f"REFUSED: {cls}.features must be a dict of strings")
                sys.exit(1)
        # Supersession guard: a deposit must draw entry_ids above
        # every standing id, or its set sorts BEFORE the set it
        # supersedes and never governs (the entry_seq drift
        # specimen, catch-up 331: the sequence stood at 1,766
        # against a max id of 17,419 after a recovery reset the
        # wrong sequence name). Re-seat the sequence whenever its
        # next value would not exceed the standing maximum.
        max_id = con.execute(
            "SELECT coalesce(max(entry_id), 0) FROM entries").fetchone()[0]
        nxt = con.execute(
            "SELECT coalesce(last_value + 1, start_value) "
            "FROM duckdb_sequences() "
            "WHERE sequence_name = 'entry_seq'").fetchone()
        if nxt is None or nxt[0] is None or nxt[0] <= max_id:
            con.execute(
                f"CREATE OR REPLACE SEQUENCE entry_seq START {max_id + 1}")
        for cls in CLASSES:
            v = entry["classes"][cls]
            feats = {cls: {"evidence": v["evidence"], "read.coverage": "whole"}}
            if v.get("note"):
                feats[cls]["evidence"] += " Note: " + v["note"]
            for key in ("ccirs", "issuer"):
                if v.get(key):
                    feats[cls][key] = v[key]
            if isinstance(v.get("features"), dict):
                feats[cls].update(v["features"])
            con.execute(
                f"INSERT INTO entries (entry_id, {', '.join(COLUMNS)}) VALUES (nextval('entry_seq'), {', '.join('?' * len(COLUMNS))})",
                [cik, fy, cls, v["state"], "true" if v.get("dedesignated") else "false",
                 entry["accession"].replace("-", ""), entry.get("document") or "10-K",
                 entry.get("document") or "10-K", v.get("location", "see features evidence"),
                 panel.get((cik, str(fy)), "not in panel"), "not run",
                 entry.get("resolving_lane") or (
                     f"{LANE_NAMES.get(file_lane, 'lane' + file_lane)} "
                     "(seen-pass1 round 1a residue read)"),
                 entry.get("resolver") or f"lane{file_lane}-reader",
                 entry.get("resolution_date") or today,
                 f"{cik},{fy}" if entry.get("supersede") else "",
                 json.dumps(feats)])
        con.execute("DELETE FROM claims WHERE cik = ? AND fiscal_year = ?", [cik, fy])
        print(f"DEPOSITED {cik} FY{fy}: " +
              ", ".join(f"{c}={entry['classes'][c]['state']}" for c in CLASSES))
    # Claims reconciliation sweep: a claim standing on a key whose
    # five heads are all decided is meaningless — the key can never
    # be read again — yet it presents to any claims-measured stock
    # count as open work and recycles decided filings into fresh
    # commissions (the actuator's 13:34 EST pass named sixteen such
    # keys). Entry under a designation year leaves the draw-year
    # claim standing, so the sweep runs here, at the one place every
    # entry passes: after a deposit, drop this CIK's claims on any
    # of its keys that now stand fully decided. Claims on undecided,
    # partial, or unregistered keys are untouched.
    decided = {"ACTIVE_YE", "INACTIVE", "EXITED_YE"}
    for entry in entries_in:
        cik = str(entry["cik"])
        heads = {}
        for fy2, rc, st in con.execute(
                "SELECT fiscal_year, risk_class, state FROM current_state "
                "WHERE cik = ?", [cik]).fetchall():
            heads.setdefault(fy2, {})[rc] = st
        for fy2, h in heads.items():
            if len(h) == len(CLASSES) and all(s in decided for s in h.values()):
                con.execute(
                    "DELETE FROM claims WHERE cik = ? AND fiscal_year = ?",
                    [cik, fy2])
    con.close()


def cmd_census(_):
    con = connect(read_only=True)
    rows = con.execute("""
        SELECT CASE WHEN fiscal_year <= 2000 THEN 'pre-133'
                    WHEN fiscal_year <= 2008 THEN 'FAS 133'
                    WHEN fiscal_year <= 2012 THEN 'FAS 161'
                    WHEN fiscal_year <= 2018 THEN 'offsetting'
                    ELSE 'ASU' END AS era,
               risk_class, state, count(*)
        FROM current_state GROUP BY era, risk_class, state
        ORDER BY era, risk_class, state""").fetchall()
    con.close()
    for era, cls, state, n in rows:
        print(f"{era:11s} {cls:3s} {state:10s} {n}")


def cmd_open_head(_):
    residue = [json.loads(l) for l in open(RESIDUE_PATH)]
    want = {(r["cik"], str(r["fy"])) for r in residue}
    con = connect(read_only=True)
    reg = {(r[0], str(r[1])) for r in con.execute(
        "SELECT DISTINCT cik, fiscal_year FROM current_state").fetchall()}
    claimed = {(r[0], str(r[1])): r[2] for r in con.execute(
        "SELECT cik, fiscal_year, lane FROM claims").fetchall()}
    con.close()
    deposited = set()
    dep_dir = os.path.join(REPO, "queue", "seen-pass1", "deposits")
    if os.path.isdir(dep_dir):
        for name in os.listdir(dep_dir):
            if name.endswith(".json"):
                try:
                    d = json.loads(open(os.path.join(dep_dir, name)).read())
                    for e in (d if isinstance(d, list) else [d]):
                        deposited.add((str(e["cik"]), str(e["fiscal_year"])))
                except Exception:
                    pass
    for cik, fy in sorted(want - reg, key=lambda k: (int(k[1]), int(k[0]))):
        cells = [r["cls"] for r in residue if (r["cik"], str(r["fy"])) == (cik, fy)]
        if (cik, fy) in claimed:
            tag = f"CLAIMED by lane {claimed[(cik, fy)]}"
        elif (cik, fy) in deposited:
            tag = "DEPOSITED, awaiting entry"
        else:
            tag = "OPEN"
        print(f"{cik}_{fy} ({','.join(cells)}) — {tag}")


def cmd_purge_claims(args):
    """Register-wide claims hygiene, in one pass: delete claims on
    fully decided keys (the cmd_deposit sweep's population, run
    whole), claims whose packet face accession stands decided
    under a different key (a claim that can only produce a
    duplicate read), and claims whose packet directory no longer
    exists (struck packets; the claim can never produce a read).
    Prints every deletion; claims on undecided keys with clean or
    unparseable faces stand."""
    con = connect()
    removed = 0
    for cik, fy, lane, kind in con.execute(
            "SELECT cik, fiscal_year, lane, kind FROM claims").fetchall():
        reason = None
        reg = con.execute(
            "SELECT risk_class, state FROM current_state "
            "WHERE cik = ? AND fiscal_year = ?", [cik, fy]).fetchall()
        states = dict(reg)
        if len(states) == len(CLASSES) and all(
                s in DECIDED for s in states.values()):
            reason = "key fully decided"
        elif not os.path.isdir(os.path.join(PACKETS_DIR, f"{cik}_{fy}")):
            reason = "packet directory gone"
        elif assert_cover_matches(cik, fy) is not None:
            reason = (f"packet cover designates "
                      f"FY{assert_cover_matches(cik, fy)}, not FY{fy}")
        else:
            for acc in packet_accessions(cik, fy):
                others = [(c, f) for c, f in accession_keys(con, acc)
                          if not (c == cik and f == fy)]
                if others:
                    reason = f"accession decided under {others[0]}"
                    break
        if reason:
            con.execute("DELETE FROM claims WHERE cik = ? AND fiscal_year = ?",
                        [cik, fy])
            print(f"PURGED claim {cik} FY{fy} (lane {lane}): {reason}")
            removed += 1
    con.close()
    print(f"purged {removed} claims")


def _lane_digits(s):
    return "".join(ch for ch in str(s) if ch.isdigit()).lstrip("0") or "0"


def cmd_commission_list(args):
    """Emit the commissionable packet keys, in claim order: a key
    with no register rows (a registered key is a completion or a
    decided filing, never a fresh commission), not claimed, and
    accession-clean — its packet face's accession decided under no
    key. The same assertion intake runs, executed here so a
    commission drawn from this list cannot name a duplicate read;
    a face with no parseable accession is not certified clean and
    its key is not emitted.

    With --claimed --lane L: the claimed-stock form — keys claimed
    by lane L (lane strings compare by their digits), not fully
    decided, whose packet face accession is decided under no
    OTHER key, in claim order (oldest claim first). A lane may be
    commissioned from its claimed stock only out of this list."""
    limit = None
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    con = connect(read_only=True)
    if "--claimed" in args:
        lane = args[args.index("--lane") + 1]
        want = _lane_digits(lane)
        rows = [(c, f, at) for c, f, ln, at in con.execute(
            "SELECT cik, fiscal_year, lane, claimed_at FROM claims").fetchall()
            if _lane_digits(ln) == want]
        decided_keys = set()
        for cik, fy in {(c, f) for c, f, _ in rows}:
            states = dict(con.execute(
                "SELECT risk_class, state FROM current_state "
                "WHERE cik = ? AND fiscal_year = ?", [cik, fy]).fetchall())
            if len(states) == len(CLASSES) and all(
                    s in DECIDED for s in states.values()):
                decided_keys.add((cik, fy))
        decided_acc = {a.replace("-", "") for a in (r[0] for r in con.execute(
            "SELECT DISTINCT accession FROM entries").fetchall()) if a}
        acc_owner = {}
        for a, c, f in con.execute(
                "SELECT accession, cik, fiscal_year FROM entries "
                "WHERE accession IS NOT NULL AND accession != ''").fetchall():
            acc_owner.setdefault(a.replace("-", ""), set()).add((c, f))
        con.close()
        out = []
        for cik, fy, at in rows:
            if (cik, fy) in decided_keys:
                continue
            if not _packet_has_document(cik, fy):
                continue
            accs = packet_accessions(cik, fy)
            if not accs:
                continue
            if assert_cover_matches(cik, fy) is not None:
                continue
            if any(acc_owner.get(a, set()) - {(cik, fy)} for a in accs):
                continue
            out.append((at is not None, at, fy, int(cik), f"{cik}_{fy}"))
        out.sort()
        keys = [k for *_, k in out]
        if limit is not None:
            keys = keys[:limit]
        for k in keys:
            print(k)
        print(f"# {len(keys)} commissionable claimed keys for lane {lane}",
              file=sys.stderr)
        return
    registered = {(r[0], r[1]) for r in con.execute(
        "SELECT DISTINCT cik, fiscal_year FROM current_state").fetchall()}
    claimed = {(r[0], r[1]) for r in con.execute(
        "SELECT cik, fiscal_year FROM claims").fetchall()}
    decided_acc = {a.replace("-", "") for a in (r[0] for r in con.execute(
        "SELECT DISTINCT accession FROM entries").fetchall()) if a}
    con.close()
    out = []
    if os.path.isdir(PACKETS_DIR):
        for name in os.listdir(PACKETS_DIR):
            m = re.fullmatch(r"(\d+)_(\d+)", name)
            if not m:
                continue
            cik, fy = m.group(1), int(m.group(2))
            if (cik, fy) in registered or (cik, fy) in claimed:
                continue
            if not _packet_has_document(cik, fy):
                continue
            accs = packet_accessions(cik, fy)
            if not accs or any(a in decided_acc for a in accs):
                continue
            if assert_cover_matches(cik, fy) is not None:
                continue
            out.append((fy, int(cik), f"{cik}_{fy}"))
    out.sort()
    keys = [k for _, _, k in out]
    if limit is not None:
        keys = keys[:limit]
    for k in keys:
        print(k)
    print(f"# {len(keys)} commissionable keys", file=sys.stderr)


if __name__ == "__main__":
    cmds = {"import": cmd_import, "export": cmd_export, "check": cmd_check,
            "claim": cmd_claim, "release": cmd_release, "deposit": cmd_deposit,
            "census": cmd_census, "open-head": cmd_open_head,
            "audit-claim": cmd_audit_claim, "blind-check": cmd_blind_check,
            "commission-list": cmd_commission_list,
            "purge-claims": cmd_purge_claims,
            "authorize-completion": cmd_authorize_completion}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(2)
    # Every mutating command — and export, which publishes the store
    # to knowns.csv — runs under the store lock in its non-blocking
    # form: a held lock refuses the command by name rather than
    # letting it queue against or read through a live mutation.
    # Read-only queries (check, blind-check, census, open-head) keep
    # DuckDB's own read path, unlocked.
    locked = {"import", "deposit", "claim", "audit-claim", "release",
              "export", "purge-claims", "authorize-completion"}
    if sys.argv[1] in locked:
        try:
            with StoreLock():
                cmds[sys.argv[1]](sys.argv[2:])
        except StoreLockedError as e:
            print(f"REFUSED: {e}")
            sys.exit(1)
    else:
        cmds[sys.argv[1]](sys.argv[2:])
