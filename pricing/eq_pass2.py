#!/usr/bin/env python3
"""Lane 15 (EQ cascade) pass 2: price the EQ growth queue — the 8 seed
families acct-cik's eq_regex carries that the programme's eq leaves do
not (harvest/acct-cik-growth-queue.csv) — per (term x class x era),
each with its register disposition, plus a re-price of pass 1's kept
contract forms and the equity-comp context component, against the
enlarged register (register/knowns.csv EQ rows at run time).

VENUE FORM: runs only as a venue-run local job (MSI first). No local
execution — pricing compute on the Muse VM is a venue-rule stop.

Corpora (each a fixture-store sqlite: cases + body_blobs, zstd bodies):
  main1000  the 1,000 renderer 10-K fixtures (population pricing)
  seg1..3   lane 13's gold-stream segment stores (gold bodies)
  regbodies lane 06's pass-3 register-bodies store (gold bodies)
  pre2001   lane 02's pre-2001 capture store (gold bodies, pre-133 era)
Documents are deduped by accession across corpora (first corpus wins,
in the order given on the command line).

Gold scoring joins register/knowns.csv EQ rows by accession; era for
gold scoring is the register fiscal year, era for population counts is
the case report year. A gold row's eq.issuer flag is read from its
features JSON (the key's presence under the eq class payload).
"""
from __future__ import annotations

import argparse
import csv as csv_mod
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from multiprocessing import Pool

import zstandard

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from families.battery import load_phrase_extract  # noqa: E402


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(raw: bytes) -> str:
    parser = TextExtractor()
    parser.feed(raw.decode("utf-8", errors="replace"))
    return " ".join("".join(parser.parts).split())


TOKEN_RE = re.compile(r"[a-z][a-z'\-]*|\d[\d,\.]*")


def tokens_of(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def find_seq(tokens, seq):
    if len(seq) == 1:
        return [i for i, t in enumerate(tokens) if t == seq[0]]
    out, n = [], len(seq)
    for i in range(len(tokens) - n + 1):
        if tuple(tokens[i:i + n]) == seq:
            out.append(i)
    return out


def near_hit(tokens, a_alts, b_alts, width) -> bool:
    pa = sorted(p for alt in a_alts for p in find_seq(tokens, alt))
    if not pa:
        return False
    pb = sorted(p for alt in b_alts for p in find_seq(tokens, alt))
    if not pb:
        return False
    j = 0
    for x in pa:
        while j < len(pb) and pb[j] < x - width:
            j += 1
        if j < len(pb) and pb[j] <= x + width:
            return True
    return False


# ---------------------------------------------------------------------------
# Forms. kind: queue (a growth-queue family member) | keep (pass-1 kept
# contract form, re-priced) | context (priced as context, never evidence)
# family: the growth-queue family the form prices (queue forms only).
# ---------------------------------------------------------------------------
FORMS: list[tuple[str, str, str, str]] = [
    # --- family 1: conversion option liability -> eq.issuer (R-B2/R-B7) ---
    ("conv_option_liab", "queue", "conv_option_liability",
     r"\bconversion options? liabilit\w*\b"),
    ("conv_option_any", "queue", "conv_option_liability",
     r"\bconversion options?\b"),
    # --- family 2: bifurcated conversion forms -> R-B7 (bifurcation is the gate) ---
    ("bifurcated_conv_option", "queue", "bifurcated_conversion",
     r"\bbifurcated conversion options?\b"),
    ("bifurcated_conv_deriv", "queue", "bifurcated_conversion",
     r"\bbifurcat\w+[^.]{0,60}?\bconversion\b|\bconversion\b[^.]{0,60}?\bbifurcat\w+\b"),
    ("embedded_conv", "queue", "bifurcated_conversion",
     r"\bembedded conversion (?:options?|features?|derivatives?)\b"),
    ("no_bifurcation", "queue", "bifurcated_conversion",
     r"\b(?:no|not|none of the)[^.]{0,80}?\bbifurcat\w+\b|\bbifurcat\w+[^.]{0,40}?\bnot required\b"),
    # --- family 3: call/put warrant instruments -> eq.issuer unless held (R-D6) ---
    ("call_warrant", "queue", "call_put_warrants", r"\bcall warrants?\b"),
    ("put_warrant", "queue", "call_put_warrants", r"\bput warrants?\b"),
    # --- family 4: call spreads -> eq contract ---
    ("call_spread", "queue", "call_spreads", r"\bcall spreads?\b"),
    # --- family 5: capped calls -> eq contract (convertible-hedge complex) ---
    ("capped_call", "queue", "capped_calls", r"\bcapped calls?\b"),
    # --- family 6: accelerated share repurchases -> eq contract (R-B10) ---
    ("asr", "queue", "asr", r"\baccelerated share repurchases?\b"),
    ("asr_completed", "queue", "asr",
     r"\b(?:completed|finali[sz]ed|settled|concluded|terminated)\b[^.]{0,80}?\baccelerated share repurchases?\b"
     r"|\baccelerated share repurchases?\b[^.]{0,80}?\b(?:completed|finali[sz]ed|settled|concluded|terminated)\b"),
    # --- family 7: margin loans -> priced as candidate; hypothesis: borrowing context ---
    ("margin_loan", "queue", "margin_loans", r"\bmargin loans?\b"),
    # --- family 8: market-index forms -> context unless instrument combination (R-B12) ---
    ("index_bare", "queue", "market_index",
     r"\b(?:s&p\s*(?:500|400|600|1500)|nasdaq(?:[ -]?100| composite)?|russell\s*\d+|dow jones|msci\s+\w+|ftse\s*\d+|nikkei|hang seng|stock index|market index|equity index)\b"),
    ("index_instrument", "queue", "market_index",
     r"\b(?:s&p\s*(?:500|400|600|1500)|nasdaq(?:[ -]?100)?|russell\s*\d+|dow jones|msci|ftse|nikkei|hang seng|stock index|market index|equity index)(?:\s+\w+){0,2}?\s+(?:options?|futures|swaps?|forwards?)\b"
     r"|\bindex (?:options?|futures|swaps?)\b"),
    # --- pass-1 kept contract forms, re-priced per era on the enlarged register ---
    ("trs", "keep", "", r"\btotal[ -]return swaps?\b"),
    ("equity_swap", "keep", "", r"\bequity swaps?\b"),
    ("equity_derivative", "keep", "", r"\bequity derivatives?\b"),
    ("fwd_own_shares", "keep", "",
     r"\b(?:forward|prepaid forward)(?:\s+\w+){0,3}?\s+(?:contracts?|agreements?|transactions?)?\s*(?:on|for|to purchase)\s+(?:our\s+|the\s+)?(?:own\s+)?(?:common\s+)?(?:stock|shares)\b"
     r"|\bforward (?:contracts?|sale|purchase) of (?:our\s+)?(?:common\s+)?(?:stock|shares)\b"
     r"|\bprepaid forward\b"),
    ("conv_hedge", "keep", "",
     r"\bconvertible (?:notes?|debt|securities) hedge\b|\bnote hedge transactions?\b|\bconvertible hedge transactions?\b"),
    ("variance_vol_swap", "keep", "", r"\b(?:variance|volatility) swaps?\b"),
    ("equity_hedge", "keep", "", r"\bequity hedg\w+\b"),
    ("equity_contract", "keep", "", r"\bequity contracts?\b"),
    ("own_share_derivative", "keep", "",
     r"\bderivatives?\s+(?:on|based on|linked to|referencing)\s+(?:our\s+|its\s+|the company'?s\s+)?(?:own\s+)?(?:common stock|shares|equity)\b"),
    ("purchased_options_stock", "keep", "",
     r"\bpurchased (?:put|call) options?\b|\bput options? (?:on|in) (?:our\s+)?(?:common\s+)?stock\b"),
    # --- equity-comp context component (context, never evidence) ---
    ("share_based_comp", "context", "", r"\b(?:share|stock)[ -]based compensation\b"),
    ("stock_option_bare", "context", "", r"\bstock options?\b"),
    ("black_scholes", "context", "", r"\bblack[ -]scholes\w*\b"),
]

NEAR_PAIRS: list[tuple[str, str, tuple, tuple, int]] = [
    # (id, family, a_alts, b_alts, width)
    ("margin_loan_near_deriv", "margin_loans",
     (("margin", "loan"), ("margin", "loans")),
     (("derivative",), ("derivatives",), ("hedge",), ("hedges",), ("hedging",)), 20),
    ("warrant_near_held", "call_put_warrants",
     (("warrant",), ("warrants",)),
     (("held",), ("asset",), ("assets",), ("investment",), ("investments",)), 20),
    ("index_near_deriv", "market_index",
     (("index",),),
     (("derivative",), ("derivatives",), ("hedge",), ("hedges",), ("hedging",)), 20),
    ("asr_near_outstanding", "asr",
     (("accelerated", "share", "repurchase"), ("accelerated", "share", "repurchases")),
     (("outstanding",), ("unsettled",)), 20),
]


def era_of_year(y: int) -> str:
    if y < 2001:
        return "pre-2001"
    if y <= 2008:
        return "FAS 133"
    if y <= 2012:
        return "FAS 161"
    if y <= 2018:
        return "offsetting"
    return "ASU 2017-12"


ERAS = ["pre-2001", "FAS 133", "FAS 161", "offsetting", "ASU 2017-12", "unknown"]


_PATTERNS: dict = {}
_COMP_RE = None


def _init_worker(comp_terms) -> None:
    """Pool initializer (SPEC S7 standing form, cp family pattern):
    patterns compiled once per worker at load — the FORMS dict plus the
    combined comp composite — never per body."""
    global _PATTERNS, _COMP_RE
    _PATTERNS = {fid: re.compile(rx, re.IGNORECASE) for fid, _, _, rx in FORMS}
    _COMP_RE = re.compile("|".join(f"(?:{t})" for t in comp_terms), re.IGNORECASE)


def _fire_body(item):
    """Fire every form over one body; returns (accession, era_pop, fired).
    Semantics identical to the former serial loop: all FORMS patterns,
    the comp composite, then the NEAR pairs over the token stream (the
    serial loop's NEAR guard tested NEAR_PAIRS against itself and was
    always true, so the token pass ran unconditionally — it still does)."""
    acc, era_pop, text = item
    fired = set()
    for fid, pat in _PATTERNS.items():
        if pat.search(text):
            fired.add(fid)
    if _COMP_RE.search(text):
        fired.add("comp_composite")
    tokens = tokens_of(text)
    for nid, fam, a, b, w in NEAR_PAIRS:
        if near_hit(tokens, a, b, w):
            fired.add(nid)
    return acc, era_pop, fired


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", action="append", required=True,
                    help="label=path sqlite store; repeatable")
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--battery", required=True)
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1,
                    help="process pool size for the firing pass; 1 = serial")
    args = ap.parse_args()

    battery = load_phrase_extract(args.battery).data
    comp_terms = [e["term"] for e in battery["named_lists"]["EQUITY_COMP_KEYWORDS"]]

    patterns = {fid: rx for fid, _, _, rx in FORMS}
    kinds = {fid: kind for fid, kind, _, _ in FORMS}
    families = {fid: fam for fid, _, fam, _ in FORMS}
    for nid, fam, *_ in NEAR_PAIRS:
        kinds[nid] = "queue"
        families[nid] = fam
    kinds["comp_composite"] = "context"
    families["comp_composite"] = ""
    all_ids = list(patterns) + [n for n, *_ in NEAR_PAIRS] + ["comp_composite"]

    # register EQ gold by accession (current row per key: last wins)
    gold: dict[str, dict] = {}
    with open(args.knowns) as f:
        for row in csv_mod.DictReader(f):
            if row["risk_class"] == "eq":
                gold[row["accession"]] = row

    def gold_view(acc):
        r = gold[acc]
        try:
            feats = json.loads(r["features"] or "{}")
        except Exception:
            feats = {}
        eq_payload = feats.get("eq", {}) if isinstance(feats, dict) else {}
        return {
            "cik": r["cik"], "fy": int(r["fiscal_year"]),
            "era": era_of_year(int(r["fiscal_year"])),
            "state": r["state"].split(" - ")[0].split(" ")[0] if r["state"].startswith("UNRESOLVED") else r["state"],
            "unresolved": r["state"].startswith("UNRESOLVED"),
            "issuer": isinstance(eq_payload, dict) and "issuer" in eq_payload,
        }

    docs: dict[str, dict] = {}  # accession -> {era_pop, text}
    corpus_of: dict[str, str] = {}
    dctx = zstandard.ZstdDecompressor()
    for spec in args.db:
        label, path = spec.split("=", 1)
        con = sqlite3.connect(path)
        con.row_factory = sqlite3.Row
        blobs = {}
        for sha, comp in con.execute("SELECT body_sha256, compressed_body FROM body_blobs"):
            blobs[sha] = dctx.decompress(comp, max_output_size=64 * 1024 * 1024)
        n_new = 0
        for case in con.execute("SELECT accession, report_date, body_sha256 FROM cases"):
            acc = case["accession"]
            if acc in docs:
                continue
            rd = case["report_date"]
            era_pop = era_of_year(int(rd[:4])) if rd else "unknown"
            docs[acc] = {"era_pop": era_pop,
                         "text": html_to_text(blobs[case["body_sha256"]])}
            corpus_of[acc] = label
            n_new += 1
        print(f"corpus {label}: +{n_new} new docs (total {len(docs)})", file=sys.stderr)
        con.close()

    pop_era = Counter(d["era_pop"] for d in docs.values())
    gold_present = {acc: gold_view(acc) for acc in gold if acc in docs}
    gold_missing = sorted(set(gold) - set(docs))
    print(f"docs={len(docs)} gold EQ rows={len(gold)} gold present={len(gold_present)} "
          f"missing={len(gold_missing)}", file=sys.stderr)

    # per form: population hits by era; gold hits by (era, state); gold issuer hits
    pop_hits: dict[str, Counter] = {fid: Counter() for fid in all_ids}
    gold_hits: dict[str, Counter] = {fid: Counter() for fid in all_ids}
    gold_issuer_hits: dict[str, list] = {fid: [0, 0] for fid in all_ids}  # [fired, total issuer rows present]
    issuer_total = sum(1 for g in gold_present.values() if g["issuer"])
    for fid in all_ids:
        gold_issuer_hits[fid][1] = issuer_total
    gold_fires: dict[str, dict] = {fid: {} for fid in all_ids}

    # Firing pass: pooled over bodies (pool.map preserves docs order, so
    # consolidation below — and therefore the results file — is identical
    # to the serial form; --workers 1 runs the same worker in-process).
    items = [(acc, d["era_pop"], d["text"]) for acc, d in docs.items()]
    if args.workers and args.workers > 1:
        with Pool(processes=args.workers, initializer=_init_worker,
                  initargs=(comp_terms,)) as pool:
            fired_results = pool.map(_fire_body, items)
    else:
        _init_worker(comp_terms)
        fired_results = [_fire_body(it) for it in items]
    print(f"fired {len(fired_results)} docs (workers={args.workers})", file=sys.stderr)

    for acc, era_pop, fired in fired_results:
        for fid in fired:
            pop_hits[fid][era_pop] += 1
        g = gold_present.get(acc)
        if g is not None:
            for fid in all_ids:
                gold_fires[fid][acc] = fid in fired
            for fid in fired:
                gold_hits[fid][(g["era"], g["state"])] += 1
                if g["issuer"]:
                    gold_issuer_hits[fid][0] += 1

    gold_by_era_state = Counter((g["era"], g["state"]) for g in gold_present.values())

    results = {}
    for fid in all_ids:
        gh = {f"{e}|{s}": c for (e, s), c in sorted(gold_hits[fid].items())}
        results[fid] = {
            "kind": kinds[fid],
            "family": families.get(fid, ""),
            "pop_hits": dict(pop_hits[fid]),
            "pop_hits_total": sum(pop_hits[fid].values()),
            "gold_hits": gh,
            "gold_issuer_fired": gold_issuer_hits[fid][0],
            "gold_issuer_total": gold_issuer_hits[fid][1],
            "gold_fired_accessions": sorted(a for a, v in gold_fires[fid].items() if v),
        }

    out = {
        "n_docs": len(docs),
        "corpus_of_counts": dict(Counter(corpus_of.values())),
        "pop_era": dict(pop_era),
        "gold_rows": len(gold),
        "gold_present": len(gold_present),
        "gold_missing_accessions": gold_missing,
        "gold_by_era_state": {f"{e}|{s}": c for (e, s), c in sorted(gold_by_era_state.items())},
        "gold_issuer_rows_present": issuer_total,
        "forms": results,
    }
    os.makedirs(args.outdir, exist_ok=True)
    with open(f"{args.outdir}/eq-pass2-results.json", "w") as f:
        json.dump(out, f, indent=1)
    for fid in all_ids:
        r = results[fid]
        act = sum(c for (e, s), c in gold_hits[fid].items() if s == "ACTIVE_YE")
        ina = sum(c for (e, s), c in gold_hits[fid].items() if s == "INACTIVE")
        exi = sum(c for (e, s), c in gold_hits[fid].items() if s == "EXITED_YE")
        print(f"{fid:26s} {r['kind']:7s} pop={r['pop_hits_total']:4d} "
              f"goldACTIVE={act} goldINACTIVE={ina} goldEXITED={exi} issuer={r['gold_issuer_fired']}/{r['gold_issuer_total']}")
    print("RESULTS_JSON=" + json.dumps(out, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
