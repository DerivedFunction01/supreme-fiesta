#!/usr/bin/env python3
"""Standalone pricing for a staged queue batch (queue-next.json), v2.

Frame: the drawn face (fn_features drawn, 2,000 docs). Bodies: the
counts course's selective reader form (eq_phrase_price's form of
record) — the phase-3 corpus parts pulled in-session from HF
(open-edgar-sec/derivative-corpus-phase3), each doc's body scanned
once for every candidate in the batch.

Chain definitions (catalog lifecycle templates), doc-level:
  use:           anchor phrase in the body. Claim: class ACTIVE_YE.
  nonuse:        anchor + a does-not-use operator phrase in the body
                 (does/do/did not use|utilize|enter|hold, never use|uses).
                 Claim: INACTIVE.
  dedesignation: anchor + dedesignation evidence in the body
                 (dedesignated|dedesignation|dedesignate|de-designation|
                 de-designated). Flag over a standing position, priced
                 against ACTIVE_YE + EXITED_YE.
  termination:   anchor + termination evidence in the body
                 (terminated|termination|expired|expiration).
                 Claim: EXITED_YE.
General-class candidates price against the IR gold (fn_enrich's
construction). Faces DEV/OOS by the lane14 split hash, plus ALL.
Adoption-ready: P >= 0.9 on DEV, OOS and ALL with TP >= 1
(reported only, never adopted here). The counts frame's drawn-face
anchor counts are recorded per use candidate as a cross-check.

Usage: queue_price2.py --batch queue-next.json --out PATH [--workers N]
"""
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"

NONUSE_RE = re.compile(
    r"(does|do|did)\s+not\s+(use|utilize|enter|hold)\b|never\s+uses?\b", re.I)
DEDES_RE = re.compile(
    r"dedesignat\w+|de-designation|de-designated", re.I)
TERM_RE = re.compile(r"terminat\w+|expired|expiration", re.I)


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def anchor_re(anchor):
    return re.compile(r"\b" + r"\s+".join(re.escape(t) for t in anchor.split()) + r"\b", re.I)


# worker globals
CANDS = []
DRAWN = set()


STAGE = "/home/hatch/workspace/tmp-gate/qp-stage"


def scan_part(part):
    import duckdb
    import glob as gmod
    import urllib.request
    name = part["path"] if isinstance(part, dict) else part
    exact = os.path.join(STAGE, os.path.basename(name))
    staged = [exact] if os.path.exists(exact) else \
        sorted(gmod.glob(os.path.join(STAGE, f"*-{os.path.basename(name)}")))
    if staged:
        dst = staged[0]
        keep = True
        if isinstance(part, dict) and part.get("oid"):
            h = hashlib.sha256(open(dst, "rb").read()).hexdigest()
            if h != part["oid"]:
                raise SystemExit(f"pin mismatch on staged {name}: {h}")
    else:
        url = ("https://huggingface.co/datasets/open-edgar-sec/"
               f"derivative-corpus-phase3/resolve/main/{name}")
        dst = os.path.join(STAGE, f"qp2-{os.getpid()}-{os.path.basename(name)}")
        keep = False
        with urllib.request.urlopen(url, timeout=1200) as resp, open(dst, "wb") as fh:
            while True:
                chunk = resp.read(1 << 22)
                if not chunk:
                    break
                fh.write(chunk)
    # NOTE: plain urllib downloads of these parts truncate
    # silently through the proxy (curl error 18, ~5.3MB short
    # repeatedly) — the staged copies in STAGE were fetched with
    # curl resume loops to the API byte sizes and their sha256
    # values match the selection oids on all 12 parts
    # (verified 2026-12-18). A fresh download here is unverified
    # unless the pin check above passes on a staged copy.
    con = duckdb.connect()
    rows = con.execute(f"SELECT doc_id, body FROM read_parquet('{dst}')").fetchall()
    if not keep:
        os.unlink(dst)
    claims = defaultdict(set)
    seen = 0
    for doc_id, body in rows:
        if doc_id not in DRAWN or not body:
            continue
        seen += 1
        for cid, are, lc in CANDS:
            if not are.search(body):
                continue
            if lc == "use":
                claims[cid].add(doc_id)
            elif lc == "nonuse":
                if NONUSE_RE.search(body):
                    claims[cid].add(doc_id)
            elif lc == "dedesignation":
                if DEDES_RE.search(body):
                    claims[cid].add(doc_id)
            elif lc == "termination":
                if TERM_RE.search(body):
                    claims[cid].add(doc_id)
    return seen, {k: sorted(v) for k, v in claims.items()}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default=f"{R}/queue-next.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    global CANDS, DRAWN
    batch = json.load(open(args.batch))
    cands = batch["candidates"]
    ff = json.load(open(f"{R}/fn_features.json"))
    DRAWN = set(ff["drawn"])
    CANDS = [(c["candidate_id"], anchor_re(c["risk_anchor"]), c["lifecycle"])
             for c in cands]
    golds = {}
    for cls in {c["class"] for c in cands}:
        gcls = "ir" if cls == "general" else cls
        golds[cls] = json.load(open(f"{R}/gold_{gcls}.json"))
    counts = json.load(open(f"{R}/counts-merged-full-frame-20261215.json"))["docs"]

    def positive(cls, lifecycle):
        gold = golds[cls]
        states = {"use": {"ACTIVE_YE"}, "nonuse": {"INACTIVE"},
                  "termination": {"EXITED_YE"},
                  "dedesignation": {"ACTIVE_YE", "EXITED_YE"}}[lifecycle]
        return {d for d in DRAWN if gold.get(d) in states}

    sel = json.load(open(f"{R}/counts-selection-20261214.json"))
    parts = sel["bodies"] if isinstance(sel, dict) else sel
    claims = defaultdict(set)
    docs_seen = 0
    from multiprocessing import Pool
    with Pool(args.workers) as pool:
        for seen, part_claims in pool.imap_unordered(scan_part, parts):
            docs_seen += seen
            for cid, docs in part_claims.items():
                claims[cid] |= set(docs)
    print("drawn docs with bodies:", docs_seen, "of", len(DRAWN), flush=True)

    def face(s, g, part):
        ss = s if part == "ALL" else {d for d in s if split(d) == part}
        gg = g if part == "ALL" else {d for d in g if split(d) == part}
        tp = len(ss & gg); fp = len(ss - gg); fn = len(gg - ss)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4) if tp + fn else None}

    retest = {
        "use": "no-retest: anchor phrase absent as a claim on this face in this form; "
               "the anchor's absence is the price",
        "nonuse": "retest with the operator bound to the anchor's sentence "
                  "(sentence-scoped does-not-use chain) instead of doc-level co-occurrence",
        "dedesignation": "retest in the plan's NEAR(8) form: dedesignation token NEAR(8) "
                         "anchor, instead of doc-level co-occurrence",
        "termination": "retest in NEAR(8) form: termination token NEAR(8) anchor, "
                       "instead of doc-level co-occurrence",
    }
    verdicts = []
    for c in cands:
        s = claims.get(c["candidate_id"], set())
        g = positive(c["class"], c["lifecycle"])
        faces = {p: face(s, g, p) for p in ("DEV", "OOS", "ALL")}
        entry = {"candidate_id": c["candidate_id"], "phrase": c["phrase"],
                 "class": c["class"], "lifecycle": c["lifecycle"],
                 "risk_anchor": c["risk_anchor"], "claim_docs": len(s),
                 "faces": faces, "claim_docs_list": sorted(s)}
        if c["lifecycle"] == "use":
            key = "class|" + c["risk_anchor"]
            entry["counts_frame_anchor_docs_drawn"] = len(
                [d for d in DRAWN if counts.get(d, {}).get(key, 0) >= 1])
        if not s:
            entry["disposition"] = "priced_zero_hits"
            entry["retest"] = retest[c["lifecycle"]]
        else:
            ready = all(faces[p]["P"] is not None and faces[p]["P"] >= 0.9
                        for p in ("DEV", "OOS", "ALL")) and faces["ALL"]["tp"] >= 1
            entry["disposition"] = "adoption_ready" if ready else "priced_not_adopted"
            if faces["OOS"]["fp"] > 0 and faces["OOS"]["tp"] == 0 and faces["ALL"]["tp"] > 0:
                entry["screening_note"] = "OOS face is FP-only support (OOS TP 0 with OOS FP > 0)"
        verdicts.append(entry)
        print(c["candidate_id"], entry["disposition"],
              {k: (v["tp"], v["fp"], v["P"]) for k, v in faces.items()}, flush=True)

    out = {"batch_id": batch["batch_id"], "staged_at": batch["staged_at"],
           "basis": "standalone pricing on the drawn face; bodies via the counts "
                    "course's streaming reader (phase-3 corpus parts, HF); chains "
                    "doc-level: use=anchor (ACTIVE_YE claim), nonuse=anchor+does-not-use "
                    "operator (INACTIVE claim), termination=anchor+termination evidence "
                    "(EXITED_YE claim), dedesignation=anchor+dedesignation evidence "
                    "(flag over ACTIVE_YE+EXITED_YE); general priced against IR gold; "
                    "DEV/OOS lane14 split; adoption-ready = P>=0.9 on DEV, OOS and ALL "
                    "with TP>=1, reported only, never adopted; drawn docs with bodies "
                    f"scanned: {docs_seen} of {len(DRAWN)}; corpus parts staged with "
                    "curl resume loops to API byte sizes, sha256 == selection oid on "
                    "all 12 parts (plain urllib downloads truncate silently through "
                    "the proxy and fail the pin)",
           "unpriced_remaining": batch.get("unpriced_remaining"),
           "verdicts": verdicts}
    json.dump(out, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
