#!/usr/bin/env python3
"""v3.0 delta-mining round driver — lane 11 (2026-12-04).

Conviction + census legs over the 422 vocab leaves that the v3.0
supplement censused as novel to the register of record
(v30-supplement.json check1.adds). Every leaf runs through the
chained-NEAR-extended evaluator (pricing/old2_control.py) over the
EXISTING 390 full-run documents (no regeneration, no EFTS):

  A_pure 60, A_policy 60 (the no-position control),
  B 120, M 60, C 40 (context arms),
  P 50 = 10 per instrument category IR/FX/CP/EQ/GEN (positive arm).

Outcomes, applied uniformly:
  unevaluated  — the query does not port to the evaluator's grammar
                 (parse error, named; never approximated);
  convicted    — fires on arm A (either variant) at any rate:
                 an existence leaf in the control's terms;
  near         — silent on arm A and fires on >=1 arm-P document of
                 its own class (ir->IR, fx->FX, cp->CP, eq->EQ);
  near-noclass — silent on arm A, class has no own-class P arm
                 (cr: no CR positive arm exists; shared: no single
                 class), and fires on >=1 arm-P document of any
                 category. Reported separately from `near`.
  silent-other — none of the above.

Form, by stated precedence over the parsed AST:
  chained-NEAR if a NEARCHAIN node is present (LINK REALIZATION
  standing attaches); else AND/OR composite if an AND/OR node is
  present; else single-NEAR if a NEAR node is present; else term
  (single-token phrase); else phrase. Contains-flags for NEAR /
  NEARCHAIN / AND / OR are recorded per leaf regardless.

Also folds in LEG 3: the s17 leaf audit's 27 leaves are checked
against the 422 (ids + queries) and flagged per leaf.

Writes pricing/old2-control-docs/v30-mining-round.json.
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "pricing"))

import old2_control as oc  # noqa: E402

FULL = HERE / "full.jsonl"
PART1 = HERE / "v30-supplement.json"
OUT = HERE / "v30-mining-round.json"
DELTA = Path.home() / "workspace" / "fiesta_delta_v30" / "extracted"
QREG = DELTA / "production" / "query_register.json"
S17 = DELTA / "research" / "v30_s17_parity_and_leaf_audit.json"

OWN_CLASS_P = {"ir": "IR", "fx": "FX", "cp": "CP", "eq": "EQ"}
GROUPS = ["A_pure", "A_policy", "B", "M", "C", "P"]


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
        elif isinstance(ch, (list,)):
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


def main():
    recs = load_docs()
    group_sizes = Counter(r["_group"] for r in recs)
    p_by_cat = Counter(r["_pcat"] for r in recs if r["_group"] == "P")

    part1 = json.load(open(PART1))
    adds = part1["check1"]["adds"]
    qreg = {e["leaf_id"]: e for e in json.load(open(QREG))}
    s17 = json.load(open(S17))["v30_leaf_audit"]
    s17_ids = {e["leaf_id"] for e in s17}
    s17_fold = {
        "n_s17_leaves": len(s17),
        "all_in_422": all(e["leaf_id"] in adds for e in s17),
        "query_mismatches_vs_422": [
            e["leaf_id"] for e in s17
            if e["leaf_id"] in adds and adds[e["leaf_id"]]["query"] != e["query"]
        ],
    }

    leaves = []
    for leaf_id in sorted(adds):
        q = adds[leaf_id]["query"]
        entry = {
            "leaf_id": leaf_id,
            "query": q,
            "class": qreg[leaf_id]["risk_class"] if leaf_id in qreg else None,
            "role": qreg[leaf_id].get("role") if leaf_id in qreg else None,
            "in_s17_leaf_audit": leaf_id in s17_ids,
        }
        try:
            ast = oc.Parser(oc.lex_query(q)).parse()
        except Exception as exc:  # named, never approximated
            entry.update({
                "ports": False,
                "port_error": f"{type(exc).__name__}: {exc}",
                "form": None, "contains": None,
                "outcome": "unevaluated",
                "groups": None, "p_by_category": None,
            })
            leaves.append(entry)
            continue
        form, contains = classify_form(ast)
        groups = {g: {"n_docs": group_sizes[g], "fired": 0,
                      "prose_only": 0, "with_instrument_leg": 0,
                      "fired_docs": []} for g in GROUPS}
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
        own = OWN_CLASS_P.get(entry["class"])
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
            "ports": True, "port_error": None,
            "form": form, "contains": contains,
            "link_realization": bool(contains["NEARCHAIN"]),
            "outcome": outcome,
            "groups": groups,
            "p_by_category": {c: {"n_docs": p_by_cat[c],
                                  "fired": p_by_cat_fired.get(c, 0)}
                              for c in sorted(p_by_cat)},
            "own_class_p_fired": own_p if own else None,
        })
        leaves.append(entry)

    census = Counter()
    for e in leaves:
        census[(e["class"], e["form"] or "DOES-NOT-PORT", e["outcome"])] += 1
    outcomes = Counter(e["outcome"] for e in leaves)
    print(f"422-leaf run: {dict(outcomes)}")
    print(f"group sizes: {dict(group_sizes)}; P by category: {dict(p_by_cat)}")
    print(f"s17 fold-in: {s17_fold}")

    json.dump({
        "run": {
            "leaves": len(leaves),
            "docs": len(recs),
            "group_sizes": dict(group_sizes),
            "p_by_category_sizes": dict(p_by_cat),
            "outcome_counts": dict(outcomes),
            "census_class_form_outcome": {
                "|".join(k): v for k, v in sorted(census.items())},
            "near_criterion": (
                "near = silent on arm A and fires on >=1 arm-P doc of "
                "its own class (ir->IR, fx->FX, cp->CP, eq->EQ); "
                "near-noclass = silent on arm A, class has no "
                "own-class P arm (cr, shared), fires on >=1 arm-P "
                "doc of any category"),
        },
        "s17_fold_in": s17_fold,
        "leaves": leaves,
    }, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
