#!/usr/bin/env python3
"""Standing discovery cycle — driver (lane 03; build priced in
mining/discovery-cycle-price.md, commissioned 2026-11-30).

One cycle: census + trigger check against the watermark;
generation stock assembled from the legs' outputs of record
(the settled smoke's ranking/PMI survivors as the opening
stock, the prose legs' survivors over the corpus as the fresh
generation); survival already priced by the legs at the
standing bar; equivalence pairs computed uniformly over the
corpus panel (full panel, cycle form — the basis named on
every candidate); NEAR variants generated mechanically over
bare tokens at the counted widths {6, 10, 15, 20} where the
pair co-occurs in the corpus at support >= 3; the accounting
check (a leg emitting zero on a non-degenerate basis is a
DEFECT — the cycle stages nothing and reports); staging at
provenance (d) in lane 13's six-field shape
(mining/discovery-candidates.jsonl form); the counts pair for
lane 02 (leaves.json in battery schema + spec note) packaged
in the same movement. The cycle writes neither the battery
nor the register; adoption is the register's act.

    discovery_cycle.py --smoke S --prose-legs P --corpus C
        --knowns K --leaves-py L --cycle N --out-dir D
        [--watermark W]

Venue only (reads the corpus artifact).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mine_pre2001 as mp  # noqa: E402
from families.battery import load_leaves  # noqa: E402
from prose_legs import stream_of  # noqa: E402
import sqlite3  # noqa: E402

WIDTHS = (6, 10, 15, 20)
CLASSES = ("ir", "fx", "cp", "cr", "eq")
COUNTS_CAP = 100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", required=True)
    ap.add_argument("--prose-legs", required=True)
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--cycle", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--watermark", default="")
    args = ap.parse_args()
    t0 = time.time()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    labels = defaultdict(dict)
    for r in csv.DictReader(open(args.knowns)):
        labels[r["accession"]][r["risk_class"]] = r["state"]
    con = sqlite3.connect(f"file:{args.corpus}?mode=ro", uri=True)
    docs = con.execute(
        "SELECT accession, cik, fy, era, n_tokens FROM docs").fetchall()
    streams, meta = {}, {}
    for acc, cik, fy, era, n in docs:
        streams[acc] = stream_of(con, acc, n)
        meta[acc] = (cik, fy, era)
    con.close()
    census = Counter()
    for acc, st in labels.items():
        if acc in meta:
            for cls in st:
                census[(meta[acc][2], cls)] += 1
    total_cells = sum(census.values())

    watermark = None
    if args.watermark and Path(args.watermark).exists():
        watermark = json.load(open(args.watermark))
    if watermark is None:
        trigger = {"state": "initial", "growth_total": None}
    else:
        prev = {tuple(k.split("/")): v
                for k, v in watermark["cells"].items()}
        growth = {k: census.get(k, 0) - prev.get(k, 0)
                  for k in set(census) | set(prev)}
        trigger = {
            "state": "fired" if (sum(growth.values()) >= 150
                                 or max(growth.values()) >= 40)
            else "below",
            "growth_total": sum(growth.values()),
            "growth_max_cell": max(growth.values()) if growth else 0}

    leaves_mod = load_leaves(args.leaves_py).module
    simple_by_class = defaultdict(list)
    anchor_tokens = defaultdict(set)
    for row in leaves_mod.L:
        cls = row[0].split(".")[0]
        if cls not in CLASSES:
            continue
        parsed = mp.leaf_operands(row[3])
        if parsed[0] == "near":
            for op in (parsed[1], parsed[3]):
                anchor_tokens[cls].update(
                    op[1] if op[0] == "terms" else op[1])
        else:
            simple_by_class[cls].append(parsed)
            if parsed[1][0] == "terms":
                anchor_tokens[cls].update(parsed[1][1])

    # ---- generation stock -------------------------------------
    stock = {}   # (term, cls, era, target) -> cand
    accounting = Counter()

    def stage(term, cls, era, target, leg, price):
        key = (term, cls, era, target)
        accounting[(leg, era, cls, target, "survived")] += 1
        cur = stock.get(key)
        if cur is None or (price or {}).get("precision", 0) > \
                (cur["price"] or {}).get("precision", 0):
            stock[key] = {"term": term, "class": cls, "era": era,
                          "target": target, "leg": leg,
                          "price": price}

    smoke = json.load(open(args.smoke))
    for basis, v in smoke["ranking"].items():
        side, cls = basis.split("-")
        target = "ACTIVE_YE" if side == "A" else "INACTIVE"
        for method, mv in v["methods"].items():
            for c in mv.get("candidates", []):
                accounting[("ranking", "pre2001", cls, target,
                            "emitted")] += 1
                if c.get("survives"):
                    stage(c["term"], cls, "pre2001", target,
                          "ranking", c["price"])
    for basis, v in smoke["pmi"].items():
        side, cls = basis.split("-")
        target = "ACTIVE_YE" if side == "A" else "INACTIVE"
        for c in v["candidates"]:
            accounting[("pmi", "pre2001", cls, target,
                        "emitted")] += 1
            if c.get("survives"):
                stage(" ".join(c["pair"]), cls, "pre2001", target,
                      "pmi", c["price"])

    legs = json.load(open(args.prose_legs))
    for basis, v in legs["bases"].items():
        era, tagcls = basis.split("/")
        side, cls = tagcls.split("-")
        target = "ACTIVE_YE" if side == "A" else "INACTIVE"
        accounting[("prose", era, cls, target, "emitted")] += \
            v["candidates_priced"]
        for s in v["survivors"]:
            stage(s["term"], cls, era, target,
                  f"prose-{s['kind']}",
                  {"firings": s["pricing_firings"],
                   "precision": s["precision"],
                   "recall_share": s["recall"]})

    # ---- accounting check --------------------------------------
    defects = []
    bases_seen = {(era, cls, target)
                  for (leg, era, cls, target, kind)
                  in accounting}
    for (era, cls, target) in sorted(bases_seen):
        units = [acc for acc, st in labels.items()
                 if acc in meta and meta[acc][2] == era
                 and cls in st]
        positives = sum(1 for acc in units
                        if labels[acc][cls] == target)
        degenerate = len(units) < 12 or positives == 0
        for leg in {k[0] for k in accounting
                    if k[1] == era and k[2] == cls
                    and k[3] == target}:
            # per-kind staging legs (prose-gap, prose-suffix)
            # record survived under their own names; emission
            # is recorded under the parent leg (prose) from the
            # legs file's candidates_priced — judge the family.
            fam = "prose" if leg.startswith("prose-") else leg
            emitted = accounting.get(
                (fam, era, cls, target, "emitted"), 0)
            if emitted == 0 and not degenerate:
                defects.append(
                    f"{leg} emitted zero on non-degenerate basis "
                    f"{era}/{cls}/{target} (units {len(units)}, "
                    f"positives {positives})")

    # ---- uniform panel pairs + specimens ------------------------
    panel = {}
    for (era, cls, target) in bases_seen:
        units = [acc for acc, st in labels.items()
                 if acc in meta and meta[acc][2] == era
                 and cls in st]
        panel[(era, cls, target)] = units

    index = {}
    for acc, toks in streams.items():
        ix = defaultdict(list)
        for i, t in enumerate(toks):
            ix[t].append(i)
        index[acc] = ix

    def fires_of(term, acc):
        g = tuple(term.split())
        toks = streams[acc]
        n = len(g)
        return any(tuple(toks[p:p + n]) == g
                   for p in index[acc].get(g[0], ()))

    def detector_set(cls, acc):
        toks = streams[acc]
        return any(mp.leaf_fires(toks, p)
                   for p in simple_by_class[cls])

    candidates = []
    leaves = []
    near_variants = []
    if not defects:
        det_cache = {}
        for key, cand in sorted(stock.items()):
            term, cls, era, target = key
            units = panel[(era, cls, target)]
            fires = [a for a in units if fires_of(term, a)]
            tp = [a for a in fires if labels[a][cls] == target]
            fp = [a for a in fires if labels[a][cls] != target]
            for a in units:
                if (cls, a) not in det_cache:
                    det_cache[(cls, a)] = detector_set(cls, a)
            base_tp = sum(1 for a in units
                          if det_cache[(cls, a)] and labels[a][cls] == target)
            base_fp = sum(1 for a in units
                          if det_cache[(cls, a)] and labels[a][cls] != target)
            new_tp = sum(1 for a in units if labels[a][cls] == target
                         and (det_cache[(cls, a)] or a in fires))
            new_fp = sum(1 for a in units if labels[a][cls] != target
                         and (det_cache[(cls, a)] or a in fires))
            npos = sum(1 for a in units if labels[a][cls] == target)
            b_prec = base_tp / (base_tp + base_fp) if base_tp + base_fp else None
            n_prec = new_tp / (new_tp + new_fp) if new_tp + new_fp else None
            b_rec = base_tp / npos if npos else None
            n_rec = new_tp / npos if npos else None
            pair = {
                "recall_side": {
                    "recall_delta": None if b_rec is None
                    else round(n_rec - b_rec, 3),
                    "precision_delta": None
                    if b_prec is None or n_prec is None
                    else round(n_prec - b_prec, 3)},
                "precision_side": {
                    "fp_admitted": new_fp - base_fp,
                    "true_gain": new_tp - base_tp,
                    "fp_per_true_gain": (
                        round((new_fp - base_fp) / (new_tp - base_tp), 3)
                        if new_tp > base_tp else None),
                    "precision_delta": None
                    if b_prec is None or n_prec is None
                    else round(n_prec - b_prec, 3),
                    "recall_gained": None if b_rec is None
                    else round(n_rec - b_rec, 3)}}
            direction = ("recall-side" if new_tp > base_tp
                         else "precision-side")
            rec = {
                "leaf": {"term": term,
                         "set_joining": f"{cls} hit set ({target})"},
                "scope": {"class": cls, "era": era},
                "direction_and_numbers": {
                    "direction": direction, "pair": pair,
                    "held_out_price": cand["price"],
                    "ranked": False},
                "gold_basis": {
                    "population": f"prose corpus panel {era}/{cls}: "
                                  f"{len(units)} gold units, full "
                                  f"panel pair (cycle form)",
                    "counts_reference": "register knowns.csv at "
                                        "cycle run; corpus artifact"},
                "specimens": {
                    "tp": tp[:5], "fp": fp[:5]},
                "provenance": f"(d) discovery cycle {args.cycle}: "
                              f"{cand['leg']} leg, staged by "
                              f"discovery_cycle.py"}
            candidates.append(rec)
            accounting[(cand["leg"], era, cls, target,
                        "staged")] += 1
            # NEAR variants over bare tokens, corpus-supported.
            toks_of_term = term.split()
            if len(toks_of_term) == 1 and toks_of_term[0].isalpha():
                t = toks_of_term[0]
                for a in sorted(anchor_tokens[cls]):
                    if a == t or not a.isalpha():
                        continue
                    for w in WIDTHS:
                        sup = 0
                        for acc in units:
                            pa = index[acc].get(t, ())
                            pb = index[acc].get(a, ())
                            if pa and pb and any(
                                    abs(p - q) <= w
                                    for p in pa for q in pb):
                                sup += 1
                        if sup >= 3:
                            near_variants.append({
                                "term": f"{t} NEAR({w}) {a}",
                                "class": cls, "era": era,
                                "target": target, "support": sup,
                                "base_term": t, "anchor": a,
                                "width": w})
        # counts pair: phrase leaves first, then NEAR variants
        # by support, capped; overflow stays staged-only.
        seq = 0
        overflow = 0
        for rec in candidates:
            if len(leaves) >= COUNTS_CAP:
                overflow += 1
                continue
            seq += 1
            term = rec["leaf"]["term"]
            cls = rec["scope"]["class"]
            q = f'"{term}"' if " " in term else term
            leaves.append({
                "id": f"d03.c{args.cycle}.{seq:03d}",
                "class": cls, "kind": "phrase", "query": q,
                "source": rec["provenance"], "role": "evidence"})
        near_variants.sort(key=lambda r: -r["support"])
        for nv in near_variants:
            if len(leaves) >= COUNTS_CAP:
                overflow += 1
                continue
            seq += 1
            leaves.append({
                "id": f"d03.c{args.cycle}.{seq:03d}",
                "class": nv["class"], "kind": "near",
                "query": nv["term"],
                "source": f"(d) discovery cycle {args.cycle}: "
                          f"NEAR variant of {nv['base_term']} x "
                          f"{nv['anchor']}, corpus support "
                          f"{nv['support']}",
                "role": "evidence"})
    else:
        overflow = 0

    if not defects:
        note = f"""# Discovery cycle {args.cycle} — counts spec note (lane 03 -> lane 02)

Pair: `mining/discovery-leaves.json` (this note's companion,
{len(leaves)} leaves) — count in the file's leaf order.

Construction rules: phrase leaves are the cycle's staged
survivors (ranking / PMI / prose gap+suffix legs over the gold
basis, survival at the standing bar: held-out precision >= .80,
>= 3 pricing-half firings), query = the quoted phrase itself.
NEAR variants are mechanical: a staged single-token term x the
class's instrument anchors x the counted widths {{6, 10, 15,
20}}, bare tokens only, staged where the pair co-occurs within
the width in the gold corpus at support >= 3 docs. Counting
order: phrase leaves first (candidate-file order), then NEAR
variants by corpus support descending.

Relaxations from the leaves' intent, named: (1) PMI pairs were
priced at co-occurrence width 5 in the deriving leg; as counted
leaves they ride the nearest counted width, NEAR(6) — a
one-token widening, stated here per the interface. (2) The
counts pair is capped at {COUNTS_CAP} leaves this cycle
({overflow} NEAR variants remain staged at lane 13 only and
ride the next cycle's pair). (3) Equivalence pairs on the
candidates were computed on the full corpus panel (cycle
form), not on a held-out half; the survival price each
candidate carries is the deriving leg's held-out price.

Source strings carry the (d) provenance naming the deriving
pass, per leaf. Role is "evidence" throughout.
"""
        (out / "discovery-counts-note.md").write_text(note)

    account = {
        "cycle": args.cycle,
        "trigger": trigger,
        "census_cells": {f"{e}/{c}": n
                         for (e, c), n in sorted(census.items())},
        "census_total": total_cells,
        "accounting": {"/".join(k): v
                       for k, v in sorted(accounting.items())},
        "defects": defects,
        "staged_candidates": len(candidates) if not defects else 0,
        "near_variants_generated": len(near_variants)
        if not defects else 0,
        "counts_leaves": len(leaves) if not defects else 0,
        "counts_overflow_staged_only": overflow if not defects else 0,
        "wall_s": round(time.time() - t0, 1)}
    json.dump(account, open(out / "discovery-cycle-account.json", "w"),
              indent=1)
    if not defects:
        with open(out / "discovery-candidates.jsonl", "w") as fh:
            for rec in candidates:
                fh.write(json.dumps(rec) + "\n")
        json.dump(leaves, open(out / "discovery-leaves.json", "w"),
                  indent=1)
        wm = {"cycle": args.cycle, "cells": account["census_cells"],
              "total": total_cells}
        json.dump(wm, open(out / "discovery-watermark.json", "w"),
                  indent=1)
    print("cycle", args.cycle, "defects:", len(defects),
          "staged:", account["staged_candidates"],
          "leaves:", account["counts_leaves"],
          "wall", account["wall_s"])
    if not defects:
        print("CYCLE_OK", flush=True)


if __name__ == "__main__":
    main()
