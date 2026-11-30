#!/usr/bin/env python3
"""Crypto probe batch (owner commission, 2026-11-29): the strict crypto
population entire + a mention-only control through the decision stage in
the standing batch form — Liquid d1.2 carrying at bar 0.70 under the
pinned v6 assembly, Jev failover standing, transport retry ladder,
heartbeat every 250 spans, terminal record on exit. Outputs are stage
readings only (cp class, crypto-flag provenance); nothing enters gold."""
import json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import seen47_pass as sp

sp.OUT_DIR = HERE / "out2"
PK = HERE / "packets"
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}

def fye_of(cik, fy):
    t = (PK / f"{cik}_{fy}" / "packet.txt").read_text(errors="replace")[:6000]
    m = re.search(r"fiscal year ended\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})", t)
    if m: return f"{m.group(1)} {m.group(2)}, {m.group(3)}"
    return f"December 31, {fy}"

def main():
    spans = [json.loads(l) for l in (HERE / "spans.jsonl").read_text().splitlines()]
    jobs = []
    for s in spans:
        jobs.append({"span_key": s["span_id"], "cik": s["cik"], "fy": int(s["fy"]),
                     "cls": "cp", "role": "primary", "fye": fye_of(s["cik"], s["fy"]), "excerpt": s["text"],
                     "leg": s["leg"], "accession": s["accession"]})
    t0 = time.time()
    done = sp.score(jobs)
    spent = sum((r.get("cost") or 0) for r in done.values())
    rec = {"run": "crypto-probe-20261129", "spans": len(jobs), "decided": len(done),
           "spend": round(spent, 4), "elapsed_s": round(time.time() - t0),
           "instrument": sp.MODEL, "bar": sp.BAR, "assembly_chars": len(sp.ASSEMBLED),
           "terminal": True, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (HERE / "out" / "run-record.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec), flush=True)

if __name__ == "__main__":
    main()
