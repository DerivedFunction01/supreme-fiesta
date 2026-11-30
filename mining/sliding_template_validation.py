#!/usr/bin/env python3
"""Sliding-window template transfer validation
(owner refinement, 2026-11-30).

For each class (fx / cp / cr / eq), the class's battery
instrument forms substitute into every ir-mined phrase
template, and the substituted sequences are counted over
the class's held gold bodies (both fixture stores, the
sliding-window counter's own normalized stream). A
template transfers to a class when its substituted
instances fire in at least --min-active-docs of the
class's ACTIVE bodies (the pass's own emission floor);
the rest are named as ir-specific for that class.

Pair templates validate at their exact signed distance:
an instrument instance whose span start stands at the
template's distance from a frame-token occurrence.

Counts only, over the mining stream; nothing here
decides usage, and no substituted instance earns a
price from its ir instance — precision prices per class
in a usage construction, under the standing rule.
"""
from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict

import sliding_window as sw
from mine_full import PhraseMatcher
from sliding_templates import instrument_forms, load_battery

CLASSES = ("fx", "cp", "cr", "eq")
PLACEHOLDER = "[INSTRUMENT]"


def substitute(template, forms):
    """All token tuples the template yields under the
    class's instrument forms."""
    toks = template.split()
    if PLACEHOLDER not in toks:
        return []
    i = toks.index(PLACEHOLDER)
    return [tuple(toks[:i]) + form + tuple(toks[i + 1:])
            for form in forms]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--templates", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--min-active-docs", type=int, default=3)
    args = ap.parse_args()
    t0 = time.time()

    tpl = json.load(open(args.templates))
    bl = load_battery(args.leaves_py)
    phrase_templates = [t["template"] for t in tpl["templates"]]
    pair_templates = tpl.get("pair_templates", [])

    out = {"instrument": "sliding-window template transfer "
                         "validation",
           "source_templates": tpl.get("instrument"),
           "min_active_docs": args.min_active_docs,
           "classes": {}}
    for cls in CLASSES:
        forms = instrument_forms(bl, cls)
        units = []
        for db in (args.db_pre, args.db_post):
            units += sw.load_units(args.knowns, db, cls)
        active = [u for u in units if u["state"] == "ACTIVE_YE"]
        inactive = [u for u in units if u["state"] == "INACTIVE"]

        # phrase templates: one Aho-Corasick pass per
        # population over all substituted instances
        instances = {}
        for ti, template in enumerate(phrase_templates):
            for sub in substitute(template, forms):
                instances[sub] = ti
        matcher = PhraseMatcher(list(instances))

        def count_pop(pop):
            occ = defaultdict(int)
            docs = defaultdict(set)
            for u in pop:
                for phrase, starts in matcher.find_all(
                        u["toks"]).items():
                    if not starts:
                        continue
                    ti = instances[phrase]
                    occ[ti] += len(starts)
                    docs[ti].add(u["accession"])
            return occ, docs

        a_occ, a_docs = count_pop(active)
        _i_occ, i_docs = count_pop(inactive)

        # pair templates: instrument instances by span
        # start (one matcher pass per unit), frame tokens
        # by position
        form_matcher = PhraseMatcher(forms)
        unit_starts = []
        for u in units:
            starts = set()
            for _ph, pos in form_matcher.find_all(
                    u["toks"]).items():
                starts.update(pos)
            unit_starts.append(starts)
        pair_rows = []
        for pt in pair_templates:
            d = pt["distance"]
            frame = pt["frame_token"]
            occ_a = 0
            docs_a = set()
            docs_i = set()
            for u, starts in zip(units, unit_starts):
                toks = u["toks"]
                if not starts:
                    continue
                hit = False
                for j, t in enumerate(toks):
                    if t == frame and (j - d) in starts:
                        hit = True
                        if u["state"] == "ACTIVE_YE":
                            occ_a += 1
                if hit:
                    (docs_a if u["state"] == "ACTIVE_YE"
                     else docs_i).add(u["accession"])
            if docs_a or docs_i:
                pair_rows.append({
                    "template": pt["template"],
                    "active_occ": occ_a,
                    "active_docs": len(docs_a),
                    "inactive_docs": len(docs_i),
                    "transferred": len(docs_a)
                    >= args.min_active_docs,
                })

        transferred, below, never = [], [], []
        for ti, template in enumerate(phrase_templates):
            ad = len(a_docs.get(ti, ()))
            row = {"template": template,
                   "active_occ": a_occ.get(ti, 0),
                   "active_docs": ad,
                   "inactive_docs": len(i_docs.get(ti, ()))}
            if ad >= args.min_active_docs:
                transferred.append(row)
            elif ad or row["inactive_docs"]:
                below.append(row)
            else:
                never.append(template)
        out["classes"][cls] = {
            "instrument_forms": [" ".join(f) for f in forms],
            "populations": {"ACTIVE_YE": len(active),
                            "INACTIVE": len(inactive)},
            "n_templates": len(phrase_templates),
            "n_transferred": len(transferred),
            "transferred": sorted(
                transferred, key=lambda r: -r["active_docs"]),
            "fired_below_floor": sorted(
                below, key=lambda r: -r["active_docs"]),
            "never_fired": never,
            "pair_templates_fired": pair_rows,
            "n_pair_transferred": sum(
                1 for r in pair_rows if r["transferred"]),
        }
        print(f"{cls}: forms {len(forms)} units {len(units)} "
              f"transferred {len(transferred)}/"
              f"{len(phrase_templates)} pairs "
              f"{out['classes'][cls]['n_pair_transferred']}")
    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
