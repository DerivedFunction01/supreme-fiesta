#!/usr/bin/env python3
"""v3.1 supplement + mining-round driver — lane 11 (2026-12-05).

PART 1 (supplement / census): the v3.1 leaf vocab
(fiesta_delta_v31/x/production/artifacts/v3.1/leaf_vocab.json)
censused against the register of record (harvest/query-register.csv,
609 standing), both directions, query-keyed through the control
evaluator's own parser (canonical AST; normalized-string fallback
where a query uses operators outside that grammar), in the v3.0
supplement's form. Vocab strata kept distinct throughout:
  - register-backed ids (queries from the delta's
    query_register.json, 546 entries, plus build_leaves.py
    LeafSpecs for vocab ids the register does not carry);
  - pack/union ids carrying no single query expression;
  - fix__* fixture ids (112), censused by the register-of-record
    leaf id embedded in the fixture name, as their own stratum.
Also: v3.0 -> v3.1 register and vocab deltas, and the gen_* facts
(vocab presence, register presence, fixture-namesake presence).

PART 2 (mining round): three expression sets evaluated through the
chained-NEAR-extended evaluator (pricing/old2_control.py) over the
EXISTING 390 full-run documents (no regeneration, no EFTS):
  - v31_32: the 32 novel _v31 leaves (queries from the delta's
    query_register.json; classes from risk_class; surface/role
    from research s3's passed list, byte-identical queries);
  - s3_rejected: the 20 candidates research s3 rejected, each with
    its query and rejection reason (fold-in set, named);
  - s2_probes: distinct probe expressions from research s2's
    surface_triage whose canonical query is not already in the
    two sets above (fold-in set, named; probe ids are
    s2probe_<probe>, classes = the classes the probe was run
    under in s2).
Outcomes, the v3.0 round's, applied uniformly:
  unevaluated / convicted (fires on arm A) / near (silent on A,
  fires on >=1 own-class arm-P doc; ir->IR, fx->FX, cp->CP,
  eq->EQ) / near-noclass (silent on A, no own-class P arm, fires
  on >=1 arm-P doc of any category) / silent-other.
Chained-NEAR results carry the LINK REALIZATION standing.

Writes pricing/old2-control-docs/v31-supplement-mining.json.
"""

import ast
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "pricing"))

import old2_control as oc  # noqa: E402

FULL = HERE / "full.jsonl"
OUT = HERE / "v31-supplement-mining.json"
REGISTER_CSV = REPO / "harvest" / "query-register.csv"
D31 = Path.home() / "workspace" / "fiesta_delta_v31" / "x"
D30 = Path.home() / "workspace" / "fiesta_delta_v30" / "extracted"
VOCAB31 = D31 / "production" / "artifacts" / "v3.1" / "leaf_vocab.json"
VOCAB30 = D30 / "production" / "artifacts" / "v3.0" / "leaf_vocab.json"
QREG31 = D31 / "production" / "query_register.json"
QREG30 = D30 / "production" / "query_register.json"
BUILD31 = D31 / "production" / "build_leaves.py"
S2 = D31 / "research" / "v31_s2_surface_triage.json"
S3 = D31 / "research" / "v31_s3_multisurface_candidates.json"
S10 = D31 / "research" / "v31_s10_live_panel_repro.json"

OWN_CLASS_P = {"ir": "IR", "fx": "FX", "cp": "CP", "eq": "EQ"}
GROUPS = ["A_pure", "A_policy", "B", "M", "C", "P"]


# ------------------------------------------------------------------
# Canonical query keys (the v3.0 supplement's method)
# ------------------------------------------------------------------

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

def leafspec_queries(path):
    """{leaf_id: query} from literal LeafSpec(...) calls (ast)."""
    tree = ast.parse(path.read_text())
    out = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "LeafSpec" and len(node.args) >= 8
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[7], ast.Constant)):
            out[node.args[0].value] = node.args[7].value
    return out


def part1():
    vocab31 = json.loads(VOCAB31.read_text())
    vocab30 = json.loads(VOCAB30.read_text())
    qreg31 = {e["leaf_id"]: e for e in json.loads(QREG31.read_text())}
    qreg30 = {e["leaf_id"]: e for e in json.loads(QREG30.read_text())}
    specs = leafspec_queries(BUILD31)

    rows = list(csv.DictReader(open(REGISTER_CSV)))
    standing = {r["leaf_id"]: r for r in rows if r["standing"] == "standing"}
    by_id_all = {r["leaf_id"]: r for r in rows}

    # --- vocab strata ---
    fix_ids = sorted(i for i in vocab31 if i.startswith("fix__"))
    nonfix = [i for i in vocab31 if not i.startswith("fix__")]
    queries = {}       # vocab id -> query (single expression)
    query_source = {}
    no_query = []
    for i in nonfix:
        if i in qreg31:
            queries[i] = qreg31[i]["query"]
            query_source[i] = "query_register.json"
        elif i in specs:
            queries[i] = specs[i]
            query_source[i] = "build_leaves.py LeafSpec"
        else:
            no_query.append(i)

    # --- query-keyed census vs the 609 standing ---
    reg_key = {}
    for lid, r in standing.items():
        reg_key.setdefault(canon_key(r["query"]), []).append(lid)
    matched = {}       # vocab id -> [standing leaf_ids]
    adds = {}
    for vid, q in queries.items():
        k = canon_key(q)
        if k in reg_key:
            matched[vid] = reg_key[k]
        else:
            adds[vid] = {"query": q, "query_source": query_source[vid]}
    matched_reg = sorted({lid for v in matched.values() for lid in v})
    drops = sorted(set(standing) - set(matched_reg))
    # adds that match a NON-standing register row instead
    all_key = {}
    for lid, r in by_id_all.items():
        all_key.setdefault(canon_key(r["query"]), []).append(lid)
    adds_match_nonstanding = {
        vid: all_key[canon_key(a["query"])]
        for vid, a in adds.items() if canon_key(a["query"]) in all_key}

    drop_rows = [standing[d] for d in drops]
    drops_by_class = Counter(r["class"] for r in drop_rows)
    drops_by_track = Counter(r["track"] for r in drop_rows)
    drops_by_family = Counter(r["family_source"] for r in drop_rows)
    gen_drops = sorted(d for d in drops if d.startswith("gen."))

    # duplicate queries inside the vocab itself
    key_to_vids = defaultdict(list)
    for vid, q in queries.items():
        key_to_vids[canon_key(q)].append(vid)
    dup_queries = {repr(k): sorted(v) for k, v in key_to_vids.items()
                   if len(v) > 1}

    # --- fixture stratum: embedded register-of-record ids ---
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

    # --- v3.0 -> v3.1 deltas ---
    reg_added = sorted(set(qreg31) - set(qreg30))
    reg_removed = sorted(set(qreg30) - set(qreg31))
    reg_changed = sorted(i for i in set(qreg30) & set(qreg31)
                         if qreg30[i]["query"] != qreg31[i]["query"])
    voc_added = sorted(set(vocab31) - set(vocab30))
    voc_dropped = sorted(set(vocab30) - set(vocab31))
    voc_added_kind = {
        "v31_leaves": [i for i in voc_added if "_v31" in i],
        "fix_fixture": [i for i in voc_added if i.startswith("fix__")],
        "other": [i for i in voc_added
                  if "_v31" not in i and not i.startswith("fix__")],
    }

    # --- gen_* facts ---
    gen_vocab31 = [i for i in vocab31 if i.startswith("gen_")]
    gen_reg31 = sorted(i for i in qreg31 if i.startswith("gen_"))
    gen_reg_not_vocab = sorted(set(gen_reg31) - set(vocab31))
    reg_not_vocab = sorted(set(qreg31) - set(vocab31))
    vocab_nonfix_not_reg = sorted(set(nonfix) - set(qreg31))
    s10 = json.loads(S10.read_text())

    return {
        "vocab31_size": len(vocab31),
        "vocab31_unique": len(set(vocab31)),
        "vocab30_size": len(vocab30),
        "query_register31_size": len(qreg31),
        "query_register30_size": len(qreg30),
        "register_delta_v30_to_v31": {
            "added": reg_added, "removed": reg_removed,
            "query_changed": reg_changed},
        "vocab_delta_v30_to_v31": {
            "added_count": len(voc_added), "dropped": voc_dropped,
            "added_by_kind": {k: len(v) for k, v in voc_added_kind.items()},
            "added_other": voc_added_kind["other"]},
        "vocab_strata": {
            "register_backed_in_vocab": len(set(qreg31) & set(vocab31)),
            "register_not_in_vocab": reg_not_vocab,
            "vocab_nonfix_not_in_register": vocab_nonfix_not_reg,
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
            "drops_by_class": dict(drops_by_class),
            "drops_by_track": dict(drops_by_track),
            "drops_by_family_source": dict(drops_by_family),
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
            "gen_prefix_ids_in_vocab31": gen_vocab31,
            "gen_ids_in_query_register31": gen_reg31,
            "gen_register_ids_absent_from_vocab": gen_reg_not_vocab,
            "gen_fixture_namesakes_in_vocab": len(fix_gen),
            "s10_record": {k: s10.get(k) for k in (
                "leaf_vocab_count", "gen_vocab_violations",
                "gen_quarantine_max_abs_diff",
                "gen_quarantine_state_diffs", "sha256")}},
    }


# ------------------------------------------------------------------
# Part 2 — mining round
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


def part2(recs):
    group_sizes = Counter(r["_group"] for r in recs)
    p_by_cat = Counter(r["_pcat"] for r in recs if r["_group"] == "P")
    qreg31 = {e["leaf_id"]: e for e in json.loads(QREG31.read_text())}
    s3 = json.loads(S3.read_text())
    s2 = json.loads(S2.read_text())

    sets = {}

    # --- the 32 _v31 leaves ---
    s3_passed = {e["leaf_id"]: e for e in s3["passed"]}
    leaves32 = []
    for lid in sorted(i for i in qreg31 if "_v31" in i):
        e = qreg31[lid]
        leaves32.append({
            "leaf_id": lid, "query": e["query"],
            "class": e["risk_class"],
            "surface": s3_passed.get(lid, {}).get("surface"),
            "role": e.get("role"),
            "is_modal": lid.startswith("v31_mod_"),
            "set": "v31_32"})
    sets["v31_32"] = [evaluate_leaf(e, recs, group_sizes, p_by_cat)
                      for e in leaves32]

    # --- fold-in: s3 rejected candidates (named, with reasons) ---
    rej = []
    for e in s3["rejected"]:
        rej.append({"leaf_id": e["leaf_id"], "query": e["query"],
                    "class": None, "surface": None,
                    "role": "s3_rejected_candidate",
                    "rejection_reason": e.get("reason"),
                    "is_modal": e["leaf_id"].startswith("v31_mod_"),
                    "set": "s3_rejected"})
    sets["s3_rejected"] = [evaluate_leaf(e, recs, group_sizes, p_by_cat)
                           for e in rej]

    # --- fold-in: s2 surface_triage probes (distinct expressions) ---
    seen = {}
    for e in leaves32 + rej:
        seen[canon_key(e["query"])] = e["leaf_id"]
    probes = {}
    for cls, surfs in s2["surface_triage"].items():
        for surf, plist in surfs.items():
            for p in plist:
                k = canon_key(p["query"])
                rec = probes.setdefault(k, {
                    "probe": p["probe"], "query": p["query"],
                    "probed_under_classes": set(), "surfaces": set(),
                    "already_in_sets": seen.get(k)})
                rec["probed_under_classes"].add(cls)
                rec["surfaces"].add(surf)
    probe_entries = []
    for k, rec in sorted(probes.items(), key=lambda kv: kv[1]["probe"]):
        if rec["already_in_sets"]:
            continue
        probe_entries.append({
            "leaf_id": f"s2probe_{rec['probe']}", "query": rec["query"],
            "class": None,
            "probed_under_classes": sorted(rec["probed_under_classes"]),
            "surface": sorted(rec["surfaces"]),
            "role": "s2_surface_triage_probe",
            "is_modal": rec["probe"].startswith("mod_"),
            "set": "s2_probes"})
    sets["s2_probes"] = [evaluate_leaf(e, recs, group_sizes, p_by_cat)
                         for e in probe_entries]
    s2_summary = {
        "probe_rows_total": sum(len(pl) for surfs in
                                s2["surface_triage"].values()
                                for pl in surfs.values()),
        "distinct_probe_expressions": len(probes),
        "already_in_32_or_s3_rejected": {
            rec["probe"]: rec["already_in_sets"]
            for rec in probes.values() if rec["already_in_sets"]},
        "folded_in_new": len(probe_entries),
    }
    return sets, s2_summary, {"group_sizes": dict(group_sizes),
                              "p_by_category_sizes": dict(p_by_cat)}


def main():
    c1 = part1()
    recs = load_docs()
    sets, s2_summary, run_info = part2(recs)
    outcome_counts = {name: dict(Counter(e["outcome"] for e in leaves))
                      for name, leaves in sets.items()}
    print("part1: vocab31", c1["vocab31_size"], "| register31",
          c1["query_register31_size"], "| census adds",
          c1["census_vs_609_standing"]["adds"], "drops",
          c1["census_vs_609_standing"]["drops"])
    print("part2 outcomes:", outcome_counts)
    print("s2 fold-in:", s2_summary)
    json.dump({
        "run": {"docs": len(recs), **run_info,
                "near_criterion": (
                    "near = silent on arm A and fires on >=1 arm-P doc "
                    "of its own class (ir->IR, fx->FX, cp->CP, eq->EQ); "
                    "near-noclass = silent on arm A, class has no "
                    "own-class P arm (cr, shared, or none assigned), "
                    "fires on >=1 arm-P doc of any category")},
        "part1_census": c1,
        "part2_outcome_counts": outcome_counts,
        "s2_fold_in_summary": s2_summary,
        "part2_sets": sets,
    }, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
