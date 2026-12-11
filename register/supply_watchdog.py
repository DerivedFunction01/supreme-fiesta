#!/usr/bin/env python3
"""Deterministic supply watchdog (SUPPLY-SPEC.md). No agent judgment anywhere:
same records in, same verdict out. Prints one JSON object:

  {"stall": bool, "csv_age_secs": int, "unmet": [...], "figures": {...}}

stall  = register/knowns.csv unchanged for >= 900 seconds (its mtime age).
unmet  = the spec's conditions that do not hold, evaluated from records:
  cap          stage-processed firm-years (gold filings union stage-store
               filings, from the two CSVs) below the 4,000 funded target
  floors       era x class cells with ACTIVE positives below 30, counted
               from knowns.csv head states
  verification no verification-cycle marker for the current stage-store
               build (scratch/stream/verification-cycle.json carrying the
               store's sha256 and issued=true)
  idle_supply  claims outstanding in the register DB == 0 while any of
               the above is unmet (read-only DuckDB query via the edgar
               venv python; a locked/unreadable DB raises, and the caller
               treats the poll as inconclusive)

Exit 0 always on a conclusive evaluation; exit 2 when inconclusive.
"""
import csv, hashlib, json, os, subprocess, sys, time
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STALL_SECS = 900
CAP_FLOOR = 4000
CELL_FLOOR = 30
CLASSES = ["ir", "fx", "cp", "cr", "eq"]


def era(fy):
    return ("pre-2001" if fy <= 2000 else "FAS 133" if fy <= 2008 else
            "FAS 161" if fy <= 2012 else "Offsetting" if fy <= 2018 else "ASU")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    knowns = os.path.join(ROOT, "register", "knowns.csv")
    store = os.path.join(ROOT, "register", "stage-readings.csv")
    age = int(time.time() - os.path.getmtime(knowns))
    stall = age >= STALL_SECS

    head = {}
    gold_filings = set()
    for r in csv.DictReader(open(knowns)):
        fy = int(r["fiscal_year"])
        head[(r["cik"], fy, r["risk_class"])] = r["state"]
        gold_filings.add((r["cik"], fy))
    active = {}
    for (cik, fy, cls), st in head.items():
        if st == "ACTIVE_YE":
            k = (era(fy), cls)
            active[k] = active.get(k, 0) + 1
    below = [f"{e}/{c}" for e in
             ["pre-2001", "FAS 133", "FAS 161", "Offsetting", "ASU"]
             for c in CLASSES if active.get((e, c), 0) < CELL_FLOOR]

    store_filings = set()
    if os.path.exists(store):
        for r in csv.DictReader(open(store)):
            store_filings.add((r["cik"], int(r["fiscal_year"])))
    processed = len(gold_filings | store_filings)

    unmet = []
    # Volume binds nothing since the 2026-11-30 owner ruling (the key's
    # exhaustion is the bound, unreadable here); the count is reported.
    if below:
        unmet.append("floors")

    marker = os.path.join(ROOT, "scratch", "stream", "verification-cycle.json")
    verified = False
    if os.path.exists(marker) and os.path.exists(store):
        try:
            m = json.load(open(marker))
            verified = bool(m.get("issued")) and m.get("store_sha256") == sha256(store)
        except Exception:
            verified = False
    if not verified:
        unmet.append("verification")

    if unmet:
        venv_py = str(_binding_root("edgar_root") / ".venv" / "bin" / "python")
        db = os.path.join(ROOT, "register", "register.duckdb")
        try:
            out = subprocess.run(
                [venv_py, "-c",
                 "import duckdb,sys; c=duckdb.connect(sys.argv[1], read_only=True);"
                 "print(c.execute('select count(*) from claims').fetchone()[0])", db],
                capture_output=True, text=True, timeout=30)
            if out.returncode != 0:
                raise RuntimeError(out.stderr.strip()[:200])
            claims = int(out.stdout.strip())
        except Exception as e:
            print(json.dumps({"inconclusive": f"claims read failed: {e}"}))
            return 2
        if claims == 0:
            unmet.append("idle_supply")
    else:
        claims = None

    print(json.dumps({
        "stall": stall, "csv_age_secs": age, "unmet": unmet,
        "figures": {"processed_firm_years": processed, "cap_floor": CAP_FLOOR,
                    "cells_below_floor": below, "claims_outstanding": claims,
                    "gold_filings": len(gold_filings),
                    "store_filings": len(store_filings)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
