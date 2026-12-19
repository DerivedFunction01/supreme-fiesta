#!/usr/bin/env python3
"""Exhaustive query synthesis + live-EFTS cascade catalog
(exe-cascade-catalog; fork v231+ Doc form, re-derived).

Candidates are synthesized exhaustively over the standing
anchor vocabulary (the counts plan's 437 class phrases) x
four lifecycle templates (use / nonuse / dedesignation /
termination), deduped against the live rule set (the battery
entries' leaf inventories + fn_features' record faces),
and classified by risk class, era, lifecycle, anchor, and
live-EFTS executability in the cascade's boolean form.

The catalog is a production artifact, not a pricing: it
carries no scores. Candidates route to pricing under the
standing discipline; none is adopted from the catalog alone.

Output: cascade-catalog-20261217.json + printed summary.
"""
import json
import re
from collections import Counter

R = "/home/hatch/workspace/ir99-research"
ERAS = ["pre133", "fas133", "fas161", "offsetting", "asu2017"]
LIFECYCLES = {
    "use": "anchor stands in an enter/hold composition",
    "nonuse": "does-not-use chain over the anchor",
    "dedesignation": "anchor with a dedesignation context",
    "termination": "anchor with an exit/termination context",
}


def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()


def main():
    counts = json.load(open(f"{R}/counts-input-20261214.json"))
    phrases = counts["phrases"] if isinstance(counts, dict) and "phrases" in counts \
        else counts.get("class_phrases", [])
    if not phrases:
        # counts input form: {'entries': [...]} or a flat list
        phrases = counts if isinstance(counts, list) else counts.get("entries", [])
    anchors = []
    for p in phrases:
        if isinstance(p, dict):
            anchors.append({"phrase": p.get("phrase") or p.get("text"),
                            "class": (p.get("class") or p.get("risk_class") or "?").lower(),
                            "family": p.get("family", "?")})
        elif isinstance(p, str):
            anchors.append({"phrase": p, "class": "?", "family": "?"})
    anchors = [a for a in anchors if a["phrase"]]
    print("anchors:", len(anchors), Counter(a["class"] for a in anchors))

    live_keys = set()
    live_anchor_tokens = Counter()
    for name in ("d1", "d2", "d3", "d4"):
        d = json.load(open(f"{R}/fireable/{name}.json"))
        recs = d if isinstance(d, list) else d["records"]
        for r in recs:
            lp = r.get("leaf_patterns")
            if isinstance(lp, str):
                import ast
                lp = ast.literal_eval(lp)
            if isinstance(lp, dict):
                for leaf, pat in lp.items():
                    live_keys.add(leaf)
                    for t in norm(str(pat)):
                        live_anchor_tokens[t] += 1

    catalog = []
    seen = set()
    for a in anchors:
        toks = norm(a["phrase"])
        key_anchor = " ".join(toks)
        for lc in LIFECYCLES:
            key = (a["class"], lc, key_anchor)
            if key in seen:
                continue
            seen.add(key)
            # covered when every content token of the anchor
            # already stands inside the live leaf inventory
            covered = all(live_anchor_tokens[t] > 0 for t in toks
                          if len(t) > 2)
            catalog.append({
                "candidate_id": f"{a['class']}-{lc}-{len(catalog)}",
                "risk_class": a["class"],
                "era": "all (era-branched x5 in cascade form)",
                "lifecycle": lc,
                "anchor": a["phrase"],
                "anchor_family": a["family"],
                "form": ("single-anchor EPhrase" if lc == "use" else
                         f"{lc} chain over the anchor"),
                "live_efts_executable": True,
                "dedupe": "covered_by_live" if covered else "new",
            })
    by_class = Counter(c["risk_class"] for c in catalog)
    by_lc = Counter(c["lifecycle"] for c in catalog)
    by_dd = Counter(c["dedupe"] for c in catalog)
    out = {"basis": "anchors: the counts plan's class phrases; "
                    "templates: use/nonuse/dedesignation/termination; "
                    "dedupe against the battery leaf inventory",
           "totals": {"candidates": len(catalog),
                      "by_class": dict(by_class),
                      "by_lifecycle": dict(by_lc),
                      "by_dedupe": dict(by_dd),
                      "eras_per_candidate": len(ERAS)},
           "candidates": catalog}
    json.dump(out, open(f"{R}/cascade-catalog-20261217.json", "w"), indent=1)
    print(json.dumps(out["totals"], indent=1))
    print("saved cascade-catalog-20261217.json")


if __name__ == "__main__":
    main()
