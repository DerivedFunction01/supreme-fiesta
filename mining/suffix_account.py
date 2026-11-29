"""Lane 03 — suffix account pass 1: the owner theory test.

Theory (owner, via coordinator, 2026-11-29): "instruments" as a
suffix should tie to derivatives — derivative / interest-rate /
currency instruments — except in commodities and equity, where
it can carry false positives (equity instruments = the shares
themselves; debt instruments likewise).

Seeding (owner ruling, 2026-11-29): candidate derivation seeds
from acct-cik's generator output, never from Campbell's
Appendix 1 list and never from a hand list. Two derivations
price side by side on the same held-out pricing half:
  GEN    — the generator's composed space, from the battery
           extracts of record (battery/core.json's enumerated
           base x suffix cross-products) crossed with the class
           configs' PREFIX pools extracted from the defs module
           sources: [prefix] base x suffix for the instruments
           and contracts families; [prefix] swap-base forms
           (bare SWAP base + SPECIAL_SWAP) for the swap family.
  CORPUS — the harness's standing derivation (n-grams ending in
           the headword, derivation-half df >= 3), kept as the
           comparison line; the pass record notes the re-point.
Bases: the standing seven (A-fx, A-cp ACTIVE-target; B-<class>
INACTIVE-target; held population is the pre-2001 era — the only
era with held bodies). A family's firing on a unit is the union
of its candidate phrases. Bare headwords price separately as
named singles, outside the family unions. For the cp and eq
bases, the GEN instruments family's against-target firings on
the pricing half are surfaced as named specimens with context
— the false-positive account the theory predicts, named, not
pooled.
"""

from __future__ import annotations

import argparse
import ast
import itertools
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, ".")
import bakeoff_pass2 as bp  # noqa: E402
from kmeans_extract import body_text  # noqa: E402

FAMILIES = {
    "instruments": {"instruments"},
    "contracts": {"contracts"},
    "swap": {"swap", "swaps"},
}
MIN_DF = 3
SPECIMEN_BASES = ("A-cp", "B-cp", "B-eq")
SPECIMEN_CAP = 30
EXPAND_CAP = 512


# ---------------------------------------------------------------------------
# Generator-space candidate construction (GEN derivation)
# ---------------------------------------------------------------------------

def expand_term(term, cap=EXPAND_CAP):
    """Bounded surface expansion of a generator term string into
    token tuples. Handles the generator's surface grammar:
    literals, [- ] and \\s as token boundaries, (?:...) groups
    with | alternation, and ? optionals. Anything else is kept
    literal. Overflows past the cap are counted by the caller
    via the returned flag."""
    pos = 0
    n = len(term)

    def parse_alt(stop):
        nonlocal pos
        branches = [parse_seq(stop + "|")]
        while pos < n and term[pos] == "|":
            pos += 1
            branches.append(parse_seq(stop + "|"))
        out = []
        for b in branches:
            out.extend(b)
        return out

    def parse_seq(stop):
        nonlocal pos
        seqs = [""]
        while pos < n and term[pos] not in stop:
            atom = parse_atom()
            if pos < n and term[pos] == "?":
                pos += 1
                atom = atom + [""]
            seqs = [s + a for s in seqs for a in atom][:cap]
        return seqs

    def parse_atom():
        nonlocal pos
        ch = term[pos]
        if ch == "(":
            # group: (?:...), (...), or a lookaround — lookarounds
            # contribute no surface; skip them balanced.
            if term.startswith("(?<", pos) or term.startswith("(?!", pos) \
                    or term.startswith("(?=", pos):
                depth = 0
                while pos < n:
                    if term[pos] == "(":
                        depth += 1
                    elif term[pos] == ")":
                        depth -= 1
                        if depth == 0:
                            pos += 1
                            break
                    pos += 1
                return [""]
            pos += 1
            if term.startswith("?:", pos):
                pos += 2
            alts = parse_alt(")")
            if pos < n and term[pos] == ")":
                pos += 1
            return alts
        if ch == "[":
            # character class: [- ], [-\s] etc. — a token boundary
            while pos < n and term[pos] != "]":
                pos += 1
            pos += 1
            return [" "]
        if ch == "\\":
            pos += 1
            esc = term[pos] if pos < n else ""
            pos += 1
            return [" " if esc in "sS" else esc]
        pos += 1
        return [ch]

    surfaces = parse_alt("")
    toks = set()
    for s in surfaces:
        t = tuple(w for w in re.split(r"[\s\-]+", s.lower()) if w)
        if t:
            toks.add(t)
    return toks, len(surfaces) >= cap


def module_prefix_pools(path):
    """Extract a class module's DERIVATIVES PREFIX pools by AST:
    every PREFIX= expression in the module's DERIVATIVES calls,
    resolved through the module's own assignments (list literals
    and name concatenations). Returns (pool_strings, unresolved)."""
    tree = ast.parse(open(path).read())
    assigns = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            assigns[node.targets[0].id] = node.value

    def resolve(expr, seen=()):
        if isinstance(expr, ast.List):
            out = []
            for el in expr.elts:
                out.extend(resolve(el, seen))
            return out
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            return [expr.value]
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
            return resolve(expr.left, seen) + resolve(expr.right, seen)
        if isinstance(expr, ast.Name):
            if expr.id in seen or expr.id not in assigns:
                return [f"<unresolved:{expr.id}>"]
            return resolve(assigns[expr.id], seen + (expr.id,))
        return [f"<unresolved:{type(expr).__name__}>"]

    pool = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "DERIVATIVES":
            for kw in node.keywords:
                if kw.arg == "PREFIX":
                    pool.extend(resolve(kw.value))
    unresolved = sorted({p for p in pool if p.startswith("<unresolved:")})
    return sorted({p for p in pool if not p.startswith("<")}), unresolved


def gen_candidates(battery_dir, defs_dir):
    """Compose the generator's candidate space for the three
    suffix families. Returns (families, provenance) where
    families maps family -> sorted list of token tuples."""
    core = json.load(open(os.path.join(battery_dir, "core.json")))
    cross = core["expanded_base_x_suffix"] + \
        core["expanded_spec_base_x_suffix"]
    suffix_family = {"instruments?": "instruments",
                     "contracts?": "contracts"}
    fam_bases = {"instruments": [], "contracts": []}
    for e in cross:
        fam = suffix_family.get(e["suffix"])
        if fam:
            fam_bases[fam].append(e["term"])
    base_terms = {b["name"]: b["term"]
                  for b in core["bases"] + core["spec_bases"]}
    swap_terms = [base_terms["SWAP"], base_terms["SPECIAL_SWAP"]]

    prefixes = set()
    prov = {"prefix_pools": {}, "unresolved": {}}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        pool, unres = module_prefix_pools(
            os.path.join(defs_dir, f"{cls}_regex.py"))
        prov["prefix_pools"][cls] = len(pool)
        if unres:
            prov["unresolved"][cls] = unres
        for p in pool:
            toks, _ = expand_term(p)
            prefixes |= toks
    prov["prefix_surfaces"] = len(prefixes)

    def surfaces(terms):
        out = set()
        for t in terms:
            s, _ = expand_term(t)
            out |= s
        return out

    families = {}
    for fam in ("instruments", "contracts"):
        body = surfaces(fam_bases[fam])
        phrases = set(body)
        for pre in prefixes:
            for b in body:
                phrases.add(pre + b)
        families[fam] = sorted(phrases)
    swap_body = surfaces(swap_terms)
    phrases = set(swap_body)
    for pre in prefixes:
        for b in swap_body:
            phrases.add(pre + b)
    families["swap"] = sorted(phrases)
    prov["phrases"] = {fam: len(v) for fam, v in families.items()}
    prov["cross_entries"] = {fam: len(v) for fam, v in fam_bases.items()}
    return families, prov


def derive_phrases(der_units):
    """Per family: phrases (2-4 tokens) ending in a headword,
    with derivation-half document frequency >= MIN_DF."""
    df = {fam: Counter() for fam in FAMILIES}
    for u in der_units:
        toks = u["toks"]
        seen = {fam: set() for fam in FAMILIES}
        for i, tok in enumerate(toks):
            for fam, heads in FAMILIES.items():
                if tok in heads:
                    for k in (2, 3, 4):
                        if i - k + 1 >= 0:
                            seen[fam].add(tuple(toks[i - k + 1:i + 1]))
        for fam in FAMILIES:
            df[fam].update(seen[fam])
    return {fam: sorted(p for p, c in df[fam].items() if c >= MIN_DF)
            for fam in FAMILIES}


def price_fires(units, idxs, target, fires):
    """fires: per-unit bool list aligned to idxs."""
    tp = sum(1 for j, i in enumerate(idxs)
             if fires[j] and units[i]["state"] == target)
    fp = sum(1 for j, i in enumerate(idxs)
             if fires[j] and units[i]["state"] != target)
    pos = sum(1 for i in idxs if units[i]["state"] == target)
    return {
        "precision": round(tp / (tp + fp), 3) if tp + fp else None,
        "recall": round(tp / pos, 3) if pos else None,
        "firings": tp + fp, "tp": tp, "fp": fp, "target_rows": pos,
    }


def context_for(db, accession, phrase, cache):
    text = body_text(db, accession, cache)
    if text is None:
        return None
    pat = re.compile(re.escape(" ".join(phrase)), re.IGNORECASE)
    m = pat.search(text)
    if not m:
        return None
    lo = max(0, m.start() - 140)
    hi = min(len(text), m.end() + 140)
    return re.sub(r"\s+", " ", text[lo:hi]).strip()


def price_family_set(units, der_i, pri_i, target, phrases):
    """Union + per-phrase pricing of one candidate set on one
    basis, derivation and pricing halves. Returns (entry,
    pricing-half union fires)."""
    der = [units[i] for i in der_i]
    pri = [units[i] for i in pri_i]
    der_fires = [any(bp.phrase_fires(u, p) for p in phrases) for u in der]
    pri_fires = [any(bp.phrase_fires(u, p) for p in phrases) for u in pri]
    rows = []
    for p in phrases:
        f = [bp.phrase_fires(u, p) for u in pri]
        if any(f):
            rows.append({"phrase": " ".join(p),
                         **price_fires(units, pri_i, target, f)})
    rows.sort(key=lambda r: (-r["firings"], r["phrase"]))
    return {
        "n_phrases": len(phrases),
        "derivation": price_fires(units, der_i, target, der_fires),
        "pricing": price_fires(units, pri_i, target, pri_fires),
        "phrases_pricing_top": rows[:15],
    }, pri_fires


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--battery-dir", required=True)
    ap.add_argument("--defs-dir", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    t0 = time.time()
    gen_fams, gen_prov = gen_candidates(args.battery_dir, args.defs_dir)
    print("GEN provenance:", json.dumps(gen_prov), flush=True)
    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)
    out = {"bases": {}, "population": {"units": len(units)},
           "gen_provenance": gen_prov}
    cache = {}

    for name in ("A-fx", "A-cp", "B-ir", "B-fx", "B-cp", "B-cr", "B-eq"):
        basis = bases[name]
        bu = basis["units"]
        target = basis["target"]
        der_i, pri_i = bp.split_basis(bu, target)
        der = [bu[i] for i in der_i]
        pri = [bu[i] for i in pri_i]
        entry = {
            "target": target, "n_units": len(bu),
            "n_derivation": len(der), "n_pricing": len(pri),
            "gen": {}, "corpus": {}, "bare": {},
        }
        gen_pri_fires = {}
        for fam in FAMILIES:
            entry["gen"][fam], gen_pri_fires[fam] = price_family_set(
                bu, der_i, pri_i, target, gen_fams[fam])
        corpus_fams = derive_phrases(der)
        for fam in FAMILIES:
            entry["corpus"][fam], _ = price_family_set(
                bu, der_i, pri_i, target, corpus_fams[fam])
        for head in ("instruments", "contracts", "swap", "swaps"):
            f = [bp.phrase_fires(u, (head,)) for u in pri]
            entry["bare"][head] = price_fires(bu, pri_i, target, f)
        if name in SPECIMEN_BASES:
            specimens = []
            phrases = gen_fams["instruments"]
            for j, i in enumerate(pri_i):
                u = bu[i]
                if not gen_pri_fires["instruments"][j]:
                    continue
                if u["state"] == target:
                    continue
                fired = [p for p in phrases if bp.phrase_fires(u, p)]
                for p in fired[:2]:
                    specimens.append({
                        "cik": u["cik"], "fy": u["fy"],
                        "accession": u["accession"],
                        "unit_state": u["state"], "target": target,
                        "phrase": " ".join(p),
                        "context": context_for(args.db_pre,
                                               u["accession"], p,
                                               cache),
                    })
                if len(specimens) >= SPECIMEN_CAP * 2:
                    break
            entry["instruments_fp_specimens"] = specimens[:SPECIMEN_CAP]
            entry["instruments_fp_units"] = sum(
                1 for j, i in enumerate(pri_i)
                if gen_pri_fires["instruments"][j]
                and bu[i]["state"] != target)
        out["bases"][name] = entry
        print(f"{name}: units={len(bu)} target={target} "
              + " ".join(
                  f"GEN-{fam}={entry['gen'][fam]['pricing']['precision']}"
                  f"/{entry['gen'][fam]['pricing']['firings']}"
                  for fam in FAMILIES), flush=True)

    out["wall_s"] = round(time.time() - t0, 1)
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {args.out_json} wall={out['wall_s']}s")


if __name__ == "__main__":
    main()
