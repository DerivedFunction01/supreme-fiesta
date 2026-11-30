#!/usr/bin/env python3
"""Pre-FAS 133 noise genre detectors (BRANCH-MODEL-SPEC
§4, R2/R7: noise inventory first, pre-133 cell first).

Three genres, seeded loose from acct-cik's standards
taxonomy (defs/acct_std.py: the register_standard ID
forms, the adoption/issuance verb fragments, the
recently-issued-pronouncements constructions) plus the
era's prose as held:

1. sfas107_fv — SFAS 107 fair-value boilerplate:
   derivatives named as a category of financial
   instruments in the fair-value footnote.
2. sfas133_adoption — SFAS 133 adoption prose in
   recently-issued-pronouncements sections, c. 1998-2001.
3. sfas130_ci — SFAS 130 comprehensive-income
   discussion.

Detection is per filing body (the genre map is a
property of the filing, shared across classes — spec
§9), keyed by accession, over the held pre-2001 fixture
bodies. A sentence matching a form marks the form and
its genre for the filing. Output: the genre form
inventory with counts, and the per-filing genre map
(accession x genre present/absent, with the filing's
gold rows joined) — the map routes to lane 13, whose
conditional-burden split (§7) is the detectors' price.
Detectors are routers under construction; nothing here
is adopted into the battery and nothing decides usage.

MENTION LEG (coordinator ruling, 2026-11-30): the map
carries both legs from this single run — alongside
genre presence, per filing x class mention flags in
the fixture's own basis terms: whether any of the
class's battery leaves fires in the body (the
leaf-firing basis of record, bakeoff_pass2.
leaf_firing_sets). Lane 13's join is then complete on
landing: mention x genre x state per filing-class.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
from collections import Counter, defaultdict

import kmeans_extract as km

STD = r"(?:SFAS|FAS|FASB\s+Statement|Statement\s+of\s+Financial\s+Accounting\s+Standards?)"
STD_NO = r"(?:Statement\s+)?(?:No\.?\s*)?"


def std_id(num):
    return rf"\b{STD}\s+{STD_NO}{num}\b"


FORMS = [
    # --- genre 1: SFAS 107 fair-value boilerplate ---
    {"id": "f107.std_id", "genre": "sfas107_fv",
     "source": "acct_std.register_standard(107)",
     "pattern": std_id(107)},
    {"id": "f107.fv_of_instruments", "genre": "sfas107_fv",
     "source": "era prose: the 107 disclosure lead-in",
     "pattern": r"fair\s+values?\s+of\s+(?:the\s+|its\s+|our\s+)?"
                r"(?:derivative\s+)?financial\s+instruments"},
    {"id": "f107.category_naming", "genre": "sfas107_fv",
     "source": "era prose: derivatives named as a category",
     "pattern": r"(?:derivative\s+(?:financial\s+)?instruments|"
                r"derivatives?\s+and\s+hedging\s+activities|"
                r"interest\s+rate\s+(?:swap|cap|floor|collar)\s+"
                r"agreements?)[^.]{0,100}financial\s+instruments|"
                r"financial\s+instruments[^.]{0,100}"
                r"(?:derivative|swap|forward\s+contract)"},
    {"id": "f107.carrying_vs_fair", "genre": "sfas107_fv",
     "source": "era prose: the 107 carrying/fair-value table",
     "pattern": r"carrying\s+(?:amount|value)[^.]{0,80}fair\s+value|"
                r"fair\s+value[^.]{0,80}carrying\s+(?:amount|value)"},
    # --- genre 2: SFAS 133 adoption prose ---
    {"id": "f133.std_id", "genre": "sfas133_adoption",
     "source": "acct_std.register_standard(133)",
     "pattern": std_id(133)},
    {"id": "f133.recently_issued", "genre": "sfas133_adoption",
     "source": "acct_std STRICT: recently issued guidance",
     "pattern": r"recently\s+issued\s+accounting\s+"
                r"(?:pronouncements|standards)"},
    {"id": "f133.adoption_frame", "genre": "sfas133_adoption",
     "source": "acct_std adoption verbs x 133 / pronouncement",
     "pattern": rf"(?:{std_id(133)}|recently\s+issued|"
                r"new\s+accounting\s+pronouncement)[^.]*"
                r"(?:adopt|implement|effective|evaluat|"
                r"does\s+not\s+expect|will\s+be\s+required)|"
                r"(?:adopt|implement)[^.]{0,60}" + std_id(133)},
    {"id": "f133.effective_date", "genre": "sfas133_adoption",
     "source": "the standard's own effective-date sentence",
     "pattern": r"effective\s+for\s+fiscal\s+years\s+beginning\s+"
                r"after\s+June\s+15,?\s+(?:1999|2000)"},
    # --- genre 3: SFAS 130 comprehensive income ---
    {"id": "f130.std_id", "genre": "sfas130_ci",
     "source": "acct_std.register_standard(130)",
     "pattern": std_id(130)},
    {"id": "f130.ci_phrase", "genre": "sfas130_ci",
     "source": "era prose: the 130 fixture phrase",
     "pattern": r"comprehensive\s+income"},
    {"id": "f130.oci_frame", "genre": "sfas130_ci",
     "source": "era prose: OCI / AOCI discussion",
     "pattern": r"other\s+comprehensive\s+income|"
                r"accumulated\s+other\s+comprehensive"},
]

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()
    t0 = time.time()

    gold = defaultdict(dict)
    gold_meta = {}
    for r in csv.DictReader(open(args.knowns)):
        gold[r["accession"]][r["risk_class"]] = r["state"]
        gold_meta[r["accession"]] = (r["cik"],
                                     int(r["fiscal_year"]))

    import sqlite3
    con = sqlite3.connect(f"file:{args.db_pre}?mode=ro",
                          uri=True)
    accessions = [r[0] for r in con.execute(
        "SELECT DISTINCT accession FROM cases ORDER BY 1")]
    con.close()

    compiled = [(f, re.compile(f["pattern"], re.IGNORECASE))
                for f in FORMS]
    form_bodies = Counter()
    form_sents = Counter()
    genre_map = {}
    cache = {}
    n_bodies = 0
    for acc in accessions:
        text = km.body_text(args.db_pre, acc, cache)
        if text is None:
            continue
        n_bodies += 1
        sents = SENT_SPLIT.split(text)
        hit_forms = set()
        for sent in sents:
            for f, rx in compiled:
                if rx.search(sent):
                    form_sents[f["id"]] += 1
                    hit_forms.add(f["id"])
        for fid in hit_forms:
            form_bodies[fid] += 1
        genres = sorted({f["genre"] for f, _ in compiled
                         if f["id"] in hit_forms})
        cik, fy = gold_meta.get(acc, (None, None))
        genre_map[acc] = {
            "cik": cik, "fy": fy,
            "genres": genres,
            "forms": sorted(hit_forms),
            "gold": gold.get(acc, {}),
        }

    # mention leg: per filing x class, any battery leaf
    # of the class fires in the body (fixture basis)
    import importlib.util
    import bakeoff_pass2 as bp
    spec = importlib.util.spec_from_file_location(
        "build_leaves", args.leaves_py)
    bl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bl)
    leaf_class = {row[0]: row[1] for row in bl.L}
    units = []
    cache2 = {}
    for acc in accessions:
        text = km.body_text(args.db_pre, acc, cache2)
        if text is None:
            continue
        units.append({"accession": acc,
                      "toks": km.tokenize(text)})
    firing = bp.leaf_firing_sets(units, args.db_pre,
                                  args.leaves_py)
    mention_counts = Counter()
    for acc, row in genre_map.items():
        fired = firing.get(acc, set())
        mention = {cls: any(leaf_class.get(l) == cls
                            for l in fired)
                   for cls in ("ir", "fx", "cp", "cr", "eq")}
        row["mention"] = mention
        for cls, m in mention.items():
            if m:
                mention_counts[cls] += 1

    genre_bodies = Counter()
    for row in genre_map.values():
        for g in row["genres"]:
            genre_bodies[g] += 1
    by_fy = defaultdict(Counter)
    for row in genre_map.values():
        for g in row["genres"]:
            by_fy[row["fy"]][g] += 1
    basis = {}
    for name, pred in (
            ("any_active", lambda g: "ACTIVE_YE" in g.values()),
            ("inactive_only", lambda g: g and
             "ACTIVE_YE" not in g.values()),
            ("not_in_gold", lambda g: not g)):
        sub = [r for r in genre_map.values() if pred(r["gold"])]
        basis[name] = {
            "filings": len(sub),
            "genres": dict(Counter(
                g for r in sub for g in r["genres"])),
        }

    out = {
        "instrument": "pre-133 noise genre detectors pass 1 "
                      "(BRANCH-MODEL-SPEC §4)",
        "population": {
            "store_accessions": len(accessions),
            "bodies_read": n_bodies,
            "in_gold": sum(1 for r in genre_map.values()
                           if r["gold"]),
        },
        "forms": [{
            "id": f["id"], "genre": f["genre"],
            "source": f["source"], "pattern": f["pattern"],
            "bodies": form_bodies[f["id"]],
            "sentences": form_sents[f["id"]],
        } for f in FORMS],
        "genres": {g: {"bodies": genre_bodies[g],
                       "share": round(genre_bodies[g]
                                      / n_bodies, 4)
                       if n_bodies else 0.0}
                   for g in ("sfas107_fv", "sfas133_adoption",
                             "sfas130_ci")},
        "by_fy": {str(fy): dict(c)
                  for fy, c in sorted(by_fy.items(),
                                      key=lambda kv: str(kv[0]))},
        "basis_splits": basis,
        "mention": {
            "basis": "any battery leaf of the class fires "
                     "in the body (leaf_firing_sets)",
            "filings_mentioning": dict(mention_counts),
        },
        "map": genre_map,
        "wall_s": round(time.time() - t0, 1),
    }
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"bodies {n_bodies} genres "
          f"{ {g: genre_bodies[g] for g in genre_bodies} } "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
