"""Lane 03 — generator-space account pass 1 (suffix test,
generalized by owner direction, 2026-11-29).

Owner theory: "instruments" as a suffix ties to derivatives
except in commodities and equity, where it carries false
positives. Owner generalization: the treatment is not
suffix-only — the candidate space is acct-cik's generator
space across families (warrants, convertibles where they
count, credit/basket forms, options-trading forms, the long
tail), each form shaped phrase-or-NEAR by its looseness and
priced per (class x era) the same way. Convertibles have no
enumerated form in the generator's cross-product space (they
live in class composites); their counting home is the EQ
issuer/embedded side under R-B2/R-B7, priced from lane 15's
pieces — stated here, never floated as generic evidence.

Seeding (owner ruling, 2026-11-29): candidates derive from
the generator's output of record — battery/core.json's
enumerated base x suffix cross-products and standalone bases,
crossed with the class configs' PREFIX pools extracted from
the defs module sources — never from Campbell's Appendix 1
and never from a hand list.

Shapes (owner form direction, 2026-11-29): a form is PHRASE
(tight) when its base's groups are purely
CORE_UNAMBIGUOUS / UNAMBIGUOUS and, for suffixed forms, its
suffix is an UNAMBIGUOUS_SUFFIX; every other form is NEAR
(loose): term x the basis class's generator PREFIX pool as
context, width by derivation-half argmax over {5,10,20,40,80}.
The tight/loose line is a priced output per class x era.

Families: suffix_<name> for all 13 generator suffixes,
base_<name> for all 32 bases, the lock family (NEAR, B-ir,
terms seeded from lane 04's priced rate-lock forms), and
credit_basket (the enumerable head of cr's composite family,
phrase and NEAR priced on B-cr; lane 14's family). Headline
comparison families: suffix_instrument, suffix_contract,
base_swap. The CORPUS derivation (n-grams ending in the
headword, derivation df >= 3) prices beside them for the
three headline families only, as the re-point comparison.

Bases: the standing seven (A-fx, A-cp ACTIVE-target;
B-<class> INACTIVE-target; held population is the pre-2001
era — the only era with held bodies). Phrase firing replicates
bakeoff_pass2.phrase_fires semantics (contiguous within a
unit's windows) through a position index; an in-run
equivalence check against phrase_fires gates the account.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import time
from collections import Counter

from families.bootstrap import ensure_cwd_on_path  # noqa: E402
ensure_cwd_on_path()
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bakeoff_pass2 as bp  # noqa: E402
from kmeans_extract import body_text  # noqa: E402

from families.battery import load_phrase_extract  # noqa: E402

HEADLINE = {"instruments": {"instruments"},
            "contracts": {"contracts"},
            "swap": {"swap", "swaps"}}
MIN_DF = 3
SPECIMEN_BASES = ("A-cp", "B-cp", "B-eq")
SPECIMEN_CAP = 30
EXPAND_CAP = 512
MAX_PHRASE_TOKENS = 9
NEAR_WIDTHS = (5, 10, 20, 40, 80)
TIGHT_GROUPS = {"CORE_UNAMBIGUOUS_BASES", "UNAMBIGUOUS_BASES"}

# Lane 04's priced rate-lock forms (pricing/ir-pass1.md:
# ph_tlock treasury lock, zero-fp niche carrier, tp 5;
# ir-pass3 lock commitment forms) — the priced relatives
# seeding the lock family's NEAR shape.
LOCK_TERMS = [
    ("treasury", "lock"), ("treasury", "locks"),
    ("rate", "lock"), ("interest", "rate", "lock"),
    ("interest", "rate", "lock", "commitment"),
    ("interest", "rate", "lock", "commitments"),
    ("lock",), ("locks",),
]
CREDIT_BASKET_HEAD = "(?:credit|basket|first[- ]to[ -])" \
                     "[- ](?:default|linked|based|protection)"


# ---------------------------------------------------------------------------
# Surface expansion of generator terms
# ---------------------------------------------------------------------------

def expand_term(term, cap=EXPAND_CAP):
    """Bounded surface expansion of a generator term string into
    token tuples: literals, [- ] and \\s as token boundaries,
    (?:...) groups with | alternation, ? optionals; lookarounds
    contribute no surface."""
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


# ---------------------------------------------------------------------------
# Generator-space construction
# ---------------------------------------------------------------------------

def module_prefix_pools(path):
    """A class module's DERIVATIVES PREFIX pools by AST: every
    PREFIX= expression in DERIVATIVES calls, resolved through
    the module's own assignments — list literals, name
    concatenations, f-strings over resolved names, and
    build_alternation(...) calls (resolved to their alternation
    string). (pool_strings, unresolved)."""
    tree = ast.parse(open(path).read())
    assigns = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            assigns[node.targets[0].id] = node.value

    def resolve_str(expr, seen=()):
        """Resolve an expression to one string, or None."""
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            return expr.value
        if isinstance(expr, ast.Name):
            if expr.id in seen or expr.id not in assigns:
                return None
            return resolve_str(assigns[expr.id], seen + (expr.id,))
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
            a = resolve_str(expr.left, seen)
            b = resolve_str(expr.right, seen)
            return None if a is None or b is None else a + b
        if isinstance(expr, ast.JoinedStr):
            parts = []
            for v in expr.values:
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    parts.append(v.value)
                elif isinstance(v, ast.FormattedValue):
                    s = resolve_str(v.value, seen)
                    if s is None:
                        return None
                    parts.append(s)
                else:
                    return None
            return "".join(parts)
        if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) \
                and expr.func.id in ("build_alternation",
                                     "to_build_alternation"):
            items = resolve_list(expr.args[0], seen) if expr.args else None
            if items is None:
                return None
            return "(?:" + "|".join(items) + ")"
        return None

    def resolve_list(expr, seen=()):
        """Resolve an expression to a list of strings, or None."""
        if isinstance(expr, ast.List):
            out = []
            for el in expr.elts:
                s = resolve_str(el, seen)
                if s is None:
                    sub = resolve_list(el, seen)
                    if sub is None:
                        return None
                    out.extend(sub)
                else:
                    out.append(s)
            return out
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
            a = resolve_list(expr.left, seen)
            b = resolve_list(expr.right, seen)
            return None if a is None or b is None else a + b
        if isinstance(expr, ast.Name):
            if expr.id in seen or expr.id not in assigns:
                return None
            return resolve_list(assigns[expr.id], seen + (expr.id,))
        s = resolve_str(expr, seen)
        return [s] if s is not None else None

    pool = []
    unresolved = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "DERIVATIVES":
            for kw in node.keywords:
                if kw.arg == "PREFIX":
                    items = resolve_list(kw.value)
                    if items is None:
                        unresolved.append(
                            f"<unresolved:{ast.dump(kw.value)[:60]}>")
                    else:
                        pool.extend(items)
    return sorted(set(pool)), sorted(set(unresolved))


def gen_space(battery_dir, defs_dir, pools_override=None):
    """The generator's candidate space across families.
    Returns (families, class_prefixes, provenance):
    families maps name -> {"phrase": [...], "near": [...],
    "bodies_phrase": [...], "bodies_near": [...]} of token
    tuples (bodies are the unprefixed forms; the priced sets
    add every pooled prefix crossing). pools_override, when
    given, maps class -> evaluated PREFIX surfaces (from
    prefix_pools_eval.py); those pools replace the AST pools
    and the AST pools stand as the subset check beside them."""
    core = load_phrase_extract(os.path.join(battery_dir, "core.json")).data
    bases = core["bases"] + core["spec_bases"]
    base_groups = {b["term"]: set(b.get("groups") or []) for b in bases}
    base_by_term = {b["term"]: b for b in bases}
    suffix_groups = {s["term"]: set(s.get("groups") or [])
                     for s in core["suffixes"]}
    suffix_by_term = {s["term"]: s for s in core["suffixes"]}

    prefixes = set()
    class_prefixes = {}
    prov = {"prefix_pools": {}, "unresolved": {}}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        pool, unres = module_prefix_pools(
            os.path.join(defs_dir, f"{cls}_regex.py"))
        if pools_override and cls in pools_override:
            eval_pool = sorted(set(pools_override[cls]))
            prov.setdefault("pool_source", {})[cls] = "evaluated"
            prov.setdefault("ast_pool", {})[cls] = len(pool)
            prov.setdefault("ast_missing_from_eval", {})[cls] = \
                sorted(set(pool) - set(eval_pool))
            prov.setdefault("eval_only", {})[cls] = \
                len(set(eval_pool) - set(pool))
            pool = eval_pool
            unres = []
        prov["prefix_pools"][cls] = len(pool)
        if unres:
            prov["unresolved"][cls] = unres
        toks = set()
        for p in pool:
            s, _ = expand_term(p)
            toks |= s
        class_prefixes[cls] = toks
        prefixes |= toks
    prov["prefix_surfaces"] = len(prefixes)
    prov["dropped_overlength"] = 0

    def surfaces(terms):
        out = set()
        for t in terms:
            s, _ = expand_term(t)
            out |= s
        return out

    def crossed(bodies):
        out = set(bodies)
        for pre in prefixes:
            for b in bodies:
                out.add(pre + b)
        kept = {p for p in out if len(p) <= MAX_PHRASE_TOKENS}
        prov["dropped_overlength"] += len(out) - len(kept)
        return kept

    families = {}

    def add_family(name, phrase_bodies, near_bodies):
        families[name] = {
            "phrase": sorted(crossed(phrase_bodies)),
            "near": sorted(crossed(near_bodies)),
            "bodies_phrase": sorted(set(phrase_bodies)),
            "bodies_near": sorted(set(near_bodies)),
        }

    # Suffix families: every cross-product entry, split by the
    # base's groups and the suffix's groups.
    cross = core["expanded_base_x_suffix"] + \
        core["expanded_spec_base_x_suffix"]
    by_suffix = {}
    for e in cross:
        by_suffix.setdefault(e["suffix"], []).append(e)
    for suf_term, entries in by_suffix.items():
        suf = suffix_by_term[suf_term]
        name = "suffix_" + suf["name"].lower()
        tight_suf = suffix_groups[suf_term] <= {"UNAMBIGUOUS_SUFFIXES"}
        phr, ner = set(), set()
        for e in entries:
            body = surfaces([e["term"]])
            tight = tight_suf and \
                base_groups.get(e["base"], set()) <= TIGHT_GROUPS
            (phr if tight else ner).update(body)
        add_family(name, phr, ner)

    # Standalone base families (generator Part 3).
    for b in bases:
        name = "base_" + b["name"].lower()
        body = surfaces([b["term"]])
        tight = base_groups[b["term"]] <= TIGHT_GROUPS
        add_family(name, body if tight else set(),
                   set() if tight else body)

    # Credit/basket: the enumerable head of cr's composite
    # family, plus its swap-suffixed surfaces.
    heads, _ = expand_term(CREDIT_BASKET_HEAD)
    cb = set(heads)
    for h in heads:
        for tail in (("swap",), ("swaps",), ("contract",),
                     ("contracts",), ("instrument",),
                     ("instruments",)):
            cb.add(h + tail)
    families["credit_basket"] = {
        "phrase": sorted(cb), "near": sorted(cb),
        "bodies_phrase": sorted(cb), "bodies_near": sorted(cb),
    }
    prov["families"] = {fam: {"phrase": len(v["phrase"]),
                              "near": len(v["near"])}
                        for fam, v in families.items()}
    return families, class_prefixes, prov


# ---------------------------------------------------------------------------
# Firing primitives
# ---------------------------------------------------------------------------

_WIN_INDEX = {}
_FULL_INDEX = {}


def win_index(unit):
    idx = _WIN_INDEX.get(unit["accession"])
    if idx is None:
        idx = []
        for win in unit["windows"]:
            pos = {}
            for i, t in enumerate(win):
                pos.setdefault(t, []).append(i)
            idx.append((win, pos))
        _WIN_INDEX[unit["accession"]] = idx
    return idx


def fast_phrase_fires(unit, phrase):
    """phrase_fires-equivalent: the phrase occurs contiguously
    within one of the unit's windows."""
    k = len(phrase)
    for win, pos in win_index(unit):
        for i in pos.get(phrase[0], ()):
            if tuple(win[i:i + k]) == phrase:
                return True
    return False


def price_fires(units, idxs, target, fires):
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


def price_phrase_set(units, der_i, pri_i, target, phrases):
    der = [units[i] for i in der_i]
    pri = [units[i] for i in pri_i]
    der_fires = [any(fast_phrase_fires(u, p) for p in phrases)
                 for u in der]
    pri_fires = [any(fast_phrase_fires(u, p) for p in phrases)
                 for u in pri]
    rows = []
    for p in phrases:
        f = [fast_phrase_fires(u, p) for u in pri]
        if any(f):
            rows.append({"phrase": " ".join(p),
                         **price_fires(units, pri_i, target, f)})
    rows.sort(key=lambda r: (-r["firings"], r["phrase"]))
    return {"n_phrases": len(phrases),
            "derivation": price_fires(units, der_i, target, der_fires),
            "pricing": price_fires(units, pri_i, target, pri_fires),
            "phrases_pricing_top": rows[:10]}, pri_fires


def _full_index(unit):
    idx = _FULL_INDEX.get(unit["accession"])
    if idx is None:
        idx = {}
        for i, t in enumerate(unit["toks"]):
            idx.setdefault(t, []).append(i)
        _FULL_INDEX[unit["accession"]] = idx
    return idx


def _spans(unit, phrase):
    """Occurrence spans of a token tuple in the unit's full
    token stream, via the position index."""
    idx = _full_index(unit)
    toks = unit["toks"]
    k = len(phrase)
    out = []
    for i in idx.get(phrase[0], ()):
        if tuple(toks[i:i + k]) == phrase:
            out.append((i, i + k))
    return out


def _min_dist(term_spans, ctx_spans):
    best = None
    for ts, te in term_spans:
        for cs, ce in ctx_spans:
            d = max(0, max(cs - te, ts - ce))
            if best is None or d < best:
                best = d
                if best == 0:
                    return 0
    return best


def price_near_set(units, der_i, pri_i, target, terms, context):
    """NEAR pricing via per-(unit, term) minimum distance to a
    class-context span, computed once over the full token
    stream: every width prices from the same distance matrix.
    Terms occurring in no basis unit are counted, not priced.
    Width argmax on the derivation half (best precision, ties
    to the smaller width, at least one derivation firing)."""
    all_i = list(der_i) + list(pri_i)
    ctx_spans = {i: [s for ctx in context
                     for s in _spans(units[i], ctx)] for i in all_i}
    live_terms = [t for t in terms
                  if any(_spans(units[i], t) for i in all_i)]
    dist = {}
    for i in all_i:
        if not ctx_spans[i]:
            continue
        for t in live_terms:
            sp = _spans(units[i], t)
            if sp:
                dist[(i, t)] = _min_dist(sp, ctx_spans[i])

    def fires_at(idxs, w):
        return [any(dist.get((i, t), 10 ** 9) <= w for t in live_terms)
                for i in idxs]

    best = None
    for w in NEAR_WIDTHS:
        pr = price_fires(units, der_i, target, fires_at(der_i, w))
        if pr["firings"] == 0:
            continue
        key = (pr["precision"] or 0.0, -w)
        if best is None or key > best[0]:
            best = (key, w)
    base = {"n_terms": len(terms), "n_terms_live": len(live_terms)}
    if best is None:
        return {**base, "width": None, "derivation": None,
                "pricing": price_fires(units, pri_i, target,
                                        [False] * len(pri_i)),
                "terms_pricing_top": []}, [False] * len(pri_i)
    w = best[1]
    pri_fires = fires_at(pri_i, w)
    rows = []
    for t in live_terms:
        f = [dist.get((i, t), 10 ** 9) <= w for i in pri_i]
        if any(f):
            rows.append({"term": " ".join(t),
                         **price_fires(units, pri_i, target, f)})
    rows.sort(key=lambda r: (-r["firings"], r["term"]))
    return {**base, "width": w,
            "derivation": price_fires(units, der_i, target,
                                      fires_at(der_i, w)),
            "pricing": price_fires(units, pri_i, target, pri_fires),
            "terms_pricing_top": rows[:10]}, pri_fires


def derive_phrases(der_units):
    """CORPUS comparison derivation: n-grams (2-4 tokens) ending
    in a headline headword, derivation df >= MIN_DF."""
    df = {fam: Counter() for fam in HEADLINE}
    for u in der_units:
        toks = u["toks"]
        seen = {fam: set() for fam in HEADLINE}
        for i, tok in enumerate(toks):
            for fam, heads in HEADLINE.items():
                if tok in heads:
                    for k in (2, 3, 4):
                        if i - k + 1 >= 0:
                            seen[fam].add(tuple(toks[i - k + 1:i + 1]))
        for fam in HEADLINE:
            df[fam].update(seen[fam])
    return {fam: sorted(p for p, c in df[fam].items() if c >= MIN_DF)
            for fam in HEADLINE}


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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--battery-dir", required=True)
    ap.add_argument("--defs-dir", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--derivation-out", required=True)
    ap.add_argument("--bases", default=None,
                    help="comma-separated subset of the standing "
                         "bases to price (shard form: a wave "
                         "spreads by basis across venues)")
    ap.add_argument("--prefix-pools", default=None,
                    help="evaluated prefix pools JSON from "
                         "prefix_pools_eval.py; replaces the "
                         "AST-resolved pools per class")
    args = ap.parse_args()

    pools_override = None
    if args.prefix_pools:
        with open(args.prefix_pools) as fh:
            pools_override = json.load(fh)["pools"]

    t0 = time.time()
    families, class_prefixes, prov = gen_space(
        args.battery_dir, args.defs_dir, pools_override)
    print("GEN provenance:", json.dumps(
        {k: v for k, v in prov.items() if k != "families"}),
        flush=True)
    print("GEN families:", json.dumps(prov["families"]), flush=True)

    # Derivation list for lane 02, factored form: priced sets
    # are bodies x (pooled prefixes + bare); shape rides the
    # body. Every form's shape is named through its body.
    derivation_list = {
        "provenance": {k: v for k, v in prov.items()
                       if k != "families"},
        "prefixes_pooled": sorted(" ".join(p) for cls in
                                  class_prefixes.values()
                                  for p in cls),
        "families": {
            fam: {
                "phrase_bodies": [" ".join(p)
                                  for p in v["bodies_phrase"]],
                "near_bodies": [" ".join(p)
                                for p in v["bodies_near"]],
            } for fam, v in families.items()},
        "lock_family": {
            "shape": "near", "context_class": "ir",
            "terms": [" ".join(t) for t in LOCK_TERMS],
            "seed": "lane 04 priced rate-lock forms "
                    "(pricing/ir-pass1.md ph_tlock; ir-pass3 "
                    "lock commitment forms)"},
        "credit_basket": {
            "note": "enumerable head of cr's composite family; "
                    "phrase and near bodies identical by "
                    "construction, priced on every basis like "
                    "all families; home basis B-cr, lane 14's "
                    "family"},
        "convertibles": {
            "counting_home": "EQ issuer/embedded side under "
                             "R-B2/R-B7; no enumerated form in "
                             "the generator's cross-product "
                             "space; priced from lane 15's "
                             "pieces, not floated as generic "
                             "evidence"},
    }
    with open(args.derivation_out, "w") as fh:
        json.dump(derivation_list, fh, indent=1)

    units, _ = bp.load_units(args.knowns, args.db_pre, keep_toks=True)
    bases = bp.make_bases(units)

    # Equivalence gate: fast firing vs bp.phrase_fires on a
    # deterministic phrase sample across two bases' units.
    sample = []
    all_phr = [p for v in families.values() for p in v["phrase"]]
    for i in range(0, len(all_phr), 53):
        sample.append(all_phr[i])
    sample = sample[:150]
    checked = 0
    gate_bases = [bn for bn in ("A-cp", "B-eq")
                  if args.bases is None
                  or bn in {b.strip() for b in args.bases.split(",")}]
    for bn in gate_bases:
        for u in bases[bn]["units"]:
            for p in sample:
                a = fast_phrase_fires(u, p)
                b = bp.phrase_fires(u, p)
                if a != b:
                    print(f"EQUIVALENCE FAILURE {bn} {u['accession']} "
                          f"{' '.join(p)} fast={a} ref={b}", flush=True)
                    sys.exit(3)
                checked += 1
    print(f"equivalence check: {checked} (unit, phrase) pairs agree",
          flush=True)

    out = {"bases": {}, "population": {"units": len(units)},
           "gen_provenance": prov,
           "equivalence_pairs_checked": checked}
    cache = {}
    headline_map = {"instruments": "suffix_instrument",
                    "contracts": "suffix_contract",
                    "swap": "base_swap"}

    want = None
    if args.bases:
        want = {b.strip() for b in args.bases.split(",") if b.strip()}
    for name in ("A-fx", "A-cp", "B-ir", "B-fx", "B-cp", "B-cr", "B-eq"):
        if want is not None and name not in want:
            continue
        basis = bases[name]
        bu = basis["units"]
        target = basis["target"]
        der_i, pri_i = bp.split_basis(bu, target)
        pri = [bu[i] for i in pri_i]
        cls = name.split("-")[1]
        context = class_prefixes[cls]
        entry = {"target": target, "n_units": len(bu),
                 "n_derivation": len(der_i), "n_pricing": len(pri_i),
                 "families": {}, "corpus": {}, "bare": {}}
        headline_fires = {}
        for fam, v in families.items():
            fe = {}
            if v["phrase"]:
                fe["phrase"], fires = price_phrase_set(
                    bu, der_i, pri_i, target, v["phrase"])
                if fam == "suffix_instrument":
                    headline_fires = fires
            if v["near"]:
                fe["near"], _ = price_near_set(
                    bu, der_i, pri_i, target, v["near"], context)
            entry["families"][fam] = fe
        if name == "B-ir":
            entry["lock_near"], _ = price_near_set(
                bu, der_i, pri_i, target, LOCK_TERMS,
                class_prefixes["ir"])
        corpus_fams = derive_phrases([bu[i] for i in der_i])
        for fam, phrases in corpus_fams.items():
            entry["corpus"][fam], _ = price_phrase_set(
                bu, der_i, pri_i, target, phrases)
        for head in ("instruments", "contracts", "swap", "swaps"):
            f = [fast_phrase_fires(u, (head,)) for u in pri]
            entry["bare"][head] = price_fires(bu, pri_i, target, f)
        if name in SPECIMEN_BASES:
            specimens = []
            phrases = families["suffix_instrument"]["phrase"]
            for j, i in enumerate(pri_i):
                u = bu[i]
                if not headline_fires or not headline_fires[j]:
                    continue
                if u["state"] == target:
                    continue
                fired = [p for p in phrases
                         if fast_phrase_fires(u, p)]
                for p in fired[:2]:
                    specimens.append({
                        "cik": u["cik"], "fy": u["fy"],
                        "accession": u["accession"],
                        "unit_state": u["state"], "target": target,
                        "phrase": " ".join(p),
                        "context": context_for(args.db_pre,
                                               u["accession"], p,
                                               cache)})
                if len(specimens) >= SPECIMEN_CAP * 2:
                    break
            entry["instruments_fp_specimens"] = specimens[:SPECIMEN_CAP]
            entry["instruments_fp_units"] = sum(
                1 for j, i in enumerate(pri_i)
                if headline_fires and headline_fires[j]
                and bu[i]["state"] != target)
            entry["instruments_near_fp_units"] = \
                entry["families"]["suffix_instrument"]["near"][
                    "pricing"]["fp"]
        out["bases"][name] = entry
        hl = entry["families"]["suffix_instrument"].get(
            "phrase", {}).get("pricing", {})
        print(f"{name}: units={len(bu)} target={target} "
              f"GENph-instruments={hl.get('precision')}"
              f"/{hl.get('firings')}", flush=True)

    out["wall_s"] = round(time.time() - t0, 1)
    with open(args.out_json, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {args.out_json} wall={out['wall_s']}s")


if __name__ == "__main__":
    main()
