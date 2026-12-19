#!/usr/bin/env python3
"""DEV-FN domain-phrase enrichment probe, IR/EQ/CR
(exe-fn-enrichment; fork v284 form, re-derived).

Per class: FN = drawn-face gold-active docs the class's
standing claim face misses (IR: the struck stack; EQ/CR:
the counts screen's class-user face, the programme's
standing claim face for those classes); NEG = drawn-face
gold-inactive docs. Domain phrases = the counts plan's
per-class phrase lists (unique attribution), counted per
doc in the counts close of record. Enrichment: a phrase
is enriched when its FN support is >= 3 docs and its FN
share is >= 5x its NEG share. STD15-form sweeps around
the enriched phrases: the phrase's doc set (count >= 1,
and >= 2 as the mh variant) priced as NEW claims against
the class's claim face, DEV/OOS mandatory; adoption only
where the new-claims precision holds at the bar (.9) on
both halves with at least one new TP (rule 14).

Usage: fn_enrich.py [--out PATH]
"""
import hashlib
import json
import os
from collections import defaultdict

R = "/home/hatch/workspace/ir99-research"


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"{R}/fn-enrich-20261217.json")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])
    golds = {c: json.load(open(beside(f"gold_{c}.json", f"{R}/gold_{c}.json")))
             for c in ("ir", "eq", "cr")}
    counts = json.load(open(beside("counts-merged-full-frame-20261215.json",
                                   f"{R}/counts-merged-full-frame-20261215.json")))["docs"]
    dec = json.load(open(beside("counts-merged-full-decisions-20261215.json",
                                f"{R}/counts-merged-full-decisions-20261215.json")))
    # the per-doc decisions map stands under 'decisions'
    # ('users' in that file is the USER count, not the map)
    doc_dec = dec.get("decisions") or {}
    cin = json.load(open(beside("counts-input-20261214.json",
                                f"{R}/counts-input-20261214.json")))
    phrase_class = {e["phrase"]: e["class"] for e in cin["class_phrases"]}

    def claimed(cls):
        if cls == "ir":
            return gated & drawn
        out = set()
        for d in drawn:
            dd = doc_dec.get(d)
            if dd and dd.get("classes", {}).get(cls, {}).get("class_user_full"):
                out.add(d)
        return out

    def score(c, part, gold_active):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    out = {}
    for cls in ("ir", "eq", "cr"):
        gold = golds[cls]
        ga = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
        neg = {d for d in drawn if gold.get(d) == "INACTIVE"}
        cl = claimed(cls)
        fn = ga - cl
        phrases = [p for p, c in phrase_class.items()
                   if c == cls or (cls == "ir" and c == "general")]
        # per-phrase doc counts over the drawn face
        pdocs = defaultdict(dict)  # phrase -> doc -> count
        for d in drawn:
            for k, v in (counts.get(d) or {}).items():
                if k.startswith("class|"):
                    ph = k[6:]
                    if ph in phrase_class and (phrase_class[ph] == cls
                                               or (cls == "ir" and phrase_class[ph] == "general")):
                        pdocs[ph][d] = v
        enriched = []
        for ph in phrases:
            docs = pdocs.get(ph, {})
            fn_docs = {d for d in fn if docs.get(d, 0) >= 1}
            neg_docs = {d for d in neg if docs.get(d, 0) >= 1}
            if len(fn_docs) < 3:
                continue
            fn_share = len(fn_docs) / max(1, len(fn))
            neg_share = len(neg_docs) / max(1, len(neg))
            ratio = (fn_share / neg_share) if neg_share > 0 else float("inf")
            if ratio >= 5:
                enriched.append({"phrase": ph, "fn_support": len(fn_docs),
                                 "fn_share": round(fn_share, 4),
                                 "neg_share": round(neg_share, 4),
                                 "ratio": (round(ratio, 2) if ratio != float("inf") else "inf")})
        enriched.sort(key=lambda e: -e["fn_support"])
        sweeps = {}
        adopted = []
        for e in enriched:
            ph = e["phrase"]
            docs = pdocs.get(ph, {})
            for mh in (1, 2):
                cand = {d for d in drawn if docs.get(d, 0) >= mh}
                new = cand - cl
                if not new:
                    continue
                faces = {p: score(new, p, ga) for p in ("DEV", "OOS", "ALL")}
                key = f"{ph}|mh{mh}"
                sweeps[key] = {"new_claims": len(new), "faces": faces}
                dev, oos = faces["DEV"], faces["OOS"]
                if (dev["P"] is not None and dev["P"] >= 0.9
                        and oos["P"] is not None and oos["P"] >= 0.9
                        and faces["ALL"]["tp"] >= 1):
                    adopted.append(key)
        out[cls] = {"fn": len(fn), "neg": len(neg), "claimed": len(cl),
                    "enriched": enriched, "sweeps": sweeps, "adopted": adopted}
        print(cls, "| FN", len(fn), "NEG", len(neg), "| enriched",
              len(enriched), "| adopted", adopted, flush=True)
    json.dump({"basis": "FN vs NEG on the drawn face; phrases from the "
                        "counts plan lists counted in the counts close; "
                        "enrichment FN support >= 3 and FN share >= 5x NEG "
                        "share; sweeps as new claims, DEV/OOS mandatory",
               "classes": out}, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
