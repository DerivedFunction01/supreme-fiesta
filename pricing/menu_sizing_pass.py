#!/usr/bin/env python3
"""Instrument-menu family: body-side gold sizing pass (lane 14).

Over the held body stores only (no fetch): for every gold filing
whose body is held, detect the menu pattern per class — within a
45-token window, at least two distinct instrument nouns from the
class's set AND a position term (notional token, or the fair
value bigram). Reports, per class: gold rows with a held body by
state, menu carriers among them, and the carrier sub-clique size
distribution (max distinct nouns in a qualifying window).
"""
import csv
import json
import re
import sqlite3
import sys
from collections import defaultdict

import zstandard

SETS = {
    "ir": ["swaps", "caps", "floors", "collars", "swaptions", "futures", "forwards", "options"],
    "fx": ["forwards", "options", "swaps", "futures", "collars"],
    "cp": ["futures", "forwards", "options", "swaps", "collars"],
    "eq": ["options", "warrants", "forwards", "swaps"],
    "cr": ["swaps", "protection", "participations", "guarantees"],
}
WINDOW = 45

STORES = [
    "scratch/regbodies.sqlite",
    "scratch/stream/seg1.sqlite",
    "scratch/stream/seg2.sqlite",
    "scratch/stream/seg3.sqlite",
    "store/pre2001/fixture.sqlite",
]

TAG = re.compile(r"<[^>]+>")
TOKEN = re.compile(r"[a-z]+")


def load_bodies():
    bodies = {}  # accession -> text
    dctx = zstandard.ZstdDecompressor()
    for path in STORES:
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        except sqlite3.Error:
            continue
        tabs = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "cases" not in tabs or "body_blobs" not in tabs:
            con.close()
            continue
        case_cols = {r[1] for r in con.execute("PRAGMA table_info(cases)")}
        blob_cols = {r[1] for r in con.execute("PRAGMA table_info(body_blobs)")}
        if "accession" not in case_cols or "body_sha256" not in case_cols:
            con.close()
            continue
        blob_key = "body_sha256" if "body_sha256" in blob_cols else "body_id"
        rows = con.execute("SELECT accession, body_sha256 FROM cases").fetchall()
        blobs = {}
        for sha, blob in con.execute(f"SELECT {blob_key}, compressed_body FROM body_blobs"):
            blobs[sha] = blob
        for acc, sha in rows:
            if acc in bodies or sha not in blobs:
                continue
            try:
                raw = dctx.decompress(blobs[sha], max_output_size=64 * 1024 * 1024)
            except Exception:
                continue
            text = raw.decode("utf-8", "ignore")
            bodies[acc] = TOKEN.findall(TAG.sub(" ", text).lower())
        con.close()
    return bodies


TOKEN_CLASSES = {}
for _cls, _nouns in SETS.items():
    for _noun in _nouns:
        TOKEN_CLASSES.setdefault(_noun, []).append(_cls)


def menu_sizes(tokens):
    """Per class: max distinct class nouns in any qualifying window.

    One sliding pass for all classes at once: the window carries a
    per-class distinct-noun count and a shared position-term count.
    """
    n = len(tokens)
    fv = bytearray(n)
    for i in range(n - 1):
        if tokens[i] == "fair" and tokens[i + 1] == "value":
            fv[i] = 1
    counts = {cls: defaultdict(int) for cls in SETS}
    distinct = dict.fromkeys(SETS, 0)
    best = dict.fromkeys(SETS, 0)
    has_pos = 0
    left = 0
    for right in range(n):
        t = tokens[right]
        for cls in TOKEN_CLASSES.get(t, ()):
            if counts[cls][t] == 0:
                distinct[cls] += 1
            counts[cls][t] += 1
        if t == "notional" or fv[right]:
            has_pos += 1
        while right - left + 1 > WINDOW:
            lt = tokens[left]
            for cls in TOKEN_CLASSES.get(lt, ()):
                counts[cls][lt] -= 1
                if counts[cls][lt] == 0:
                    distinct[cls] -= 1
            if lt == "notional" or fv[left]:
                has_pos -= 1
            left += 1
        if has_pos > 0:
            for cls in SETS:
                if distinct[cls] >= 2 and distinct[cls] > best[cls]:
                    best[cls] = distinct[cls]
    return best


def main():
    gold = defaultdict(dict)  # accession -> class -> state
    with open("register/knowns.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            gold[row["accession"]][row["risk_class"]] = row["state"]
    bodies = load_bodies()
    print(f"held bodies joined: {len(bodies)}; gold accessions: {len(gold)}")
    body_sizes = {acc: menu_sizes(toks) for acc, toks in bodies.items()}
    stats = {}
    carriers = defaultdict(list)
    for cls in SETS:
        held = {"ACTIVE_YE": 0, "INACTIVE": 0, "EXITED_YE": 0, "other": 0}
        carr = {"ACTIVE_YE": 0, "INACTIVE": 0, "EXITED_YE": 0, "other": 0}
        sizes = defaultdict(int)
        for acc in bodies:
            st = gold.get(acc, {}).get(cls)
            if st is None:
                continue
            bucket = st if st in held else "other"
            held[bucket] += 1
            ms = body_sizes[acc][cls]
            if ms >= 2:
                carr[bucket] += 1
                sizes[ms] += 1
                carriers[cls].append((acc, st, ms))
        stats[cls] = {"held_by_state": held, "carriers_by_state": carr, "carrier_sizes": dict(sorted(sizes.items()))}
        print(cls, stats[cls])
    result = {"window_tokens": WINDOW, "bodies_held": len(bodies), "per_class": stats,
              "carriers": {k: v for k, v in carriers.items()}}
    with open("pricing/instrument-menu-sizing.json", "w") as fh:
        json.dump(result, fh, indent=1)
    print("wrote pricing/instrument-menu-sizing.json")


if __name__ == "__main__":
    sys.exit(main())
