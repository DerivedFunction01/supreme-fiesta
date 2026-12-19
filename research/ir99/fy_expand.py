#!/usr/bin/env python3
"""Systematic {fy_p1}/{fy_m1}-anchored EXPAND sweep
(lag commission 2026-12-18, fork v383 re-derived).

Candidate: (class, anchor, direction) — a unit carrying
the class anchor phrase AND a year token equal to the
doc's own fiscal year + 1 (fy_p1) or - 1 (fy_m1). Years
are compared relative to the doc's fiscal year (the
reference year), never as absolute filters. Multi-leg
form: anchor leg + year leg, same unit.

Screened across all five classes (EQ and CR first in
the report — the fork's weakest OOS recall faces, and
the commission's order) against per-class gold on the
drawn face, DEV/OOS/ALL. Acceptance screen is the
fork's: zero-bleed (DEV FP = 0 AND OOS FP = 0, TP >= 1);
M-b gate status reported alongside. For IR, new-claims
vs the standing gated composition are also priced; for
the other classes no composed stack face is held in
this frame, so standalone zero-bleed is the screen and
composed pricing is named as the follow-on.

One bounded streaming pass (pool filter in-query);
Python holds only per-doc hit sets for drawn docs.

Usage: fy_expand.py [--out PATH]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
POSTINGS = "/home/hatch/workspace/tmp-gate/ts-stage/postings-*.parquet"
YEARRE = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
CLASSES = ("eq", "cr", "ir", "fx", "cp")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def anchor_re(anchors):
    alt = "|".join(re.escape(a).replace(r"\ ", r"[^a-z0-9]+")
                   for a in sorted(anchors, key=len, reverse=True))
    return re.compile(r"(?<![a-z0-9])(" + alt + r")(?![a-z0-9])")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "fy-stage/fy-expand-20261218.json")
    args = ap.parse_args()

    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    golds = {}
    gold_active = {}
    for cls in CLASSES:
        g = json.load(open(f"{R}/gold_{cls}.json"))
        golds[cls] = g
        gold_active[cls] = {d for d in drawn if g.get(d) == "ACTIVE_YE"}
    comp = json.load(open(f"{R}/composition-claimed-20261213.json"))
    gated = set(comp["gated"])

    catalog = json.load(open(f"{R}/cascade-catalog-20261217.json"))
    anchors = defaultdict(set)
    for cand in catalog["candidates"]:
        if cand["risk_class"] in CLASSES:
            anchors[cand["risk_class"]].add(cand["anchor"])
    res = {cls: anchor_re(anchors[cls]) for cls in CLASSES}
    print("anchors per class:", {c: len(anchors[c]) for c in CLASSES},
          flush=True)

    # hits[(cls, anchor, direction)] -> doc set
    hits = defaultdict(set)
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='3GB'")
    inlist = ",".join(f"'{d}'" for d in sorted(drawn))
    for p in sorted(globmod.glob(POSTINGS)):
        cur = con.execute(
            f"""SELECT doc_id, unit_text FROM read_parquet('{p}')
                WHERE unit_text IS NOT NULL
                  AND doc_id IN ({inlist})""")
        while True:
            rows = cur.fetchmany(256)
            if not rows:
                break
            for d, t in rows:
                fy = int(d.rsplit("_", 1)[1])
                low = t.lower()
                years = {int(y) for y in YEARRE.findall(low)}
                dirs = []
                if fy + 1 in years:
                    dirs.append("fy_p1")
                if fy - 1 in years:
                    dirs.append("fy_m1")
                if not dirs:
                    continue
                for cls in CLASSES:
                    for m in res[cls].finditer(low):
                        anchor = re.sub(r"[^a-z0-9]+", " ",
                                        m.group(1)).strip()
                        for dr in dirs:
                            hits[(cls, anchor, dr)].add(d)
        print("streamed", p.rsplit("/", 1)[-1], flush=True)
    con.close()
    print("candidates with hits:", len(hits), flush=True)

    def face(cls, docs, part):
        ga = gold_active[cls] if part == "ALL" else \
            {d for d in gold_active[cls] if split(d) == part}
        sel = docs if part == "ALL" else \
            {d for d in docs if split(d) == part}
        tp = len(sel & ga)
        fp = len(sel - ga)
        return {"tp": tp, "fp": fp,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / len(ga), 4) if ga else None}

    results = {}
    accepted = []
    for cls in CLASSES:
        rows = []
        for (c, anchor, dr), docs in sorted(hits.items()):
            if c != cls:
                continue
            faces = {p: face(cls, docs, p) for p in ("DEV", "OOS", "ALL")}
            if faces["ALL"]["tp"] == 0 and faces["ALL"]["fp"] == 0:
                continue
            zero_bleed = faces["DEV"]["fp"] == 0 and \
                faces["OOS"]["fp"] == 0 and faces["ALL"]["tp"] >= 1
            mb = faces["DEV"]["P"] is not None and faces["DEV"]["P"] >= 0.9 \
                and faces["OOS"]["P"] is not None and faces["OOS"]["P"] >= 0.9 \
                and faces["ALL"]["tp"] >= 8
            row = {"anchor": anchor, "direction": dr,
                   "docs": len(docs), "faces": faces,
                   "zero_bleed": zero_bleed, "mb_gate": mb}
            if cls == "ir":
                new = docs - gated
                row["new_claims"] = len(new)
                row["new_faces"] = {p: face(cls, new, p)
                                    for p in ("DEV", "OOS", "ALL")}
            rows.append(row)
            if zero_bleed:
                accepted.append({"class": cls, **row})
        rows.sort(key=lambda r: (-r["faces"]["ALL"]["tp"],
                                 r["faces"]["ALL"]["fp"]))
        results[cls] = rows
        print(f"{cls}: priced {len(rows)} | zero-bleed "
              f"{sum(1 for r in rows if r['zero_bleed'])}", flush=True)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump({"basis": "fy_p1/fy_m1-anchored EXPAND sweep; anchor "
                        "+ adjacent-year leg in the same unit; "
                        "per-class gold on the drawn face; zero-bleed "
                        "screen (DEV FP = 0 AND OOS FP = 0, TP >= 1); "
                        "M-b status alongside; nothing adopted",
               "accepted_zero_bleed": accepted,
               "results": results}, open(args.out, "w"), indent=1)
    print("zero-bleed accepted:", len(accepted))
    for a in accepted:
        print("  ZB", a["class"], a["anchor"], a["direction"],
              a["faces"]["ALL"], flush=True)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
