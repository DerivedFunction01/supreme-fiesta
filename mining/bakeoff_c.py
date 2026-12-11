#!/usr/bin/env python3
"""Bake-off entrant leg (c): normalized n-gram / NEAR
mining, one class shard (lane 03, ML programme).

Same bases as the (a)/(b) shards (decided cells of the
class whose bodies are held in the named stores; a cell
prices only where both held sides clear the S.4 floor).
Tokenization is the NORMALIZED mining form
(kmeans_extract.tokenize_normalized): years inside the
document's own reference window collapse to one token,
non-zero amounts to one token — normalization scoped to
this mining input only; decision-stage text stays
literal. Per era-cell, over the unit windows:
  - unigram/bigram/trigram counts per side; candidates
    ranked by smoothed log-odds separation with support
    floors, emitted as candidate leaves (unranked for
    gold; lane 13 declares);
  - NEAR candidates: token pairs co-occurring inside a
    window whose joint separation exceeds both singles —
    the NEAR-leaf candidate form.
Every figure carries (assembly, instrument, bar) as in
the (a)/(b) account."""
import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kmeans_extract as km  # noqa: E402

ERAS = ["pre2001", "fas133", "fas161", "offsetting", "asu"]
RESOLVED = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")


def logodds(cands, n_a, n_i):
    out = []
    for g, (ca, ci) in cands.items():
        if ca + ci < 8 or ca < 3:
            continue
        pa = (ca + 0.5) / (n_a + 1.0)
        pi = (ci + 0.5) / (n_i + 1.0)
        out.append({"gram": " ".join(g), "n": len(g),
                    "active": ca, "inactive": ci,
                    "separation": round(math.log(pa / pi), 3)})
    out.sort(key=lambda r: (-r["separation"], -r["active"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--stores", required=True)
    ap.add_argument("--class", dest="cls", required=True)
    ap.add_argument("--out-json", required=True)
    a = ap.parse_args()
    stores = [s.strip() for s in a.stores.split(",") if s.strip()]
    rows = [r for r in csv.DictReader(open(a.knowns))
            if r["risk_class"] == a.cls and r["state"] in RESOLVED]
    caches = {s: {} for s in stores}
    units = []
    no_body = 0
    for r in rows:
        text = None
        for s in stores:
            text = km.body_text(s, r["accession"], caches[s])
            if text is not None:
                break
        fy = int(r["fiscal_year"])
        toks = []
        if text is not None:
            toks = km.tokenize_normalized(text, fy)
        else:
            no_body += 1
        units.append({"state": r["state"], "era": km.era_of(fy),
                      "toks": toks, "no_body": text is None})
    results = []
    for era in ERAS:
        cell = [u for u in units if u["era"] == era
                and u["state"] in ("ACTIVE_YE", "INACTIVE")
                and not u["no_body"]]
        n_a = sum(1 for u in cell if u["state"] == "ACTIVE_YE")
        n_i = sum(1 for u in cell if u["state"] == "INACTIVE")
        entry = {"era": era, "held": len(cell),
                 "held_active": n_a, "held_inactive": n_i}
        if n_a < 30 or n_i < 30:
            entry["verdict"] = ("specimen coverage only — held-body "
                                "sides under the S.4 floor")
            results.append(entry)
            continue
        grams = {}
        pair_counts = {}
        win_of = []
        for u in cell:
            side = 0 if u["state"] == "ACTIVE_YE" else 1
            seen = set()
            toks = u["toks"]
            for n in (1, 2, 3):
                for i in range(len(toks) - n + 1):
                    g = tuple(toks[i:i + n])
                    if g in seen:
                        continue
                    seen.add(g)
                    c = grams.setdefault(g, [0, 0])
                    c[side] += 1
            # NEAR pairs: unordered token pairs inside 40-token
            # windows, document frequency per side.
            seenp = set()
            for w0 in range(0, max(1, len(toks) - 39), 40):
                wset = set(toks[w0:w0 + 40])
                for x in wset:
                    for y in wset:
                        if x < y:
                            seenp.add((x, y))
            for p in seenp:
                c = pair_counts.setdefault(p, [0, 0])
                c[side] += 1
            win_of.append(side)
        cands = logodds(grams, n_a, n_i)
        singles = {g: v for g, v in grams.items() if len(g) == 1}
        near = []
        for (x, y), (ca, ci) in pair_counts.items():
            if ca + ci < 8 or ca < 4:
                continue
            pa = (ca + 0.5) / (n_a + 1.0)
            pi = (ci + 0.5) / (n_i + 1.0)
            joint = math.log(pa / pi)
            sx = singles.get((x,), [0, 0])
            sy = singles.get((y,), [0, 0])
            lx = math.log(((sx[0] + 0.5) / (n_a + 1.0))
                          / ((sx[1] + 0.5) / (n_i + 1.0)))
            ly = math.log(((sy[0] + 0.5) / (n_a + 1.0))
                          / ((sy[1] + 0.5) / (n_i + 1.0)))
            if joint > max(lx, ly) + 0.3:
                near.append({"pair": [x, y], "active": ca,
                             "inactive": ci,
                             "separation": round(joint, 3),
                             "best_single": round(max(lx, ly), 3)})
        near.sort(key=lambda r: (-r["separation"], -r["active"]))
        entry["candidates"] = cands[:40]
        entry["near_candidates"] = near[:25]
        results.append(entry)
        print(era, "cands", len(cands), "near", len(near), flush=True)
    out = {"class": a.cls,
           "assembly": {"knowns": Path(a.knowns).name,
                        "stores": [Path(s).name for s in stores],
                        "decided_cells_class": len(rows),
                        "no_body": no_body},
           "instrument": "bakeoff_c.py over kmeans_extract "
                         "tokenize_normalized (mining-scoped "
                         "normalization only)",
           "bar": "S.4 floor 30 per side on held-body units; "
                  "smoothed log-odds separation, support >= 8 "
                  "docs and >= 3 ACTIVE; NEAR joint beats best "
                  "single by > 0.3",
           "bases": results}
    Path(a.out_json).write_text(json.dumps(out, indent=1))
    print("DONE", a.cls)
    return 0


if __name__ == "__main__":
    sys.exit(main())
