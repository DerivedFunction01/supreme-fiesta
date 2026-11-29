#!/usr/bin/env python3
"""Lane 14 (CR cascade) pass 2: pass-1 tree re-priced against the enlarged
register (243 CR rows: 13 ACTIVE_YE / 219 INACTIVE / 11 UNRESOLVED at the
2026-11-29 snapshot), with the participation-protection family priced as
its own stratum.

VENUE FORM: runs only as a venue job, placed on a light or idle peer
under the lane's placement rule (no single home venue; waves spread
across the fleet, transport by branch-on-origin via the transport
remote). No local execution — pricing compute on the Muse VM is a
venue-rule stop.

FIRING FORM (SPEC §7 standing form, cured 2026-11-29): the per-body
firing runs on a process pool over bodies (the cp family's Pool form:
module-level worker, pool.map over collected items, serial aggregation
after), with every pattern compiled once at load. Per body, firing is
consolidated to a single combined pass where the form allows: the
boolean-only leaves fire through one alternation with named groups
(no two of them can match at the same position, and no one's match
can be consumed inside another's span, so the pass is exact). The
NEAR-feeding leaves fire per-leaf over a word-start array computed
once per body — their inside-span token matches (swap_token inside
"credit default swaps", participation_token inside "swap
participations") are load-bearing for the NEAR windows, and a
consuming alternation scan would drop exactly those. Proof burden:
identical output on the pass-2 basis (678 docs, 222 gold accessions)
against the serial path's results, demonstrated on the venue before
this path became the path.

Corpora (each a fixture-store sqlite: cases + body_blobs, zstd bodies):
  main1000  the 1,000 renderer 10-K fixtures (population pricing)
  seg1..3   lane 13's gold-stream segment stores (gold bodies)
  pre2001   lane 02's pre-2001 capture store (gold bodies, pre-133 era)
Documents are deduped by accession across corpora (first corpus wins).

For every document: prose/table split by <table> segmentation (the pass-1
form), then doc-level boolean forms — literal PHRASE leaves and word-NEAR
conjunctions (the QUERY-TREE-PLAN tree forms) — evaluated over the full
linearized text, with table-segment presence recorded separately for the
table-transfer read. Gold scoring joins register/knowns.csv CR rows by
accession; era for gold scoring is the register fiscal year, era for
population counts is the case report year.
"""
from __future__ import annotations

import argparse
import bisect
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


def html_to_text(raw_html: str) -> str:
    parser = TextExtractor()
    try:
        parser.feed(raw_html)
    except Exception:
        pass
    return " ".join("".join(parser.parts).split())


TABLE_RE = re.compile(r"<table\b.*?</table\s*>", re.IGNORECASE | re.DOTALL)


def split_table_prose(raw: bytes) -> tuple[str, str]:
    text = raw.decode("utf-8", errors="replace")
    tables = TABLE_RE.findall(text)
    remainder = TABLE_RE.sub(" ", text)
    table_text = html_to_text(" ".join(tables)) if tables else ""
    prose_text = html_to_text(remainder)
    return prose_text, table_text


def era_of_year(y: int | None) -> str:
    if y is None:
        return "unknown"
    if y <= 2000:
        return "pre133"
    if y <= 2008:
        return "fas133"
    if y <= 2012:
        return "fas161"
    if y <= 2018:
        return "offsetting"
    return "asu2017"


CI = re.IGNORECASE

# --- literal leaves: id -> regex -------------------------------------------
LEAVES: dict[str, re.Pattern] = {
    "cds_phrase": re.compile(r"credit[-\s]default\s+swaps?", CI),
    "credit_default_bare": re.compile(r"credit[-\s]default\b", CI),
    "credit_derivatives": re.compile(r"credit[-\s]derivatives?", CI),
    "credit_linked_note": re.compile(
        r"credit[-\s]linked\s+(?:notes?|bonds?|debentures?|securities|debt|loans?|borrowings?|senior\s+notes?)", CI),
    "basket_default": re.compile(r"basket[-\s]default", CI),
    "first_to_default": re.compile(r"first[-\s]to[-\s]default", CI),
    "cdx": re.compile(r"\bCDX\b"),
    "cmbx": re.compile(r"\bCMBX\b"),
    "itraxx": re.compile(r"iTraxx", CI),
    "reference_entity": re.compile(r"reference\s+(?:entity|entities|obligation|obligations)", CI),
    "protection_role": re.compile(r"protection\s+(?:buyer|seller|sold|bought)", CI),
    "credit_protection": re.compile(r"credit[-\s]protection", CI),
    "credit_event": re.compile(r"credit\s+events?", CI),
    "credit_index": re.compile(r"credit\s+(?:index|indices)", CI),
    "total_return_swap": re.compile(r"total[-\s]return\s+swaps?", CI),
    "cds_acronym": re.compile(r"\bCDS\b"),
    # participation family leaves
    "rpa_phrase": re.compile(r"risk\s+participation\s+agreements?", CI),
    "swap_participation": re.compile(r"swap\s+participations?", CI),
    "swap_guarantee": re.compile(r"swap\s+guarantees?", CI),
    "participation_token": re.compile(r"\bparticipations?\b", CI),
    "guarantee_token": re.compile(r"\bguarantees?\b", CI),
    "recourse_token": re.compile(r"\brecourse\b", CI),
    # anchors (also leaves for counting)
    "notional_token": re.compile(r"\bnotional\b", CI),
    "fairvalue_phrase": re.compile(r"fair\s+value", CI),
    "outstanding_token": re.compile(r"\boutstanding\b", CI),
    "credit_risk_phrase": re.compile(r"credit\s+risk", CI),
}

# --- NEAR forms: id -> (leaf_a, leaf_b, width in words) ---------------------
NEARS: dict[str, tuple[str, str, int]] = {
    "cds_notional_w20": ("cds_phrase", "notional_token", 20),
    "cds_fairvalue_w20": ("cds_phrase", "fairvalue_phrase", 20),
    "cds_outstanding_w20": ("cds_phrase", "outstanding_token", 20),
    "cmbx_protection_w20": ("cmbx", "credit_protection", 20),
    "cmbx_protectionrole_w20": ("cmbx", "protection_role", 20),
    "rpa_creditprot_w30": ("rpa_phrase", "credit_protection", 30),
    "rpa_creditrisk_w30": ("rpa_phrase", "credit_risk_phrase", 30),
    "rpa_swap_w30": ("rpa_phrase", "cds_phrase", 30),  # placeholder, replaced below
    "rpa_notional_w30": ("rpa_phrase", "notional_token", 30),
    "partic_creditprot_w30": ("participation_token", "credit_protection", 30),
    "partic_creditrisk_w30": ("participation_token", "credit_risk_phrase", 30),
    "guarantee_recourse_w20": ("guarantee_token", "recourse_token", 20),
}
# rpa NEAR swap token needs its own leaf
LEAVES["swap_token"] = re.compile(r"\bswaps?\b", CI)
NEARS["rpa_swap_w30"] = ("rpa_phrase", "swap_token", 30)
NEARS["partic_swap_w30"] = ("participation_token", "swap_token", 30)

# --- firing partition (SPEC §7 single-pass form) -----------------------------
# Leaves whose positions feed a NEAR form fire per-leaf: their matches can
# sit inside another leaf's span (swap_token inside cds_phrase and the
# swap_participation / swap_guarantee phrases; participation_token inside
# swap_participation; guarantee_token inside swap_guarantee), and a
# consuming combined scan would drop those positions and move the NEARs.
NEAR_LEAVES = {a for a, _, _ in NEARS.values()} | {b for _, b, _ in NEARS.values()}
# The remaining leaves are boolean-only. No two can match at the same
# position (their continuations differ) and none's match can be consumed
# inside another's span, so one alternation pass prices them exactly.
BOOL_LEAVES = [lid for lid in LEAVES if lid not in NEAR_LEAVES]


def _alt_branch(lid: str) -> str:
    rx = LEAVES[lid]
    if rx.flags & re.IGNORECASE:
        return f"(?P<{lid}>(?i:{rx.pattern}))"
    return f"(?P<{lid}>{rx.pattern})"


BOOL_ALT = re.compile("|".join(_alt_branch(lid) for lid in BOOL_LEAVES))

WORD_RE = re.compile(r"\S+")


def word_positions(starts: list[int], rx: re.Pattern, text: str) -> list[int]:
    """Word indices of every match of rx in text, over the body's
    once-computed word-start array (the serial path recomputed the
    array per leaf; the values are the same array's)."""
    if not starts:
        return []
    return [bisect.bisect_right(starts, m.start()) - 1
            for m in rx.finditer(text)]


def near(pos_a: list[int], pos_b: list[int], width: int) -> bool:
    if not pos_a or not pos_b:
        return False
    j = 0
    for a in pos_a:
        while j < len(pos_b) and pos_b[j] < a - width:
            j += 1
        if j < len(pos_b) and abs(pos_b[j] - a) <= width:
            return True
    return False


def snippets(text: str, rx: re.Pattern, cap: int = 2, width: int = 260) -> list[str]:
    out = []
    for m in rx.finditer(text):
        s = max(0, m.start() - width)
        e = min(len(text), m.end() + width)
        out.append(text[s:e])
        if len(out) >= cap:
            break
    return out


# --- tree nodes over form ids ------------------------------------------------
def tree_nodes(f: dict[str, bool]) -> dict[str, bool]:
    strict = f["cds_phrase"] or f["credit_linked_note"] or f["basket_default"] or f["first_to_default"]
    tier1 = (
        strict or f["credit_derivatives"] or f["cdx"] or f["itraxx"]
        or f["cmbx"] or f["reference_entity"]
    )
    anchor = f["cds_notional_w20"] or f["cds_fairvalue_w20"] or f["cds_outstanding_w20"]
    part_general = (
        f["rpa_phrase"] or f["swap_participation"] or f["swap_guarantee"]
        or f["partic_creditprot_w30"]
    )
    part_named = (
        f["rpa_creditprot_w30"] or f["rpa_creditrisk_w30"] or f["rpa_swap_w30"]
        or f["rpa_notional_w30"] or f["partic_creditprot_w30"]
        or f["partic_creditrisk_w30"] or f["guarantee_recourse_w20"]
    ) and part_general
    cmbx_anchor = f["cmbx_protection_w20"] or f["cmbx_protectionrole_w20"] or f["credit_protection"]
    tier2 = (tier1 and (anchor or f["cds_phrase"])) or (f["cmbx"] and cmbx_anchor) or part_named
    return {
        "T_strict": strict,
        "T_tier1": tier1,
        "T_anchor": anchor,
        "T_tier1_anchor": tier1 and anchor,
        "P_general": part_general,
        "P_named": part_named,
        "P_bare_partic_only": f["participation_token"] and not part_general,
        "T_tier2": tier2,
        "T_full": tier1 or part_general,
        "T_full_named": tier2 or tier1,
    }


ALL_FORMS = list(LEAVES) + list(NEARS) + [
    "T_strict", "T_tier1", "T_anchor", "T_tier1_anchor", "P_general", "P_named",
    "P_bare_partic_only", "T_tier2", "T_full", "T_full_named",
]


def work_one(item):
    """Pool worker (the cp family's form): one body in, its priced
    record out. Fires the boolean-only leaves in the single combined
    alternation pass and the NEAR-feeding leaves per-leaf over the
    once-computed word-start array; the forms dict is built in the
    serial path's key order so the output is byte-identical."""
    label, acc, report_date, blob = item
    raw = zstandard.ZstdDecompressor().decompress(
        blob, max_output_size=64 * 1024 * 1024)
    prose, table = split_table_prose(raw)
    full = prose + " " + table
    starts = [m.start() for m in WORD_RE.finditer(full)]
    bool_fired = dict.fromkeys(BOOL_LEAVES, False)
    for m in BOOL_ALT.finditer(full):
        bool_fired[m.lastgroup] = True
    forms: dict[str, bool] = {}
    pos_cache: dict[str, list[int]] = {}
    for lid, rx in LEAVES.items():
        if lid in NEAR_LEAVES:
            pos_cache[lid] = word_positions(starts, rx, full)
            forms[lid] = bool(pos_cache[lid])
        else:
            forms[lid] = bool_fired[lid]
    forms["cds_in_table"] = bool(LEAVES["cds_phrase"].search(table))
    for nid, (a, b, w) in NEARS.items():
        forms[nid] = near(pos_cache[a], pos_cache[b], w)
    forms.update(tree_nodes(forms))
    y = None
    if report_date:
        try:
            y = int(report_date[:4])
        except ValueError:
            y = None
    return acc, {
        "corpus": label, "era_pop": era_of_year(y),
        "report_year": y, "forms": forms,
        "snips_part": snippets(full, LEAVES["participation_token"], cap=1)
        if forms["participation_token"] else [],
    }

PARTICIPATION_ACCESSIONS = {
    "0001193125-11-045404": "Regions FY2010 (swap participations sold)",
    "0001140361-18-011238": "NBT FY2017 (risk participation agreements)",
    "0001504008-24-000006": "BankUnited FY2023 (risk participation agreements)",
    "0000037808-20-000004": "FNB FY2019 (risk participation agreements)",
    "0000946275-11-000115": "WSFS FY2010 (swap-guarantee recourse)",
}
ANNALY = {
    "0001628280-21-002510": "Annaly FY2020 (CMBX index CDS, ACTIVE_YE)",
    "0001628280-19-000598": "Annaly FY2018 (stated practice, INACTIVE R-B8)",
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

    # Collection phase (serial, in corpus order): dedupe by accession,
    # first corpus wins — the same population the serial path priced.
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

    # Firing phase: process pool over bodies (pool.map preserves the
    # collection order, so every downstream count is the serial path's).
    docs: dict[str, dict] = {}  # accession -> record
    with Pool() as pool:
        for acc, record in pool.map(work_one, items):
            docs[acc] = record

    # population counts per form
    pop: dict[str, dict] = {}
    for fid in ALL_FORMS + ["cds_in_table"]:
        c = {"docs": 0, "eras": Counter()}
        for d in docs.values():
            if d["forms"].get(fid):
                c["docs"] += 1
                c["eras"][d["era_pop"]] += 1
        pop[fid] = {"docs": c["docs"], "eras": dict(c["eras"])}

    # gold scoring
    gold_present = {acc: r for acc, r in register.items() if acc in docs}
    gold_missing = sorted(set(register) - set(docs))
    score: dict[str, dict] = {}
    for fid in ALL_FORMS:
        s = {"active_fired": 0, "active_total": 0, "inactive_fired": 0,
             "inactive_total": 0, "by_era": defaultdict(
                 lambda: {"af": 0, "at": 0, "inf": 0, "int": 0})}
        for acc, r in gold_present.items():
            era = era_of_year(r["fy"])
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

    # participation stratum: per-specimen form profile
    part_profile = {}
    for acc, name in PARTICIPATION_ACCESSIONS.items():
        if acc in docs:
            part_profile[acc] = {"name": name, "in_corpus": True,
                                 "corpus": docs[acc]["corpus"],
                                 "forms": {k: v for k, v in docs[acc]["forms"].items() if v}}
        else:
            part_profile[acc] = {"name": name, "in_corpus": False}
    annaly_profile = {}
    for acc, name in ANNALY.items():
        if acc in docs:
            annaly_profile[acc] = {"name": name, "in_corpus": True,
                                   "state": register.get(acc, {}).get("state"),
                                   "forms": {k: v for k, v in docs[acc]["forms"].items() if v}}
        else:
            annaly_profile[acc] = {"name": name, "in_corpus": False}

    # residue: ACTIVE missed by tier1+participation, INACTIVE fired by tier2
    residue_missed = []
    for acc, r in sorted(gold_present.items()):
        if r["state"] == "ACTIVE_YE" and not docs[acc]["forms"]["T_full"]:
            residue_missed.append({
                "accession": acc, "cik": r["cik"], "fy": r["fy"],
                "era": era_of_year(r["fy"]), "corpus": docs[acc]["corpus"],
                "forms_fired": [k for k, v in docs[acc]["forms"].items() if v],
            })
    residue_false = []
    for acc, r in sorted(gold_present.items()):
        if r["state"] == "INACTIVE" and docs[acc]["forms"]["T_tier2"]:
            residue_false.append({
                "accession": acc, "cik": r["cik"], "fy": r["fy"],
                "era": era_of_year(r["fy"]), "corpus": docs[acc]["corpus"],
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
        "participation_profile": part_profile, "annaly_profile": annaly_profile,
        "residue_missed_active": residue_missed,
        "residue_false_inactive": residue_false,
        "per_doc_gold": {
            acc: {"state": r["state"], "fy": r["fy"], "cik": r["cik"],
                  "corpus": docs[acc]["corpus"],
                  "forms_fired": [k for k, v in docs[acc]["forms"].items() if v]}
            for acc, r in sorted(gold_present.items())
        },
    }
    with open(os.path.join(args.outdir, "cr_pass2_results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"docs {len(docs)} corpora {corpus_counts}")
    print(f"gold present {len(gold_present)} missing {len(gold_missing)} "
          f"states {out['gold_states_present']}")
    for fid in ALL_FORMS:
        s = score[fid]
        print(f"{fid}: pop {pop[fid]['docs']} | ACTIVE {s['active_fired']}/{s['active_total']}"
              f" | INACTIVE fired {s['inactive_fired']}/{s['inactive_total']}")
    print("missed ACTIVE (T_full silent):", [r["accession"] for r in residue_missed])
    print("false INACTIVE (T_tier2 fired):", [r["accession"] for r in residue_false])
    print("DONE")


if __name__ == "__main__":
    main()
