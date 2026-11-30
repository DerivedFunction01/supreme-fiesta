#!/usr/bin/env python3
"""Lane 10 pass 2 — BODY price of the termination combination (term.* v1).

Pass 1 priced the combination on register evidence strings; this pass
prices the same legs over held filing BODIES (regbodies.sqlite: the
adjudicated filings' own bodies, accession-keyed — the pass-3 probe's
population form, extended to the v1 legs), per era x class, against
the register's current heads.

Population: register filings (current heads of register/knowns.csv)
whose accession is held in the bodies store. 10-K bodies only in
effect: the store's cases are the adjudicated annual filings; no 10-Q
leg is scoped (coordinator scope line, 2026-11-29 — Campbell's
identification runs on the 10-K in year t, and EXITED_YE's two legs
are both readable in the annual filing). EXITED-truth cells the
combination misses are named in the output: a miss whose body carries
no closure or in-year surface at all is the no-10-K-trace specimen
shape, reported as a specimen, never built into a stratum.

Legs, per (filing, class), sentence scope over the linearized body
(SPEC SS2 linearization via nonuse_zero_probe.to_text, staged
alongside). A leg fires when a sentence carries the class's
instrument anchor AND the leg's vocabulary, except where stated:

  anchor       class instrument anchor present anywhere
  s1           anchor + in-year transaction surface (ACT verbs /
               in-year use phrases) in one sentence
  closure      anchor + closure vocabulary (expanded set, incl. the
               bare clos-/exercis- stems and safeguarded settl-) in
               one sentence
  closure_nb   closure with the bare clos-/exercis- stems REMOVED
               (the EFTS-buildable closure: seed account SS7)
  bare_only    closure fires, closure_nb does not, and every closure
               sentence for the class is a bare-stem sentence — the
               leaf-gap reach measure: filings whose only closure
               surface is a bare clos-/exercis- verb
  s3           comparative disappearance (pass-1 S3, body form)
  completion   eq only: completed/finalized + ASR-family anchor
  causation    ir only: debt-payoff sentence within 3 sentences of a
               closure/swap sentence (pass-1 pair, body form)
  none_anchor  none-outstanding phrase + class anchor in one
               sentence (the attestation surface; measured, never
               bolted onto the combination)
  dedesig_lang dedesignation language anywhere (reference only)
  aoci_lang    AOCI reclassification + closure language (reference)

Combination of record: (s1 AND closure) OR s3 OR completion OR
causation. Also priced: the combination with closure_nb in place of
closure (the EFTS-leaf-reachable form), so the leaf gap is priced,
not asserted.

Venue form: staged copies beside the script win over repo paths;
the bodies store is SHA-verified in run.sh. Run venue-side only
(caller derivative-user:lane-10).
"""
from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import zstandard
from nonuse_zero_probe import to_text

HERE = Path(__file__).resolve().parent
DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
KNOWNS = HERE / "knowns.csv" if (HERE / "knowns.csv").exists() else HERE.parent / "register" / "knowns.csv"
OUT = HERE / "term-pass2-data.json"

CLASSES = ["ir", "fx", "cp", "cr", "eq"]

ANCHOR = {
    "ir": re.compile(r"interest[- ]rate (swap|cap|floor|collar|swaption|contract|agreement|derivative)|"
                     r"rate swap|swap agreement|forward rate agreement|basis swap|cross[- ]currency (interest rate )?swap", re.I),
    "fx": re.compile(r"foreign (currency|exchange) (forward|future|option|swap|collar|contract|derivative)|"
                     r"currency (swap|forward|option|collar|derivative)|forward exchange contract|"
                     r"exchange rate (forward|option|swap)|cross[- ]currency swap|fx forward", re.I),
    "cp": re.compile(r"commodity (forward|future|option|swap|collar|derivative|contract)|futures contract|"
                     r"(natural gas|crude oil|heating oil|gasoline|corn|wheat|soybean|coffee|sugar|copper|aluminum|silver|gold) "
                     r"(future|forward|option|swap)s?\b", re.I),
    "cr": re.compile(r"credit default swap|credit derivative|credit protection|credit[- ]linked|"
                     r"protection (purchased|sold) (on|against)|cds\b", re.I),
    "eq": re.compile(r"equity (forward|swap|derivative|contract)|accelerated share repurchase|"
                     r"share repurchase forward|forward stock purchase|forward purchase contract|"
                     r"total return swap|equity option contract", re.I),
}

ACT = re.compile(r"enter(ed|s|ing)? into|execut(ed|es|ing)|purchas(ed|es|ing)|sold|bought|"
                 r"during (the|fiscal|the year)|in (19|20)\d\d|transactions? (were|during)|"
                 r"(gain|loss)(es)? (were )?(recogn|realiz)|realiz(ed|ing) .{0,30}(gain|loss)|"
                 r"held during|outstanding at times|used .{0,30}(during|through)", re.I)

CLOSURE_FULL = re.compile(
    r"\b(settl(ed|es|ing|ement)|terminat(ed|es|ing|ion)|matur(ed|es|ing|ity)|expir(ed|es|ing|ation|y)|"
    r"cancel(ed|led|ling|lation)|discontinu(ed|es|ing|ation|ance)|unwound|unwind|wound up|"
    r"clos(ed|es|ing|ure)|exercis(ed|es|ing)|complet(ed|es|ing)|finali[sz](ed|es|ing)|"
    r"laps(ed|es|ing)|ceas(ed|es|ing)|redeem(ed|ing)|redemption|liquidat(ed|es|ing|ion)|"
    r"extinguish(ed|ment)|novat(ed|es|ing|ion))\b", re.I)
BARE_STEM = re.compile(r"\b(clos(ed|es|ing|ure)|exercis(ed|es|ing))\b", re.I)
CLOSURE_NB = re.compile(
    r"\b(settl(ed|es|ing|ement)|terminat(ed|es|ing|ion)|matur(ed|es|ing|ity)|expir(ed|es|ing|ation|y)|"
    r"cancel(ed|led|ling|lation)|discontinu(ed|es|ing|ation|ance)|unwound|unwind|wound up|"
    r"complet(ed|es|ing)|finali[sz](ed|es|ing)|"
    r"laps(ed|es|ing)|ceas(ed|es|ing)|redeem(ed|ing)|redemption|liquidat(ed|es|ing|ion)|"
    r"extinguish(ed|ment)|novat(ed|es|ing|ion))\b", re.I)

S3 = re.compile(r"at (december|september|june|march|february|january) \d+,? (19|20)\d\d .{0,80}"
                r"(versus|vs\.?|against|compared).{0,60}(\$|amount|asset)|\$--|\$—|"
                r"zero at .{0,40}(versus|against|a year earlier)|"
                r"none .{0,30}at (december|september|june) \d+.{0,40}(19|20)\d\d (and|vs)", re.I)
COMPLETION = re.compile(r"(completed|finali[sz]ed|settled) .{0,60}"
                        r"(accelerated share repurchase|share repurchase|forward (stock )?purchase)|\bASR\b", re.I)
PAYOFF = re.compile(r"paid (down|off|in full)|repaid|payoff|retired the (debt|notes|borrowings)", re.I)
NONE_ANCHOR = re.compile(r"\b(no|none|not|did not|had no|no unsettled)\b.{0,50}"
                         r"(outstanding|in place|unsettled|held)\b|"
                         r"(no|none) .{0,40}(were |was )?(outstanding|in effect)", re.I)
DEDESIG = re.compile(r"dedesignat|de-designat|discontinu.{0,40}(hedge accounting|designation)", re.I)
AOCI_LANG = re.compile(r"reclassif.{0,80}(clos|discontinu|settl)|amorti[sz].{0,80}(terminat|discontinu)", re.I)


def era_of(fy: int) -> str:
    if fy < 2001:
        return "pre133"
    if fy <= 2008:
        return "f133"
    if fy <= 2012:
        return "f161"
    if fy <= 2018:
        return "offsetting"
    return "asu2017"


def main() -> int:
    heads: dict[tuple[str, int, str], dict] = {}
    for row in csv.DictReader(open(KNOWNS)):
        heads[(row["cik"], int(row["fiscal_year"]), row["risk_class"])] = row

    db = sqlite3.connect(DB)
    blobs = {sha: zstandard.ZstdDecompressor().decompress(c, max_output_size=64 * 1024 * 1024)
             for sha, c in db.execute("select body_sha256, compressed_body from body_blobs")}
    cases = {acc: (cik, int(fy), sha) for acc, cik, fy, _rd, sha in
             db.execute("select accession, cik, fiscal_year, report_date, body_sha256 from cases")}

    # register cells whose filing body is held
    cells = []
    for (cik, fy, cl), row in sorted(heads.items()):
        acc = row["accession"]
        if acc in cases:
            cells.append((cik, fy, cl, row["state"], acc))

    per_cell = []
    for cik, fy, cl, state, acc in cells:
        _c, _f, sha = cases[acc]
        text = to_text(blobs[sha]).replace("\n", " ")
        sents = [s for s in re.split(r"(?<=[\.\;])\s+", text) if 15 <= len(s) <= 900]
        anchor_sents = [s for s in sents if ANCHOR[cl].search(s)]
        legs = {
            "anchor": bool(anchor_sents),
            "s1": any(ACT.search(s) for s in anchor_sents),
            "closure": any(CLOSURE_FULL.search(s) for s in anchor_sents),
            "closure_nb": any(CLOSURE_NB.search(s) for s in anchor_sents),
            "bare_only": False,
            "s3": bool(S3.search(text)),
            "completion": bool(COMPLETION.search(text)) if cl == "eq" else False,
            "causation": False,
            "none_anchor": any(NONE_ANCHOR.search(s) for s in anchor_sents),
            "dedesig_lang": bool(DEDESIG.search(text)),
            "aoci_lang": bool(AOCI_LANG.search(text)),
        }
        if legs["closure"] and not legs["closure_nb"]:
            # every closure sentence for this class is a bare-stem sentence
            bare_sents = [s for s in anchor_sents if CLOSURE_FULL.search(s)]
            legs["bare_only"] = all(BARE_STEM.search(s) and not CLOSURE_NB.search(s) for s in bare_sents)
        if cl == "ir":
            idx = [i for i, s in enumerate(sents) if PAYOFF.search(s)]
            clos_idx = [i for i, s in enumerate(sents) if CLOSURE_FULL.search(s) or ANCHOR["ir"].search(s)]
            legs["causation"] = any(abs(i - j) <= 3 for i in idx for j in clos_idx) and bool(idx)
        legs["combination"] = bool((legs["s1"] and legs["closure"]) or legs["s3"]
                                   or legs["completion"] or legs["causation"])
        legs["combination_nb"] = bool((legs["s1"] and legs["closure_nb"]) or legs["s3"]
                                      or legs["completion"] or legs["causation"])
        per_cell.append({"cik": cik, "fiscal_year": fy, "class": cl, "state": state,
                         "era": era_of(fy), "accession": acc, **legs})

    def agg(rows):
        out = {}
        for state in ["EXITED_YE", "ACTIVE_YE", "INACTIVE", "UNRESOLVED"]:
            sub = [r for r in rows if r["state"] == state]
            if not sub:
                continue
            out[state] = {"n": len(sub),
                          "combination": sum(r["combination"] for r in sub),
                          "combination_nb": sum(r["combination_nb"] for r in sub),
                          "closure": sum(r["closure"] for r in sub),
                          "closure_nb": sum(r["closure_nb"] for r in sub),
                          "bare_only": sum(r["bare_only"] for r in sub),
                          "s1": sum(r["s1"] for r in sub),
                          "s3": sum(r["s3"] for r in sub),
                          "none_anchor": sum(r["none_anchor"] for r in sub),
                          "anchor": sum(r["anchor"] for r in sub)}
        return out

    summary = {"population": {"register_heads": len(heads), "cells_with_held_body": len(per_cell),
                              "filings_with_held_body": len({r["accession"] for r in per_cell})},
               "overall": agg(per_cell),
               "by_era_class": {}}
    for era in ["pre133", "f133", "f161", "offsetting", "asu2017"]:
        for cl in CLASSES:
            sub = [r for r in per_cell if r["era"] == era and r["class"] == cl]
            if sub:
                summary["by_era_class"][f"{era}/{cl}"] = agg(sub)
    summary["exited_misses"] = [
        {k: r[k] for k in ("cik", "fiscal_year", "class", "era", "accession",
                           "anchor", "s1", "closure", "s3", "none_anchor")}
        for r in per_cell if r["state"] == "EXITED_YE" and not r["combination"]]
    summary["exited_bare_only"] = [
        {k: r[k] for k in ("cik", "fiscal_year", "class", "era", "accession")}
        for r in per_cell if r["state"] == "EXITED_YE" and r["bare_only"]]
    summary["active_fires"] = [
        {k: r[k] for k in ("cik", "fiscal_year", "class", "era", "accession")}
        for r in per_cell if r["state"] == "ACTIVE_YE" and r["combination"]]
    json.dump({"summary": summary, "per_cell": per_cell}, open(OUT, "w"), indent=1)
    print(json.dumps(summary["population"], indent=1))
    print(json.dumps(summary["overall"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
