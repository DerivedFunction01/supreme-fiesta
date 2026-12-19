#!/usr/bin/env python3
"""min_hits 1-to-2 tightening pricing over standing IR
records (v320-v322 lag line, local equivalent).

Per record covered by the legs products: the mh1 face
(docs with >= 1 posting unit under the record) vs the
mh2 face (docs with >= 2 posting units), priced against
IR gold on the drawn face, DEV/OOS/ALL. The guard is
the fork's gen2 lesson in our form: a tightening that
costs any DEV TP is REVERTED, never shipped; a
tightening at 0 TP loss on ALL with >= 1 FP dropped is
a pure-Pareto tightening. Unit counts are capped at 2
(the only threshold priced). Streaming over the legs
parquets; unit identity is (chunk, sentence, start,
end) so overlapping collections do not double-count.

Usage: mh_tighten.py --legs GLOB
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"
REC_RE = re.compile(r"--delta-(.+?)--([a-z0-9]+)-legs\.parquet$")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def face(claims, ga):
    out = {}
    for part in ("DEV", "OOS", "ALL"):
        s = claims if part == "ALL" else {d for d in claims if split(d) == part}
        g = ga if part == "ALL" else {d for d in ga if split(d) == part}
        tp, fp = len(s & g), len(s - g)
        out[part] = {"tp": tp, "fp": fp,
                     "P": round(tp / (tp + fp), 4) if tp + fp else None,
                     "R": round(tp / len(g), 4) if g else None}
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    gold = json.load(open(f"{R}/gold_ir.json"))
    ff = json.load(open(f"{R}/fn_features.json"))
    drawn = set(ff["drawn"])
    ga = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    counts = defaultdict(dict)  # record -> doc -> unit count (cap 2)
    seen = defaultdict(set)
    files = sorted(globmod.glob(args.legs))
    for i, p in enumerate(files):
        cur = con.execute(
            f"""SELECT record_id, doc_id, chunk_index, sentence_index,
                unit_start_tok, unit_end_tok FROM read_parquet('{p}')""")
        while True:
            rows = cur.fetchmany(8000)
            if not rows:
                break
            for rec, d, ci, si, us, ue in rows:
                if d not in drawn:
                    continue
                key = (ci, si, us, ue)
                if key in seen[(rec, d)]:
                    continue
                seen[(rec, d)].add(key)
                c = counts[rec].get(d, 0)
                if c < 2:
                    counts[rec][d] = c + 1
        if (i + 1) % 200 == 0:
            print("legs", i + 1, "/", len(files), flush=True)
    rows_out = {}
    for rec, dc in sorted(counts.items()):
        mh1 = {d for d, c in dc.items() if c >= 1}
        mh2 = {d for d, c in dc.items() if c >= 2}
        f1, f2 = face(mh1, ga), face(mh2, ga)
        dtp = f2["ALL"]["tp"] - f1["ALL"]["tp"]
        dfp = f2["ALL"]["fp"] - f1["ALL"]["fp"]
        dev_tp_loss = f2["DEV"]["tp"] < f1["DEV"]["tp"]
        verdict = ("REVERT (DEV TP loss, guard)" if dev_tp_loss else
                   "pure-Pareto tightening" if dtp == 0 and dfp < 0 else
                   "no tightening value" if dtp == 0 and dfp == 0 else
                   "costs TP on ALL")
        rows_out[rec] = {"mh1": f1, "mh2": f2, "d_tp": dtp, "d_fp": dfp,
                         "verdict": verdict}
    json.dump({"basis": "mh 1->2 tightening per standing IR record, legs-covered records only, drawn face",
               "records": rows_out},
              open(os.path.join(here, "mh-tighten-20261217.json"), "w"), indent=1)
    pareto = [r for r, v in rows_out.items() if v["verdict"] == "pure-Pareto tightening"]
    print("records priced:", len(rows_out), "| pure-Pareto:", pareto, flush=True)
    print("saved mh-tighten-20261217.json", flush=True)


if __name__ == "__main__":
    main()
