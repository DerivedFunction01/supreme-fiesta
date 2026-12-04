#!/usr/bin/env python3
"""guards_leg.py — the guards leg (owner stripper direction).

Standalone bases price through regex guards (the tagger's FP
stripper), not as bare candidates. Lane 09 supplied the guard
sets as data (pricing/guards-export.json) with a binding span
convention: base token \\b<base>s?\\b case-insensitive; an
"occ" guard's match must OVERLAP the base token's character
span; a "win" guard's match may sit anywhere within ±200
chars; an occurrence is stripped when any guard fires
(first-fire attribution); a filing keeps the base when ≥1
occurrence survives all guards; guards price over the body
text as held.

This leg prices base-alone vs base+guards per (base × basis)
on the standing bases (A-fx/A-cp toward ACTIVE_YE, B-* toward
INACTIVE) in the bake-off form: derivation/pricing halves by
the shared split, survival cut held-out precision ≥ .80 with
≥ 3 pricing-half firings. Era is pre-2001 throughout — the
held store carries no post-2001 bodies; lane 09's own prices
are post-2001 and their dispositions are carried beside this
leg's verdicts, era-separated, never merged.

Per base the deliverable is one of:
  separated        — the guarded form survives the cut on at
                     least one basis (it enters the strips
                     leg of direction-pairing, with its price)
  inseparable      — neither form survives, or the guards
                     destroy a surviving alone form; failed
                     guards named from the first-fire
                     attribution (strips landing in target-
                     state units on the pricing half)
The 23 battery bases lane 09 lists as unpriced_bases carry
no guard set; they are outside this leg, named in the output
so the alone side is never read as a guards pair.
"""

import argparse
import json
import os
import re
import sys
import time

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)

import bakeoff_pass2 as bp  # noqa: E402
from kmeans_extract import body_text  # noqa: E402

WIN = 200
BASES9 = ("option", "forward", "derivative", "lock", "cap",
          "floor", "put", "call", "hedge")
BASIS_ORDER = ("A-fx", "A-cp", "B-ir", "B-fx", "B-cp", "B-cr",
               "B-eq")
CUT_PRECISION = 0.80
CUT_FIRINGS = 3


def price(units_sub, target, fires):
    """(precision toward target, firings, hits) on a unit set."""
    hits = [u for u, f in zip(units_sub, fires) if f]
    if not hits:
        return 0.0, 0, 0
    good = sum(1 for u in hits if u["state"] == target)
    return good / len(hits), len(hits), good


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--guards", required=True,
                    help="lane 09's pricing/guards-export.json")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    export = json.load(open(args.guards))
    guard_sets = {}
    for name, rec in export["bases"].items():
        guards = []
        for g in rec["guards"]:
            guards.append({
                "id": g["id"], "kind": g["kind"],
                "provenance": g.get("provenance", ""),
                "re": re.compile(g["pattern"], re.I),
            })
        guard_sets[name.lower()] = {
            "guards": guards,
            "lane09_disposition": rec.get("lane09_disposition", ""),
        }

    units, _ = bp.load_units(args.knowns, args.db_pre)
    bases = bp.make_bases(units)

    # Occurrence + guard computation, once per unit.
    base_re = {b: re.compile(rf"\b{b}s?\b", re.I) for b in BASES9}
    cache = {}
    occ = {}  # (unit idx, base) -> {"n", "surv", "strips": {gid: [in_target]}}
    unit_by_acc = {}
    for i, u in enumerate(units):
        unit_by_acc[u["accession"]] = i
    for i, u in enumerate(units):
        text = body_text(args.db_pre, u["accession"], cache)
        if text is None:
            continue
        # Guard match spans per guard id, computed once.
        spans = {}
        for b in BASES9:
            for g in guard_sets[b]["guards"]:
                if g["id"] not in spans:
                    spans[g["id"]] = [(m.start(), m.end())
                                      for m in g["re"].finditer(text)]
        for b in BASES9:
            occs = [(m.start(), m.end())
                    for m in base_re[b].finditer(text)]
            surv = 0
            strips = {}
            for (s, e) in occs:
                fired = None
                for g in guard_sets[b]["guards"]:
                    gs = spans[g["id"]]
                    if not gs:
                        continue
                    if g["kind"] == "occ":
                        hit = any(gs_ < e and s < ge
                                  for gs_, ge in gs)
                    else:  # win: match within ±WIN chars
                        hit = any(gs_ < e + WIN and s - WIN < ge
                                  for gs_, ge in gs)
                    if hit:
                        fired = g["id"]
                        break
                if fired is None:
                    surv += 1
                else:
                    strips[fired] = strips.get(fired, 0) + 1
            occ[(i, b)] = {"n": len(occs), "surv": surv,
                           "strips": strips}
    print(f"occurrences computed: {len(occ)} unit-base pairs "
          f"in {time.time() - t0:.0f}s", flush=True)

    def fires_for(unit_idx_list, b, guarded, drop_guard=None):
        out = []
        for i in unit_idx_list:
            o = occ.get((i, b))
            if o is None:
                out.append(False)
                continue
            if not guarded:
                out.append(o["n"] >= 1)
            elif drop_guard is None:
                out.append(o["surv"] >= 1)
            else:
                out.append(o["surv"] + o["strips"].get(drop_guard, 0) >= 1)
        return out

    out = {"era": "pre-2001", "population": {"units": len(units)},
           "span_convention": export.get("span_convention"),
           "unpriced_bases": [r["name"]
                              for r in export["unpriced_bases"]],
           "named_cases": export.get("named_cases"),
           "bases": {}}
    for b in BASES9:
        entry = {"lane09_disposition":
                 guard_sets[b]["lane09_disposition"],
                 "guards": [g["id"] for g in guard_sets[b]["guards"]],
                 "by_basis": {}, "verdict": None}
        separated_on = []
        alone_survives_on = []
        for bn in BASIS_ORDER:
            basis = bases[bn]
            bu = basis["units"]
            target = basis["target"]
            idx = [unit_by_acc[u["accession"]] for u in bu]
            der_i, pri_i = bp.split_basis(bu, target)
            pri_idx = [idx[i] for i in pri_i]
            pri_units = [bu[i] for i in pri_i]
            row = {"target": target, "n_pricing": len(pri_i),
                   "target_share": round(
                       sum(1 for u in pri_units
                           if u["state"] == target)
                       / max(1, len(pri_units)), 3)}
            for form, guarded in (("alone", False), ("guarded", True)):
                p, n, good = price(pri_units, target,
                                   fires_for(pri_idx, b, guarded))
                row[form] = {"precision": round(p, 3), "firings": n,
                             "hits_on_target": good,
                             "survives": p >= CUT_PRECISION
                             and n >= CUT_FIRINGS}
            # Named failed-guard price: forward's inh_npns is
            # lane 09's priced-and-dropped guard; price the
            # guarded form without it wherever it appears.
            for g in guard_sets[b]["guards"]:
                if g["id"] == "inh_npns":
                    p, n, good = price(
                        pri_units, target,
                        fires_for(pri_idx, b, True,
                                  drop_guard="inh_npns"))
                    row["guarded_without_inh_npns"] = {
                        "precision": round(p, 3), "firings": n,
                        "hits_on_target": good,
                        "survives": p >= CUT_PRECISION
                        and n >= CUT_FIRINGS}
            # First-fire attribution on the pricing half:
            # strips landing in target-state units (harmful to
            # the priced direction) vs the rest (useful).
            attr = {}
            for j, i in enumerate(pri_idx):
                o = occ.get((i, b))
                if not o:
                    continue
                in_target = pri_units[j]["state"] == target
                for gid, cnt in o["strips"].items():
                    a = attr.setdefault(
                        gid, {"in_target": 0, "off_target": 0})
                    a["in_target" if in_target else "off_target"] += cnt
            row["guard_attribution_pricing"] = attr
            entry["by_basis"][bn] = row
            if row["guarded"]["survives"]:
                separated_on.append(bn)
            if row["alone"]["survives"]:
                alone_survives_on.append(bn)
        entry["guarded_survives_on"] = separated_on
        entry["alone_survives_on"] = alone_survives_on
        # Separation is the guards' act, not the base's: the
        # guarded form must survive on a basis where the alone
        # form does not, or survive with a material precision
        # lift (>= .05) over the alone form on the same basis.
        # A ubiquitous token prices toward INACTIVE on B-cr /
        # B-eq at the basis base rate in both forms — survival
        # there in both forms is the base rate, not separation.
        true_sep = []
        max_lift = None
        for bn in BASIS_ORDER:
            row = entry["by_basis"][bn]
            lift = round(row["guarded"]["precision"]
                         - row["alone"]["precision"], 3)
            if max_lift is None or lift > max_lift[1]:
                max_lift = (bn, lift)
            if row["guarded"]["survives"] and (
                    not row["alone"]["survives"] or lift >= 0.05):
                true_sep.append(bn)
        entry["separated_on"] = true_sep
        entry["max_precision_lift"] = {"basis": max_lift[0],
                                       "lift": max_lift[1]}
        if true_sep:
            entry["verdict"] = "separated"
        elif alone_survives_on and not separated_on:
            entry["verdict"] = "guards_destroy"
        else:
            entry["verdict"] = "inseparable"
        out["bases"][b] = entry
        print(f"{b}: verdict={entry['verdict']} "
              f"separated_on={true_sep} "
              f"alone_on={alone_survives_on}", flush=True)

    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"guards leg done in {time.time() - t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
