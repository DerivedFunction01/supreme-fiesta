#!/usr/bin/env python3
"""Cross-class domain-semantics scanner (lag commission
2026-12-18, fork v367 audit_domain_semantics re-derived).

Convicts rule stems that pair one risk class's stem with a
noun distinctive to a different class (an IR stem crossed
with a commodity token, etc.) before pricing.

Class-noun sets are derived from our own catalog of
record: a token is distinctive to class X when it appears
in >= MIN_ANCHORS anchors of X and in zero anchors of
every other class (general excluded — its anchors are
class-neutral cores by construction). A class candidate
or battery record is convicted when its stem carries a
distinctive noun of a different class. General-class
candidates are reported informationally only.

Inventory: cascade catalog candidates, battery records
d1-d4 (stem nouns from leaf_patterns literals),
origination-ledger forms.

Usage: domain_semantics.py [--out PATH]
"""
import json
import os
import re

R = "/home/hatch/workspace/ir99-research"
MIN_ANCHORS = 3
TOKRE = re.compile(r"[a-z]+")
CLASSES = ("ir", "fx", "cp", "cr", "eq")


def toks(text):
    return TOKRE.findall(text.lower())


def leaf_stem(pattern):
    """Literal stem of a leaf regex: '(?i)\\bswaps?\\b' -> 'swap'."""
    p = pattern.replace("(?i)", "")
    p = re.sub(r"\\b", "", p)
    p = re.sub(r"[^a-zA-Z?]", "", p).lower()
    if p.endswith("s?"):
        p = p[:-2] + "s"
    return p.rstrip("?")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "ds-stage/domain-semantics-20261218.json")
    args = ap.parse_args()

    catalog = json.load(open(f"{R}/cascade-catalog-20261217.json"))
    cands = catalog["candidates"]

    # --- derive class-noun sets from the catalog itself ---
    token_classes = {}   # token -> {class: anchor count}
    phrase_classes = {}  # anchor bigram -> {class: anchor count}
    for c in cands:
        rc = c["risk_class"]
        if rc not in CLASSES:
            continue
        tt = toks(c["anchor"])
        for t in set(tt):
            token_classes.setdefault(t, {}).setdefault(rc, 0)
            token_classes[t][rc] += 1
        for bg in set(zip(tt, tt[1:])):
            phrase_classes.setdefault(bg, {}).setdefault(rc, 0)
            phrase_classes[bg][rc] += 1

    def _distinct(per_map):
        out = {}
        for key, per in per_map.items():
            homes = [rc for rc, n in per.items() if n >= MIN_ANCHORS]
            if len(homes) == 1 and sum(per.values()) == per[homes[0]]:
                out[key] = homes[0]
        return out

    distinctive = _distinct(token_classes)        # token -> home class
    dist_phrases = _distinct(phrase_classes)      # bigram -> home class
    by_class = {rc: sorted(t for t, h in distinctive.items() if h == rc)
                for rc in CLASSES}
    phrases_by_class = {rc: sorted(" ".join(p) for p, h in
                                   dist_phrases.items() if h == rc)
                        for rc in CLASSES}

    def convict(owner_class, stem_tokens):
        """Gate form: phrase-level conviction only. Class idioms
        live in phrases ('total return', 'natural gas',
        'credit default'); a bare token flag is a watch item,
        not a conviction — specimen: battery D1-F15, whose
        'total' is the ordinary word in 'total notional
        value', flagged by the v1 token form and cleared
        here."""
        out = []
        for bg in set(zip(stem_tokens, stem_tokens[1:])):
            home = dist_phrases.get(bg)
            if home and home != owner_class:
                out.append({"phrase": " ".join(bg), "home_class": home})
        return out

    def watch(owner_class, stem_tokens):
        out = []
        for t in sorted(set(stem_tokens)):
            home = distinctive.get(t)
            if home and home != owner_class:
                out.append({"token": t, "home_class": home})
        return out

    violations = []
    watch_items = []
    general_notes = []

    # --- catalog candidates ---
    n_cat = 0
    for c in cands:
        rc = c["risk_class"]
        if rc == "general":
            hits = [{"token": t, "home_class": distinctive[t]}
                    for t in set(toks(c["anchor"])) if t in distinctive]
            if hits:
                general_notes.append({"id": c["candidate_id"],
                                      "anchor": c["anchor"], "hits": hits})
            continue
        n_cat += 1
        tt = toks(c["anchor"])
        v = convict(rc, tt)
        if v:
            violations.append({"source": "catalog", "id": c["candidate_id"],
                               "risk_class": rc, "anchor": c["anchor"],
                               "lifecycle": c["lifecycle"],
                               "offending": v})
        else:
            w = watch(rc, tt)
            if w:
                watch_items.append({"source": "catalog",
                                    "id": c["candidate_id"],
                                    "risk_class": rc, "anchor": c["anchor"],
                                    "watch": w})

    # --- battery records (d1-d4): stem sequence in expression
    # order (the sentence path), leaves resolved to literals ---
    battery = []
    for name in ("d1", "d2", "d3", "d4"):
        data = json.load(open(f"{R}/fireable/{name}.json"))
        recs = data if isinstance(data, list) else data.get("records", [])
        battery.extend(recs)
    n_bat = 0
    for rec in battery:
        rc = (rec.get("risk_class") or rec.get("class") or "ir").lower()
        leaves = rec.get("leaf_patterns") or {}
        if not leaves or "expression" not in rec:
            continue
        seq = []
        for leaf in re.findall(r"(?:tok|amt|verb|date)\.[a-z_]+",
                               rec["expression"]):
            if leaf in leaves:
                seq.extend(toks(leaf_stem(leaves[leaf])))
        if not seq:
            continue
        n_bat += 1
        v = convict(rc, seq)
        if v:
            violations.append({"source": "battery",
                               "id": rec.get("form_id") or rec.get("id"),
                               "risk_class": rc, "stems": seq,
                               "offending": v})
        else:
            w = watch(rc, seq)
            if w:
                watch_items.append({"source": "battery",
                                    "id": rec.get("form_id") or rec.get("id"),
                                    "risk_class": rc, "watch": w})

    # --- originated forms ---
    n_org = 0
    led = f"{R}/origination-ledger.jsonl"
    if os.path.exists(led):
        for line in open(led):
            line = line.strip()
            if not line:
                continue
            e = json.loads(line)
            rc = (e.get("class") or "ir").lower()
            n_org += 1
            tt = toks(e.get("anchor") or e.get("form", ""))
            v = convict(rc, tt)
            if v:
                violations.append({"source": "origination",
                                   "id": e.get("id"), "risk_class": rc,
                                   "anchor": e.get("anchor"),
                                   "offending": v})
            else:
                w = watch(rc, tt)
                if w:
                    watch_items.append({"source": "origination",
                                        "id": e.get("id"), "risk_class": rc,
                                        "watch": w})

    # --- generation surface: slot x bigram crosses (the
    # bigram miner's candidate space). A national-adjective
    # or currency slot is FX-domain; an instrument bigram
    # carries its phrase's home class. A cross pairing an
    # FX slot with a non-FX distinctive bigram (or any
    # class-distinctive slot with another class's bigram,
    # were slots classed) is the spurious-pairing form. ---
    crosses = []
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "bm", f"{R}/bigram_mine2.py")
        bm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bm)
        fx_slots = {t for kind, t in bm.SLOTS if kind == "nat"}
        for s in sorted(fx_slots):
            for bg in bm.BIGRAMS:
                home = dist_phrases.get(bg)
                if home and home != "fx":
                    crosses.append({"slot": s, "bigram": " ".join(bg),
                                    "bigram_home_class": home})
    except Exception as exc:  # miner import is best-effort
        crosses = [{"error": str(exc)}]

    result = {
        "basis": "class-noun sets derived from cascade-catalog-20261217 "
                 f"anchors (distinctive = >={MIN_ANCHORS} anchors of one "
                 "class, zero of any other); conviction (gate form) = "
                 "class stem carrying another class's distinctive "
                 "PHRASE; bare-token flags are watch items only "
                 "(v1 specimen D1-F15 'total' cleared: ordinary word "
                 "in 'total notional value', not the EQ idiom)",
        "distinctive_nouns": by_class,
        "distinctive_phrases": phrases_by_class,
        "scanned": {"catalog_class_candidates": n_cat,
                    "battery_records": n_bat,
                    "originated_forms": n_org,
                    "slot_bigram_crosses_convicted": len(crosses)},
        "violations": violations,
        "watch_items": watch_items,
        "crosses": crosses,
        "general_notes": general_notes,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("distinctive nouns:", {k: len(v) for k, v in by_class.items()})
    print("distinctive phrases:",
          {k: len(v) for k, v in phrases_by_class.items()})
    print("scanned:", result["scanned"])
    print("violations:", len(violations),
          "| watch items:", len(watch_items),
          "| general notes:", len(general_notes))
    for v in violations[:20]:
        print(" CONVICT", v["source"], v["id"], v["risk_class"],
              "->", v["offending"])
    for w in watch_items[:10]:
        print(" WATCH", w["source"], w["id"], w["risk_class"],
              "->", w["watch"])
    for x in crosses[:10]:
        print(" CROSS", x)
    print("saved", args.out)


if __name__ == "__main__":
    main()
