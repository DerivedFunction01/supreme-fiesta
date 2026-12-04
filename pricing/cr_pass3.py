#!/usr/bin/env python3
"""CR pass 3 — lane 14 (CR cascade).

Prices, on the pass-2 register basis under the cured pooled path
(SPEC S7 standing form), the families pass 2 left named:

  A. Reversed-order protection-role forms (binding input 9): pass 2's
     protection_role leaf is protection-first order ("protection
     sold / buyer / seller"); filings write the verb first ("sold
     protection", "selling protection", "purchased protection").
     Both orders priced, plus the CMBX NEAR pairings in the
     reversed order (pass 2's protection-first pairings priced 0/0).
  B. The credit/basket generator family (binding input 10, joint
     list form): this lane's cr-composite additions priced per
     generated form -- the credit-linked noun-set crossings split
     per noun (pass 2 carried them pooled in credit_linked_note;
     the split prices each crossing and the run checks the union
     against the pooled leaf), the basket crossings, and the
     options-on-credit forms. Lane 03's enumerated cross-product
     bodies price from lane 03's own account (the joint account of
     record); the forms here are the ones its derivation cannot
     generate (the noun set sits in neither of its pools).
  C. Convergence candidates (first look, pricing/cr-convergence-
     20261129.md): reference obligations split out of pass 2's
     pooled reference_entity leaf, recovery rates, credit
     curve/slope, tranche in credit context (NEAR-gated per R-B12:
     a bare generic term spots nothing alone).

Verdicts ride on priced combinations (input 8): T_full is carried
unchanged from pass 2 for comparability; T_p3 = T_full plus the
pass-3 families, each family also priced as its own node.

Leg split: this script is the register-basis leg. The EFTS
participation leaf runs (input 9, second half) price against
lane 02's counts store when the CR-leaf fanout lands; the report
names that leg's state separately.

Run form: venue, pooled (multiprocessing.Pool over bodies, patterns
compiled once, single combined alternation over the boolean-only
leaves, per-leaf finditer for NEAR-feeding leaves -- the cured
cr_pass2 construction, imported from cr_pass2, not re-implemented).
Requires zstandard in the run environment (as cr_pass2 does).

Usage: cr_pass3.py --db label=store.sqlite [--db ...]
       --knowns register/knowns.csv --outdir pricing/
"""

import argparse
import csv as csv_mod
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import cr_pass2 as p2  # noqa: E402
import zstandard  # noqa: E402

CI = re.IGNORECASE

# --- pass-3 leaves (new; pass-2 leaves are imported, never copied) ---------
P3_LEAVES: dict[str, re.Pattern] = {
    # A. reversed-order protection roles (verb first)
    "prot_sold_rev": re.compile(
        r"(?:sold|selling|sells)\s+(?:credit\s+)?protection\b", CI),
    "prot_bought_rev": re.compile(
        r"(?:purchased|purchasing|bought|buying|buys)\s+(?:credit\s+)?protection\b", CI),
    "prot_written_rev": re.compile(
        r"(?:written|writing|writes)\s+(?:credit\s+)?protection\b", CI),
    # B1. credit-linked noun-set crossings, split per noun
    "cln_notes": re.compile(r"credit[-\s]linked\s+(?:senior\s+)?notes?", CI),
    "cln_bonds": re.compile(r"credit[-\s]linked\s+bonds?", CI),
    "cln_debentures": re.compile(r"credit[-\s]linked\s+debentures?", CI),
    "cln_debt": re.compile(r"credit[-\s]linked\s+debt\b", CI),
    "cln_loans": re.compile(r"credit[-\s]linked\s+(?:loans?|borrowings?)", CI),
    "cln_securities": re.compile(r"credit[-\s]linked\s+securities", CI),
    "cln_bare": re.compile(r"credit[-\s]linked\b(?!\s+(?:senior\s+)?(?:notes?|bonds?|debentures?|debt|loans?|borrowings?|securities))", CI),
    # B2. basket crossings
    "basket_default_swap": re.compile(r"basket[-\s]default\s+swaps?", CI),
    "basket_default_note": re.compile(r"basket[-\s]default\s+(?:notes?|bonds?|securities)", CI),
    "basket_linked": re.compile(r"basket[-\s]linked", CI),
    "basket_protection": re.compile(r"basket\s+(?:credit\s+)?protection", CI),
    "basket_index": re.compile(r"basket\s+(?:index|indices)", CI),
    "ftd_swap": re.compile(r"first[-\s]to[-\s]default\s+swaps?", CI),
    "ftd_basket": re.compile(r"first[-\s]to[-\s]default\s+basket", CI),
    "credit_basket_phrase": re.compile(r"credit\s+basket", CI),
    # B3. options on credit
    "cds_option": re.compile(
        r"(?:credit[-\s]default\s+(?:swap\s+)?options?|\bCDS\b\s+options?)", CI),
    "cds_swaption": re.compile(
        r"(?:credit[-\s]default\s+swaptions?|\bCDS\b\s+swaptions?)", CI),
    "option_on_credit": re.compile(
        r"options?\s+on\s+(?:credit[-\s]default|credit\s+derivatives?|CDS\b)", CI),
    # C. convergence candidates
    "reference_obligations": re.compile(r"reference\s+obligations?", CI),
    "recovery_rate": re.compile(r"recovery\s+rates?", CI),
    "credit_curve": re.compile(r"credit\s+(?:curve|slope|spread\s+curve)", CI),
    "tranche_token": re.compile(r"\btranches?\b", CI),
}

LEAVES: dict[str, re.Pattern] = {**p2.LEAVES, **P3_LEAVES}

P3_NEARS: dict[str, tuple[str, str, int]] = {
    # A. CMBX pairings in the reversed (verb-first) order
    "cmbx_protsold_w20": ("cmbx", "prot_sold_rev", 20),
    "cmbx_protbought_w20": ("cmbx", "prot_bought_rev", 20),
    # C. tranche prices only in credit context (R-B12)
    "tranche_credit_w30": ("tranche_token", "credit_derivatives", 30),
    "tranche_cds_w30": ("tranche_token", "cds_phrase", 30),
}

NEARS: dict[str, tuple[str, str, int]] = {**p2.NEARS, **P3_NEARS}

# --- firing partition (the cured construction, over the merged sets) -------
NEAR_LEAVES = {a for a, _, _ in NEARS.values()} | {b for _, b, _ in NEARS.values()}
# Partition extension the merged set forces: several pass-3 leaves share
# a start position with a pass-2 leaf whose span overlaps theirs
# (cln_* against credit_linked_note, basket_default_* against
# basket_default, ftd_* against first_to_default, reference_obligations
# against reference_entity, cds_option / cds_swaption against
# credit_default_bare). In the combined alternation only the first
# branch at a position fires, so these leaves fire per-leaf, exactly
# as NEAR-feeding leaves do; pass-2 branches keep alternation priority
# (dict order), so every carried pass-2 firing is preserved.
PER_LEAF = NEAR_LEAVES | {
    "cln_notes", "cln_bonds", "cln_debentures", "cln_debt", "cln_loans",
    "cln_securities", "basket_default_swap", "basket_default_note",
    "ftd_swap", "ftd_basket", "reference_obligations",
    "cds_option", "cds_swaption",
}
BOOL_LEAVES = [lid for lid in LEAVES if lid not in PER_LEAF]


def _alt_branch(lid: str) -> str:
    rx = LEAVES[lid]
    if rx.flags & re.IGNORECASE:
        return f"(?P<{lid}>(?i:{rx.pattern}))"
    return f"(?P<{lid}>{rx.pattern})"


BOOL_ALT = re.compile("|".join(_alt_branch(lid) for lid in BOOL_LEAVES))


# --- pass-3 tree nodes (pass-2 nodes carried via p2.tree_nodes) ------------
def tree_nodes3(f: dict[str, bool]) -> dict[str, bool]:
    out = p2.tree_nodes(f)
    cln_any = any(f[k] for k in (
        "cln_notes", "cln_bonds", "cln_debentures", "cln_debt",
        "cln_loans", "cln_securities"))
    basket_any = any(f[k] for k in (
        "basket_default", "basket_default_swap", "basket_default_note",
        "basket_linked", "basket_protection", "basket_index",
        "ftd_swap", "ftd_basket", "first_to_default",
        "credit_basket_phrase"))
    optcred_any = f["cds_option"] or f["cds_swaption"] or f["option_on_credit"]
    p_rev = f["prot_sold_rev"] or f["prot_bought_rev"] or f["prot_written_rev"]
    conv_any = (
        f["reference_obligations"] or f["recovery_rate"] or f["credit_curve"]
        or f["tranche_credit_w30"] or f["tranche_cds_w30"])
    out.update({
        "P_rev": p_rev,
        "CLN_any": cln_any,
        # equivalence check the run prices: the per-noun split's union
        # against pass 2's pooled credit_linked_note leaf
        "CLN_matches_pooled": cln_any == f["credit_linked_note"],
        "BASKET_any": basket_any,
        "OPTCRED_any": optcred_any,
        "CONV_any": conv_any,
        "T_p3": out["T_full"] or p_rev or basket_any or optcred_any or conv_any,
    })
    return out


ALL_FORMS = list(LEAVES) + list(NEARS) + [
    "T_strict", "T_tier1", "T_anchor", "T_tier1_anchor", "P_general",
    "P_named", "P_bare_partic_only", "T_tier2", "T_full", "T_full_named",
    "P_rev", "CLN_any", "CLN_matches_pooled", "BASKET_any", "OPTCRED_any",
    "CONV_any", "T_p3",
]


def work_one(item):
    """Pool worker, the cured form: boolean-only leaves in the single
    combined alternation pass, NEAR-feeding leaves per-leaf over the
    once-computed word-start array."""
    label, acc, report_date, blob = item
    raw = zstandard.ZstdDecompressor().decompress(
        blob, max_output_size=64 * 1024 * 1024)
    prose, table = p2.split_table_prose(raw)
    full = prose + " " + table
    starts = [m.start() for m in p2.WORD_RE.finditer(full)]
    bool_fired = dict.fromkeys(BOOL_LEAVES, False)
    for m in BOOL_ALT.finditer(full):
        bool_fired[m.lastgroup] = True
    forms: dict[str, bool] = {}
    pos_cache: dict[str, list[int]] = {}
    for lid, rx in LEAVES.items():
        if lid in NEAR_LEAVES:
            pos_cache[lid] = p2.word_positions(starts, rx, full)
            forms[lid] = bool(pos_cache[lid])
        elif lid in PER_LEAF:
            forms[lid] = bool(rx.search(full))
        else:
            forms[lid] = bool_fired[lid]
    forms["cds_in_table"] = bool(LEAVES["cds_phrase"].search(table))
    for nid, (a, b, w) in NEARS.items():
        forms[nid] = p2.near(pos_cache[a], pos_cache[b], w)
    forms.update(tree_nodes3(forms))
    y = None
    if report_date:
        try:
            y = int(report_date[:4])
        except ValueError:
            y = None
    return acc, {
        "corpus": label, "era_pop": p2.era_of_year(y),
        "report_year": y, "forms": forms,
        "snips_part": p2.snippets(full, LEAVES["participation_token"], cap=1)
        if forms["participation_token"] else [],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", action="append", required=True,
                    help="label=path sqlite store; repeatable")
    ap.add_argument("--knowns", default="knowns.csv")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    register: dict[str, dict] = {}
    with open(args.knowns, newline="") as fh:
        for row in csv_mod.DictReader(fh):
            if row["risk_class"] == "cr":
                register[row["accession"]] = {
                    "cik": row["cik"], "fy": int(row["fiscal_year"]),
                    "state": row["state"],
                    "state_bucket": row["state"].split(" - ")[0],
                }

    items: list = []
    seen: set[str] = set()
    corpus_counts: dict[str, int] = {}
    for spec in args.db:
        label, path = spec.split("=", 1)
        con = sqlite3.connect(path)
        con.row_factory = sqlite3.Row
        cols = {r[1] for r in con.execute("PRAGMA table_info(cases)")}
        want = [c for c in ("accession", "form", "filing_date", "report_date")
                if c in cols]
        cases = con.execute(
            f"SELECT {', '.join(want)} FROM cases").fetchall()
        blobs = {}
        for sha, comp in con.execute("SELECT body_sha256, compressed_body FROM body_blobs"):
            blobs[sha] = comp
        sha_by_acc = {}
        for r in con.execute("SELECT accession, body_sha256 FROM cases"):
            sha_by_acc[r["accession"]] = r["body_sha256"]
        n_new = 0
        for case in cases:
            acc = case["accession"]
            if acc in seen:
                continue
            seen.add(acc)
            rd = case["report_date"] if "report_date" in case.keys() else None
            items.append((label, acc, rd, blobs[sha_by_acc[acc]]))
            n_new += 1
        corpus_counts[label] = n_new
        con.close()
        print(f"corpus {label}: {n_new} new docs (total {len(seen)})", file=sys.stderr)

    docs: dict[str, dict] = {}
    with Pool() as pool:
        for acc, record in pool.map(work_one, items):
            docs[acc] = record

    pop: dict[str, dict] = {}
    for fid in ALL_FORMS + ["cds_in_table"]:
        c = {"docs": 0, "eras": Counter()}
        for d in docs.values():
            if d["forms"].get(fid):
                c["docs"] += 1
                c["eras"][d["era_pop"]] += 1
        pop[fid] = {"docs": c["docs"], "eras": dict(c["eras"])}

    gold_present = {acc: r for acc, r in register.items() if acc in docs}
    gold_missing = sorted(set(register) - set(docs))
    score: dict[str, dict] = {}
    for fid in ALL_FORMS:
        s = {"active_fired": 0, "active_total": 0, "inactive_fired": 0,
             "inactive_total": 0, "by_era": defaultdict(
                 lambda: {"af": 0, "at": 0, "inf": 0, "int": 0})}
        for acc, r in gold_present.items():
            era = p2.era_of_year(r["fy"])
            fired = docs[acc]["forms"].get(fid, False)
            if r["state"] == "ACTIVE_YE":
                s["active_total"] += 1
                s["by_era"][era]["at"] += 1
                if fired:
                    s["active_fired"] += 1
                    s["by_era"][era]["af"] += 1
            elif r["state"] == "INACTIVE":
                s["inactive_total"] += 1
                s["by_era"][era]["int"] += 1
                if fired:
                    s["inactive_fired"] += 1
                    s["by_era"][era]["inf"] += 1
        s["by_era"] = {k: dict(v) for k, v in s["by_era"].items()}
        score[fid] = s

    def missed(tree: str) -> list:
        out = []
        for acc, r in sorted(gold_present.items()):
            if r["state"] == "ACTIVE_YE" and not docs[acc]["forms"][tree]:
                out.append({
                    "accession": acc, "cik": r["cik"], "fy": r["fy"],
                    "era": p2.era_of_year(r["fy"]), "corpus": docs[acc]["corpus"],
                    "forms_fired": [k for k, v in docs[acc]["forms"].items() if v],
                })
        return out

    residue_false = []
    for acc, r in sorted(gold_present.items()):
        if r["state"] == "INACTIVE" and docs[acc]["forms"]["T_tier2"]:
            residue_false.append({
                "accession": acc, "cik": r["cik"], "fy": r["fy"],
                "era": p2.era_of_year(r["fy"]), "corpus": docs[acc]["corpus"],
                "forms_fired": [k for k, v in docs[acc]["forms"].items() if v],
                "snips_part": docs[acc]["snips_part"],
            })

    out = {
        "n_docs": len(docs), "corpus_counts": corpus_counts,
        "register_cr_rows": len(register),
        "gold_present": len(gold_present), "gold_missing": gold_missing,
        "gold_states_present": dict(Counter(
            r["state_bucket"] for r in gold_present.values())),
        "population": pop, "score": score,
        "residue_missed_active_T_full": missed("T_full"),
        "residue_missed_active_T_p3": missed("T_p3"),
        "residue_false_inactive": residue_false,
        "per_doc_gold": {
            acc: {"state": r["state"], "fy": r["fy"], "cik": r["cik"],
                  "corpus": docs[acc]["corpus"],
                  "forms_fired": [k for k, v in docs[acc]["forms"].items() if v]}
            for acc, r in sorted(gold_present.items())
        },
    }
    with open(os.path.join(args.outdir, "cr-pass3-results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"docs {len(docs)} corpora {corpus_counts}")
    print(f"gold present {len(gold_present)} missing {len(gold_missing)} "
          f"states {out['gold_states_present']}")
    for fid in ALL_FORMS:
        s = score[fid]
        print(f"{fid}: pop {pop[fid]['docs']} | ACTIVE {s['active_fired']}/{s['active_total']}"
              f" | INACTIVE fired {s['inactive_fired']}/{s['inactive_total']}")
    print("missed ACTIVE (T_p3 silent):",
          [r["accession"] for r in out["residue_missed_active_T_p3"]])
    print("DONE")


if __name__ == "__main__":
    main()
