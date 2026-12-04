#!/usr/bin/env python3
"""Inflection variant price — light layer vs Porter stemming.

Owner direction (2026-11-29): inflection is a priced
tokenization variant, both readings reported, mining-side only.
Base candidate: the LIGHT layer (kmeans_extract.inflect_light —
plural/singular conflation plus possessives, named false-friend
plurals excepted). Variant leg: full Porter stemming
(snowballstemmer's porter). Priced on the same pre-2001 bases
over the normalized token stream (years + amounts), windows
identical across streams — only token identities differ — with
the ranking and PMI legs as the phrase-space readers.

Hazard accounting, named in advance: stemming merges
future/futures (a time word into a contract word) and
forwards/forward (contracts into the forward-looking token).
The price reports, per stream, the corpus token mass of the
four forms and whether each pair merges; for the light layer it
also reports the excepted pairs' would-be mass (what the
exception protects). Adoption is the coordinator's/register's
act on these numbers: the light layer is adopted only if its
numbers hold against the uninflected stream; Porter only if it
beats the light layer without paying in false merges beyond
the named accounting.

Whichever layer is adopted lives in the tokenization only:
mined candidates carry their surface-variant sets, EFTS leaf
forms enumerate surface variants, firing stays literal.

    inflection_price.py --knowns K --db-pre DB --leaves-py L
                        --out-json O

Requires: zstandard, numpy, scikit-learn, scipy, snowballstemmer.
Venue only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bakeoff_pass2 as bp  # noqa: E402
import kmeans_extract as km  # noqa: E402

from families.battery import battery_phrases, load_leaves  # noqa: E402

HAZARDS = [("future", "futures"), ("forward", "forwards")]


def mapped_units(units, fn):
    out = []
    for u in units:
        v = dict(u)
        v["windows"] = [[fn(t) for t in win] for win in u["windows"]]
        v["toks"] = [fn(t) for t in u.get("toks", [])]
        out.append(v)
    return out


def stream_price(units, battery, fn):
    mu = mapped_units(units, fn) if fn else units
    bases = bp.make_bases(mu)
    res = {}
    for name, basis in bases.items():
        rk = bp.leg_ranking(name, basis, battery)
        surv_rk = sum(1 for m in rk["methods"].values()
                      for c in m["candidates"] if c["survives"])
        pm = bp.leg_pmi(name, basis)
        surv_pm = sum(1 for c in pm["candidates"] if c["survives"])
        res[name] = {"ranking_survivors": surv_rk,
                     "pmi_survivors": surv_pm,
                     "pmi_considered": pm.get("pairs_considered")}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    units, _ = bp.load_units(args.knowns, args.db_pre,
                             keep_toks=True, intern=False,
                             normalize_amounts=True)
    battery = battery_phrases(load_leaves(args.leaves_py))

    from snowballstemmer import stemmer
    porter = stemmer("porter")

    def porter_fn(t):
        return porter.stemWord(t) if t.isalpha() else t

    def map_battery(fn):
        if fn is None:
            return battery
        return {" ".join(fn(t) for t in phrase.split())
                for phrase in battery}

    streams = {
        "normalized_uninflected": (None, battery),
        "light": (km.inflect_light, map_battery(km.inflect_light)),
        "porter": (porter_fn, map_battery(porter_fn)),
    }
    out = {"form": "inflection variant price over the normalized "
                   "stream: ranking + PMI survivors per basis per "
                   "stream, windows identical, hazard accounting "
                   "on corpus token mass",
           "streams": {}, "hazards": {}}
    base_counts = Counter()
    for u in units:
        base_counts.update(u.get("toks", []))
    for label, (fn, batt) in streams.items():
        out["streams"][label] = stream_price(units, batt, fn)
        print("stream done:", label, flush=True)
    for sing, plur in HAZARDS:
        row = {"mass_singular": base_counts.get(sing, 0),
               "mass_plural": base_counts.get(plur, 0)}
        for label, (fn, _) in streams.items():
            f = fn or (lambda t: t)
            row[label + "_merged"] = f(sing) == f(plur)
            row[label + "_form"] = f(plur)
        out["hazards"][f"{sing}/{plur}"] = row
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print("inflection price done, wall", out["wall_s"])


if __name__ == "__main__":
    main()
