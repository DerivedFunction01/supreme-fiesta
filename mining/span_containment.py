#!/usr/bin/env python3
"""Span containment (lane 13 verify commission, measure
(a)): for gold (cik, fy, class) rows with span supply,
whether all of the class's instrument mentions in the
filing body fall inside the filing's span set
(ALL_CONTAINED) or some fall outside it (NOT_CONTAINED,
with the outside-only sub-form named). P(user),
user := ACTIVE_YE, priced per side per era x class;
EXITED carried outside both rates.

Span supply: the batch span payloads (payload-cache
files named {cik}_{fy}_{class}_{span}.json); a filing's
span set for a class is its payload excerpts for that
class, located in the body by token-subsequence search
over the same canonical text the stores carry
(unlocated excerpts are counted and named; containment
judges against located spans).

A mention is an occurrence of any of the class's
battery operand phrases (the counted leaves' quoted
phrases and NEAR operands, in token form) in the body.
A mention is contained when its token span lies inside
a located span interval. Buckets per gold row:
ALL_CONTAINED (>= 1 mention, all contained),
NOT_CONTAINED (>= 1 mention outside; outside_only
sub-count where no mention is contained), NO_MENTIONS
(no class operand fires; counted, outside the priced
pair). Gold heads are knowns.csv file-order heads
(last row per key). Bodies join accession-exact from
the two fixture stores.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import time
from collections import defaultdict

import kmeans_extract as km
from mine_full import PhraseMatcher


def excerpt_of(path):
    d = json.load(open(path))
    state = d.get("state", "")
    marker = "EXCERPT:\n"
    if marker not in state:
        return None
    return state.rsplit(marker, 1)[1].strip()


def find_subseq(toks, sub):
    """First index where sub occurs in toks, or -1."""
    if not sub or len(sub) > len(toks):
        return -1
    first = sub[0]
    n, m = len(toks), len(sub)
    for i in range(n - m + 1):
        if toks[i] == first and toks[i:i + m] == sub:
            return i
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--payload-dir", required=True)
    ap.add_argument("--packets-dir", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "bl", args.leaves_py)
    bl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bl)

    # class operand phrases (token tuples)
    operands = defaultdict(set)
    for _lid, cls, _kind, query, _src, _role in bl.L:
        for ph in re.findall(r'"([^"]+)"', query):
            toks = tuple(km.tokenize(ph.lower()))
            if toks:
                operands[cls].add(toks)
        for tok in re.findall(r"\b[a-z][a-z\-]+\b", query):
            operands[cls].add((tok,))

    # span supply by (cik, fy, class)
    spans = defaultdict(list)
    for path in glob.glob(
            os.path.join(args.payload_dir, "*.json")):
        name = os.path.basename(path)[:-5]
        parts = name.split("_")
        if len(parts) < 4:
            continue
        cik, fy, cls = parts[0], parts[1], parts[2]
        ex = excerpt_of(path)
        if ex:
            spans[(cik, int(fy), cls)].append(ex)
    print(f"span keys: {len(spans)}")

    # gold heads, file order (last row per key wins)
    heads = {}
    acc_of = {}
    for r in csv.DictReader(open(args.knowns)):
        key = (r["cik"], int(r["fiscal_year"]),
               r["risk_class"])
        heads[key] = r["state"]
        acc_of[key] = r["accession"]

    matchers = {cls: PhraseMatcher(sorted(phs))
                for cls, phs in operands.items()}
    # Body sources, in order: (1) the filing's packet —
    # the body the spans were cut from; (2) the fixture
    # stores, each with its OWN cache (body_text caches
    # misses per accession, so a cache shared across
    # stores poisons the second store's lookups — the
    # pass-1 defect, cured here).
    from mine_full import html_to_text
    packet_cache = {}
    store_caches = {args.db_pre: {}, args.db_post: {}}
    body_source = {"packet": 0, "fixture": 0, "none": 0}

    def body_toks(cik, fy, acc):
        key = (cik, fy)
        if key in packet_cache:
            return packet_cache[key]
        toks = None
        p = os.path.join(args.packets_dir,
                         f"{cik}_{fy}", "packet.txt")
        if os.path.exists(p):
            raw = open(p, "rb").read()
            toks = km.tokenize(html_to_text(raw))
            body_source["packet"] += 1
        else:
            text = None
            for db in (args.db_pre, args.db_post):
                text = km.body_text(db, acc,
                                    store_caches[db])
                if text is not None:
                    break
            if text is not None:
                toks = km.tokenize(text)
                body_source["fixture"] += 1
            else:
                body_source["none"] += 1
        packet_cache[key] = toks
        return toks

    # stats[(era, cls, bucket)] = [active, other]
    stats = defaultdict(lambda: [0, 0])
    unlocated = [0, 0]  # excerpts unlocated / total
    no_body = 0
    for key, excerpts in sorted(spans.items()):
        cik, fy, cls = key
        if key not in heads:
            continue
        state = heads[key]
        if state == "EXITED_YE":
            continue
        toks = body_toks(cik, fy, acc_of[key])
        if toks is None:
            no_body += 1
            continue
        era = km.era_of(fy)
        intervals = []
        for ex in excerpts:
            sub = km.tokenize(ex.lower())
            unlocated[1] += 1
            i = find_subseq(toks, sub)
            if i < 0:
                unlocated[0] += 1
            else:
                intervals.append((i, i + len(sub)))
        mentions = []
        for phrase, starts in matchers[cls].find_all(
                toks).items():
            for s in starts:
                mentions.append((s, s + len(phrase)))
        if not mentions:
            bucket = "NO_MENTIONS"
        else:
            inside = [any(a <= s and e <= b
                          for a, b in intervals)
                      for s, e in mentions]
            if all(inside):
                bucket = "ALL_CONTAINED"
            elif any(inside):
                bucket = "NOT_CONTAINED"
            else:
                bucket = "OUTSIDE_ONLY"
        stats[(era, cls, bucket)][
            0 if state == "ACTIVE_YE" else 1] += 1

    cells = {}
    for era in ("pre2001", "fas133", "fas161",
                "offsetting", "asu"):
        for cls in ("ir", "fx", "cp", "cr", "eq"):
            row = {}
            for bucket in ("ALL_CONTAINED", "NOT_CONTAINED",
                           "OUTSIDE_ONLY", "NO_MENTIONS"):
                a, o = stats.get((era, cls, bucket), (0, 0))
                if a or o:
                    row[bucket] = {
                        "active": a, "other": o,
                        "p_user": round(a / (a + o), 4)
                        if a + o else 0.0}
            if row:
                cells[f"{era}/{cls}"] = row
    out = {"instrument": "span containment pass 1",
           "body_source": body_source,
           "span_keys": len(spans),
           "excerpts_unlocated": unlocated[0],
           "excerpts_total": unlocated[1],
           "keys_without_body": no_body,
           "cells": cells,
           "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"cells {len(cells)} unlocated "
          f"{unlocated[0]}/{unlocated[1]} no_body {no_body} "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
