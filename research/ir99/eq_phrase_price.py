#!/usr/bin/env python3
"""Price the candidate phrase "warrants classified as equity"
on our frame (lag-closing commission, fork v198: the phrase
rides as a priced candidate form, not an adoption).

Route: the counts course's selective reader form — the 12
shards/ parts of the phase-3 corpus pulled in-session from HF
(open-edgar-sec/derivative-corpus-phase3), each part's doc set
read from its parquet; the phrase is searched over body text
(case-insensitive, whitespace-flexible). Scoring: the phrase's
doc set against the register's EQ gold (gold_eq.json beside
this script), read against the frame's EQ base rates — the
phrase's office in the fork is an EQ nonuse discriminator, so
its face is stated per EQ state (ACTIVE_YE / INACTIVE /
EXITED_YE / UNRESOLVED / absent-from-EQ-gold).

Output: eq-phrase-price.json {docs_searched, phrase_docs,
by_state, base_rates}.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PHRASE = re.compile(r"warrants\s+classified\s+as\s+equity", re.I)


def scan_part(part):
    import duckdb
    import hashlib
    import urllib.request
    name = part["path"] if isinstance(part, dict) else part
    url = ("https://huggingface.co/datasets/open-edgar-sec/"
           f"derivative-corpus-phase3/resolve/main/{name}")
    dst = f"/tmp/{os.getpid()}-{os.path.basename(name)}"
    with urllib.request.urlopen(url, timeout=1200) as resp, open(dst, "wb") as fh:
        while True:
            chunk = resp.read(1 << 22)
            if not chunk:
                break
            fh.write(chunk)
    if isinstance(part, dict) and part.get("oid"):
        h = hashlib.sha256(open(dst, "rb").read()).hexdigest()
        if h != part["oid"]:
            raise SystemExit(f"pin mismatch on {name}: {h} != {part['oid']}")
    con = duckdb.connect()
    rows = con.execute(
        f"SELECT doc_id, body FROM read_parquet('{dst}')").fetchall()
    os.unlink(dst)
    return {doc_id: (1 if (body and PHRASE.search(body)) else 0)
            for doc_id, body in rows}


def main():
    sel = json.load(open(os.path.join(HERE, "counts-selection-20261214.json")))
    gold_eq = json.load(open(os.path.join(HERE, "gold_eq.json")))
    parts = sel["bodies"] if isinstance(sel, dict) else sel
    from multiprocessing import Pool
    workers = int(os.environ.get("WORKERS", "4"))
    docs = {}
    if workers > 1:
        with Pool(workers) as pool:
            for part_docs in pool.imap_unordered(scan_part, parts):
                for d, v in part_docs.items():
                    docs.setdefault(d, v)
    else:
        for part in parts:
            for d, v in scan_part(part).items():
                docs.setdefault(d, v)
    print(f"docs searched: {len(docs)} (workers {workers})", flush=True)
    hits = {d for d, v in docs.items() if v}
    from collections import Counter
    by_state = Counter(gold_eq.get(d, "ABSENT") for d in hits)
    frame_states = Counter(gold_eq.values())
    total = sum(frame_states.values())
    out = {"docs_searched": len(docs), "phrase_docs": len(hits),
           "by_state": dict(by_state),
           "base_rates": {s: round(c / total, 4) for s, c in frame_states.items()},
           "phrase_docs_list": sorted(hits)}
    json.dump(out, open(os.path.join(HERE, "eq-phrase-price.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("docs_searched", "phrase_docs", "by_state", "base_rates")}), flush=True)


if __name__ == "__main__":
    main()
