#!/usr/bin/env python3
"""v3.2 supplement + mining-round driver — lane 11 (2026-12-05).

The unblocked run (the first v3.2 attempt was blocked at the
drop: the landing held Google sign-in HTML, no delta; lane 13
re-landed the payload entire through the Drive connector).

PART 1 (supplement / census): the v3.2 leaf vocab
(fiesta_delta_v32/x/production/artifacts/v3.2/leaf_vocab.json)
censused against the register of record (harvest/query-register.csv,
609 standing), both directions, query-keyed through the control
evaluator's own parser, in the v3.1 supplement's form. Vocab
strata kept distinct: register-backed ids (queries from the
delta's query_register.json — the v3.2 drop ships NO
build_leaves.py, so there is no second query source), the
vocab-only ids carrying no single query expression, and the
fix__* fixture ids, censused by embedded register-of-record
leaf id as their own stratum. Also: v3.1 -> v3.2 register and
vocab deltas, and the gen_* facts.

PART 2 (quarantine evidence): file-scan evidence for the
gen_* quarantine re-verification — the s3b reproduction
record, sklearn import sites in the two shipped production
modules, the gen_ prefix-filter sites, the fix__ handling
sites, the manifest's gen_column_status / feature_names, and
the shipped GBDT models npz's array inventory.

PART 4 (mining round): expression sets evaluated through the
chained-NEAR-extended evaluator (pricing/old2_control.py) over
the EXISTING 390 full-run documents (no regeneration, no EFTS):
  - wave9_19: the 19 _v32 leaves (the register's _v32 ids,
    identical to the audit's Wave 9 enumeration), each with a
    hand annotation of its anchor form and a mechanical
    cross-read against standing register-of-record leaves over
    the same anchor;
  - other_novel: the Part 1 census adds other than the 19
    (novel to the register of record), each flagged if its id
    was already control-priced in the v3.0 or v3.1 rounds.
The v3.2 research files carry no query expressions (Part 3 of
the account), so there is no research fold-in set.
Outcomes, the standing form's: unevaluated / convicted (fires
on arm A) / near (silent on A, fires on >=1 own-class arm-P
doc; ir->IR, fx->FX, cp->CP, eq->EQ) / near-noclass / silent-other.
Chained-NEAR results carry the LINK REALIZATION standing.

Writes pricing/old2-control-docs/v32-supplement-mining.json.
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "pricing"))

import old2_control as oc  # noqa: E402

FULL = HERE / "full.jsonl"
OUT = HERE / "v32-supplement-mining.json"
REGISTER_CSV = REPO / "harvest" / "query-register.csv"
D32 = Path.home() / "workspace" / "fiesta_delta_v32" / "x"
D31 = Path.home() / "workspace" / "fiesta_delta_v31" / "x"
VOCAB32 = D32 / "production" / "artifacts" / "v3.2" / "leaf_vocab.json"
VOCAB31 = D31 / "production" / "artifacts" / "v3.1" / "leaf_vocab.json"
QREG32 = D32 / "production" / "query_register.json"
QREG31 = D31 / "production" / "query_register.json"
S3B = D32 / "research" / "v32_s3b_live_panel_repro.json"
MANIFEST32 = D32 / "production" / "artifacts" / "v3.2" / "manifest.json"
NPZ = Path.home() / "workspace" / "fiesta_delta_v32" / "v3.2_gbdt_models.npz"
PRIOR_ROUNDS = {
    "v30_round": HERE / "v30-mining-round.json",
    "v31_round": HERE / "v31-supplement-mining.json",
}

OWN_CLASS_P = {"ir": "IR", "fx": "FX", "cp": "CP", "eq": "EQ"}
GROUPS = ["A_pure", "A_policy", "B", "M", "C", "P"]

# Wave 9 anchor annotation, from the audit's own description
# (citation-anchored / NEAR(15) proximity-anchored / exact or
# scope-out phrase) and each leaf's query as shipped.
WAVE9_ANCHOR = {
    "v32_eq_warr_near15_liab_v32": ("proximity NEAR(15)", "warrant", "liability"),
    "v32_eq_conv_near15_deriv_v32": ("proximity NEAR(15)", "convertible", "derivative"),
    "v32_eq_warr_815_40_v32": ("citation", "warrant", "815-40"),
    "v32_eq_warr_eitf0019_v32": ("citation", "warrant", "EITF 00-19"),
    "v32_eq_warr_815_15_v32": ("citation", "warrant", "815-15"),
    "v32_eq_warr_class_liab_v32": ("treatment phrase AND", "warrant", "classified as a liability"),
    "v32_eq_warr_freestanding_v32": ("term AND", "warrant", "freestanding"),
    "v32_eq_asr_deriv_v32": ("term AND", "accelerated share repurchase", "derivative"),
    "v32_eq_warr_asc718_v32": ("citation", "warrant", "ASC 718"),
    "v32_eq_warr_asc820_v32": ("citation", "warrant", "ASC 820"),
    "v32_eq_warr_near15_remeas_v32": ("proximity NEAR(15)", "warrant", "remeasured"),
    "v32_eq_warr_near15_stmt_v32": ("proximity NEAR(15)", "warrant", "statement"),
    "v32_eq_warr_near15_level3_v32": ("proximity NEAR(15)", "warrant", "level"),
    "v32_cp_power_near15_hedge_v32": ("proximity NEAR(15)", "power", "hedge"),
    "v32_cp_power_near15_deriv_v32": ("proximity NEAR(15)", "power", "derivative"),
    "v32_cp_oil_swap_exact_v32": ("exact phrase (no anchor)", "oil swap", None),
    "v32_cp_gas_swap_exact_v32": ("exact phrase (no anchor)", "gas swap", None),
    "v32_cp_ppa_scopeout_v32": ("scope-out phrase (no anchor)", "power purchase agreement", None),
    "v32_cp_fuel_near15_deriv_v32": ("proximity NEAR(15)", "fuel", "derivative"),
}
# anchor tokens for the mechanical cross-read against the
# register of record's standing leaves
WAVE9_ANCHOR_TOKEN = {
    "v32_eq_warr_near15_liab_v32": "liabilit",
    "v32_eq_conv_near15_deriv_v32": "convertible",
    "v32_eq_warr_815_40_v32": "815-40",
    "v32_eq_warr_eitf0019_v32": "eitf",
    "v32_eq_warr_815_15_v32": "815-15",
    "v32_eq_warr_class_liab_v32": "classified as a liability",
    "v32_eq_warr_freestanding_v32": "freestanding",
    "v32_eq_asr_deriv_v32": "accelerated share repurchase",
    "v32_eq_warr_asc718_v32": "718",
    "v32_eq_warr_asc820_v32": "820",
    "v32_eq_warr_near15_remeas_v32": "remeasure",
    "v32_eq_warr_near15_stmt_v32": "statement",
    "v32_eq_warr_near15_level3_v32": "level 3",
    "v32_cp_power_near15_hedge_v32": "power",
    "v32_cp_power_near15_deriv_v32": "power",
    "v32_cp_oil_swap_exact_v32": "oil swap",
    "v32_cp_gas_swap_exact_v32": "gas swap",
    "v32_cp_ppa_scopeout_v32": "power purchase",
    "v32_cp_fuel_near15_deriv_v32": "fuel",
}


def canon_key(query):
    """('ast', canonical AST repr) where the evaluator's parser
    admits the query; else ('str', normalized string)."""
    try:
        node = oc.Parser(oc.lex_query(query)).parse()
        return ("ast", repr(node))
    except Exception:
        return ("str", " ".join(query.lower().split()))


# ------------------------------------------------------------------
# Part 1 — census
# ------------------------------------------------------------------

def part1():
    vocab32 = json.loads(VOCAB32.read_text())
    vocab31 = json.loads(VOCAB31.read_text())
    qreg32 = {e["leaf_id"]: e for e in json.loads(QREG32.read_text())}
    qreg31 = {e["leaf_id"]: e for e in json.loads(QREG31.read_text())}

    rows = list(csv.DictReader(open(REGISTER_CSV)))
    standing = {r["leaf_id"]: r for r in rows if r["standing"] == "standing"}
    by_id_all = {r["leaf_id"]: r for r in rows}

    fix_ids = sorted(i for i in vocab32 if i.startswith("fix__"))
    nonfix = [i for i in vocab32 if not i.startswith("fix__")]
    queries = {}
    no_query = []
    for i in nonfix:
        if i in qreg32:
            queries[i] = qreg32[i]["query"]
        else:
            no_query.append(i)

    reg_key = {}
    for lid, r in standing.items():
        reg_key.setdefault(canon_key(r["query"]), []).append(lid)
    matched = {}
    adds = {}
    for vid, q in queries.items():
        k = canon_key(q)
        if k in reg_key:
            matched[vid] = reg_key[k]
        else:
            adds[vid] = {"query": q,
                         "class": qreg32[vid]["risk_class"],
                         "role": qreg32[vid].get("role")}
    matched_reg = sorted({lid for v in matched.values() for lid in v})
    drops = sorted(set(standing) - set(matched_reg))
    all_key = {}
    for lid, r in by_id_all.items():
        all_key.setdefault(canon_key(r["query"]), []).append(lid)
    adds_match_nonstanding = {
        vid: all_key[canon_key(a["query"])]
        for vid, a in adds.items() if canon_key(a["query"]) in all_key}

    drop_rows = [standing[d] for d in drops]
    gen_drops = sorted(d for d in drops if d.startswith("gen."))

    key_to_vids = defaultdict(list)
    for vid, q in queries.items():
        key_to_vids[canon_key(q)].append(vid)
    dup_queries = {repr(k): sorted(v) for k, v in key_to_vids.items()
                   if len(v) > 1}

    fix_map = {}
    for f in fix_ids:
        emb = f[len("fix__"):]
        emb = emb[len("fix_"):] if emb.startswith("fix_") else emb
        fix_map[f] = {
            "embedded_leaf_id": emb,
            "in_register_of_record": emb in by_id_all,
            "standing_of_embedded": (by_id_all[emb]["standing"]
                                     if emb in by_id_all else None),
        }
    fix_standing = {v["embedded_leaf_id"] for v in fix_map.values()
                    if v["standing_of_embedded"] == "standing"}
    fix_gen = {f: v for f, v in fix_map.items()
               if v["embedded_leaf_id"].startswith("gen.")}
    drops_with_fix_namesake = sorted(set(drops) & fix_standing)

    reg_added = sorted(set(qreg32) - set(qreg31))
    reg_removed = sorted(set(qreg31) - set(qreg32))
    reg_changed = sorted(i for i in set(qreg31) & set(qreg32)
                         if qreg31[i]["query"] != qreg32[i]["query"])
    voc_added = sorted(set(vocab32) - set(vocab31))
    voc_dropped = sorted(set(vocab31) - set(vocab32))
    voc_added_kind = {
        "v32_leaves": [i for i in voc_added if "_v32" in i],
        "fix_fixture": [i for i in voc_added if i.startswith("fix__")],
        "other": [i for i in voc_added
                  if "_v32" not in i and not i.startswith("fix__")],
    }

    gen_vocab32 = [i for i in vocab32 if i.startswith("gen_")]
    gen_reg32 = sorted(i for i in qreg32 if i.startswith("gen_"))
    reg_not_vocab = sorted(set(qreg32) - set(vocab32))
    s3b = json.loads(S3B.read_text())
    ev_entries = {i: {"query": qreg32[i]["query"],
                      "class": qreg32[i]["risk_class"]}
                  for i in sorted(qreg32) if i.startswith("ev_")}

    return {
        "vocab32_size": len(vocab32),
        "vocab32_unique": len(set(vocab32)),
        "vocab31_size": len(vocab31),
        "query_register32_size": len(qreg32),
        "query_register31_size": len(qreg31),
        "register_delta_v31_to_v32": {
            "added": reg_added, "removed": reg_removed,
            "query_changed": reg_changed},
        "vocab_delta_v31_to_v32": {
            "added_count": len(voc_added), "dropped": voc_dropped,
            "added_by_kind": {k: len(v) for k, v in voc_added_kind.items()},
            "added_other": voc_added_kind["other"]},
        "vocab_strata": {
            "register_backed_in_vocab": len(set(qreg32) & set(vocab32)),
            "register_not_in_vocab": reg_not_vocab,
            "fix_fixture_ids": len(fix_ids),
            "with_single_query": len(queries),
            "no_single_query": no_query},
        "census_vs_609_standing": {
            "matched_vocab_leaves": len(matched),
            "matched_distinct_register_leaves": len(matched_reg),
            "renames": {v: matched[v] for v in sorted(matched)},
            "adds": len(adds),
            "adds_detail": {v: adds[v] for v in sorted(adds)},
            "adds_matching_nonstanding_row": adds_match_nonstanding,
            "drops": len(drops),
            "drops_by_class": dict(Counter(r["class"] for r in drop_rows)),
            "drops_by_track": dict(Counter(r["track"] for r in drop_rows)),
            "drops_by_family_source": dict(
                Counter(r["family_source"] for r in drop_rows)),
            "gen_drops_entire": gen_drops,
            "duplicate_queries_within_vocab": dup_queries},
        "fixture_stratum": {
            "count": len(fix_ids),
            "all_embed_a_register_leaf": all(
                v["in_register_of_record"] for v in fix_map.values()),
            "embedded_standing_counts": dict(Counter(
                v["standing_of_embedded"] for v in fix_map.values())),
            "gen_fixture_namesakes": {
                f: v["embedded_leaf_id"] for f, v in sorted(fix_gen.items())},
            "gen_fixture_namesakes_by_standing": dict(Counter(
                by_id_all[v["embedded_leaf_id"]]["standing"]
                for v in fix_gen.values())),
            "drops_with_fixture_namesake": drops_with_fix_namesake,
            "map": fix_map},
        "gen_facts": {
            "gen_prefix_ids_in_vocab32": gen_vocab32,
            "gen_ids_in_query_register32": gen_reg32,
            "gen_register_ids_absent_from_vocab":
                sorted(set(gen_reg32) - set(vocab32)),
            "gen_fixture_namesakes_in_vocab": len(fix_gen),
            "s3b_record": s3b},
        "ev_entries_in_register32": ev_entries,
    }


# ------------------------------------------------------------------
# Part 2 — quarantine evidence (file scans)
# ------------------------------------------------------------------

def scan_lines(path, pattern):
    hits = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if re.search(pattern, line):
            hits.append({"line": n, "text": line.strip()[:220]})
    return hits


def part2():
    prod = D32 / "production"
    modules = sorted(prod.glob("*.py"))
    sklearn = {m.name: scan_lines(m, r"sklearn") for m in modules}
    gen_filters = {m.name: scan_lines(m, r'startswith\("gen_"\)')
                   for m in modules}
    fix_sites = {m.name: scan_lines(m, r"fix__") for m in modules}
    man = json.loads(MANIFEST32.read_text())
    fn = man.get("feature_names") or []
    z = np.load(NPZ, allow_pickle=True)
    keys = list(z.keys())
    string_arrays = {}
    for k in keys:
        a = z[k]
        if a.dtype.kind in "USO":
            string_arrays[k] = str(a)[:200]
    return {
        "production_modules_shipped": [m.name for m in modules],
        "sklearn_sites": sklearn,
        "gen_prefix_filter_sites": gen_filters,
        "fix_sites": fix_sites,
        "manifest": {
            "gen_column_status": man.get("gen_column_status"),
            "feature_names_count": len(fn),
            "feature_names_with_fix": [f for f in fn if "fix" in f],
            "feature_names_gen_prefix": [f for f in fn
                                         if f.startswith("gen")]},
        "models_npz": {
            "arrays": len(keys),
            "key_prefixes": dict(Counter(
                k.split("__")[0] for k in keys)),
            "string_or_object_arrays": string_arrays,
            "carries_leaf_name_arrays": bool(string_arrays)},
    }


# ------------------------------------------------------------------
# Part 4 — mining round
# ------------------------------------------------------------------

def load_docs():
    recs = [json.loads(l) for l in open(FULL)]
    for r in recs:
        r["_tokens"] = oc.tokenize((REPO / r["text_file"]).read_text())
        if r["arm"] == "A":
            r["_group"] = "A_pure" if r["variant"] == "pure" else "A_policy"
        else:
            r["_group"] = r["arm"]
        cats = (r.get("state") or {}).get("instrument_categories") or []
        r["_pcat"] = cats[0] if cats else None
    return recs


def ast_kinds(node, acc):
    acc.add(node[0])
    for ch in node[1:]:
        if isinstance(ch, tuple):
            ast_kinds(ch, acc)
        elif isinstance(ch, list):
            for c in ch:
                if isinstance(c, tuple):
                    ast_kinds(c, acc)
    return acc


def classify_form(ast):
    kinds = ast_kinds(ast, set())
    contains = {k: (k in kinds) for k in ("NEAR", "NEARCHAIN", "AND", "OR")}
    if "NEARCHAIN" in kinds:
        form = "chained-NEAR"
    elif "AND" in kinds or "OR" in kinds:
        form = "AND/OR composite"
    elif "NEAR" in kinds:
        form = "single-NEAR"
    elif ast[0] == "PHRASE" and len(ast[1]) == 1:
        form = "term"
    else:
        form = "phrase"
    return form, contains


def evaluate_leaf(entry, recs, group_sizes, p_by_cat):
    q = entry["query"]
    try:
        ast = oc.Parser(oc.lex_query(q)).parse()
    except Exception as exc:  # named, never approximated
        entry.update({"ports": False,
                      "port_error": f"{type(exc).__name__}: {exc}",
                      "form": None, "contains": None,
                      "outcome": "unevaluated", "groups": None,
                      "p_by_category": None, "own_class_p_fired": None})
        return entry
    form, contains = classify_form(ast)
    groups = {g: {"n_docs": group_sizes[g], "fired": 0, "prose_only": 0,
                  "with_instrument_leg": 0, "fired_docs": []}
              for g in GROUPS}
    p_by_cat_fired = Counter()
    for r in recs:
        f, leg = oc.evaluate(ast, r["_tokens"])
        if not f:
            continue
        g = groups[r["_group"]]
        g["fired"] += 1
        g["fired_docs"].append(r["doc_id"])
        if leg:
            g["with_instrument_leg"] += 1
        else:
            g["prose_only"] += 1
        if r["_group"] == "P":
            p_by_cat_fired[r["_pcat"]] += 1
    fires_a = bool(groups["A_pure"]["fired"] or groups["A_policy"]["fired"])
    own = OWN_CLASS_P.get(entry.get("class"))
    own_p = p_by_cat_fired.get(own, 0) if own else 0
    any_p = sum(p_by_cat_fired.values())
    if fires_a:
        outcome = "convicted"
    elif own and own_p:
        outcome = "near"
    elif not own and any_p:
        outcome = "near-noclass"
    else:
        outcome = "silent-other"
    entry.update({
        "ports": True, "port_error": None, "form": form,
        "contains": contains, "link_realization": bool(contains["NEARCHAIN"]),
        "outcome": outcome, "groups": groups,
        "p_by_category": {c: {"n_docs": p_by_cat[c],
                              "fired": p_by_cat_fired.get(c, 0)}
                          for c in sorted(p_by_cat)},
        "own_class_p_fired": own_p if own else None})
    return entry


def prior_round_ids():
    priced = {}
    for name, path in PRIOR_ROUNDS.items():
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        ids = set()
        if name == "v30_round":
            for leaf in data.get("leaves", []):
                ids.add(leaf.get("leaf_id"))
        else:
            for s in (data.get("part2_sets") or {}).values():
                for leaf in s:
                    ids.add(leaf.get("leaf_id"))
        priced[name] = ids
    return priced


def part4(recs, census):
    group_sizes = Counter(r["_group"] for r in recs)
    p_by_cat = Counter(r["_pcat"] for r in recs if r["_group"] == "P")
    qreg32 = {e["leaf_id"]: e for e in json.loads(QREG32.read_text())}
    rows = list(csv.DictReader(open(REGISTER_CSV)))
    standing = {r["leaf_id"]: r for r in rows if r["standing"] == "standing"}
    priced_prior = prior_round_ids()

    sets = {}

    # --- the 19 Wave 9 leaves, first ---
    w9 = []
    for lid in sorted(i for i in qreg32 if "_v32" in i):
        e = qreg32[lid]
        kind, instrument, anchor = WAVE9_ANCHOR[lid]
        token = WAVE9_ANCHOR_TOKEN[lid]
        cross = sorted(
            lid2 for lid2, r in standing.items()
            if token in r["query"].lower()
            and ("warrant" in r["query"].lower()
                 or e["risk_class"] == "cp"))
        w9.append({
            "leaf_id": lid, "query": e["query"],
            "class": e["risk_class"], "role": e.get("role"),
            "in_leaf_vocab": lid in set(
                json.loads(VOCAB32.read_text())),
            "anchor_kind": kind, "instrument_phrase": instrument,
            "anchor_form": anchor,
            "crossread_standing_leaves_same_anchor": cross,
            "set": "wave9_19"})
    sets["wave9_19"] = [evaluate_leaf(e, recs, group_sizes, p_by_cat)
                        for e in w9]

    # --- the other novel leaves (census adds minus the 19) ---
    adds = census["census_vs_609_standing"]["adds_detail"]
    others = []
    for vid in sorted(adds):
        if "_v32" in vid:
            continue
        a = adds[vid]
        others.append({
            "leaf_id": vid, "query": a["query"], "class": a["class"],
            "role": a.get("role"),
            "priced_in_prior_rounds": sorted(
                name for name, ids in priced_prior.items()
                if vid in ids),
            "set": "other_novel"})
    sets["other_novel"] = [evaluate_leaf(e, recs, group_sizes, p_by_cat)
                           for e in others]
    return sets, {"group_sizes": dict(group_sizes),
                  "p_by_category_sizes": dict(p_by_cat)}


def main():
    c1 = part1()
    ev = part2()
    recs = load_docs()
    sets, run_info = part4(recs, c1)
    outcome_counts = {name: dict(Counter(e["outcome"] for e in leaves))
                      for name, leaves in sets.items()}
    print("part1: vocab32", c1["vocab32_size"], "| register32",
          c1["query_register32_size"], "| census adds",
          c1["census_vs_609_standing"]["adds"], "drops",
          c1["census_vs_609_standing"]["drops"])
    print("part4 outcomes:", outcome_counts)
    json.dump({
        "run": {"docs": len(recs), **run_info,
                "near_criterion": (
                    "near = silent on arm A and fires on >=1 arm-P doc "
                    "of its own class (ir->IR, fx->FX, cp->CP, eq->EQ); "
                    "near-noclass = silent on arm A, class has no "
                    "own-class P arm (cr, shared, or none assigned), "
                    "fires on >=1 arm-P doc of any category")},
        "part1_census": c1,
        "part2_evidence": ev,
        "part4_outcome_counts": outcome_counts,
        "part4_sets": sets,
    }, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
