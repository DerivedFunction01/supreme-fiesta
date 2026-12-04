#!/usr/bin/env python3
"""Lane 03 verb-family mining (owner addition 2026-11-28): verbs as a mined
anchor family, BY TENSE/ASPECT CLASS.

EFTS has no morphology, so tense lives in surface forms. For each verb
lemma occurrence this classifies the form by its auxiliary context:

  modal_base      modal (may/might/could/would/can/shall/should) + base form
                  -> the POT class
  future          will + form
  pluperfect      had + past form          (historical layering)
  present_perfect has/have + past form     (standard current-position form)
  past_passive    was/were/been + past form (were terminated)
  simple_past     bare past form           (entered into / terminated)
  present         present or bare base form, no auxiliary above
  gerund          -ing form, no auxiliary above

Outputs: (a) distance histograms instrument-occurrence -> nearest
(lemma x tense-class) occurrence, same bucket machinery as the anchor
run; (b) surface-form census per lemma (occurrences + documents per
surface token, plus the into-share for the enter family and copula forms
for the state verbs be+outstanding / be+designated); (c) register
association: for register filings carrying each (lemma, class), the split
of adjudicated states (filing-level profile, and per risk class for the
enter/designate/terminate families).

Venue execution only. Usage mirrors mine_full.py.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

from families.bootstrap import ensure_cwd_on_path  # noqa: E402
ensure_cwd_on_path()
from mine_full import (ANCHORS, INSTR_TOKEN2LEMMA, TextExtractor, era_of,
                       html_to_text, TOKEN_RE)  # noqa: E402
import zstandard  # noqa: E402

# lemma -> {surface token: form type}  form types: base, pres, past, gerund
LEMMAS = {
    "enter": {"enter": "base", "enters": "pres", "entered": "past", "entering": "gerund"},
    "designate": {"designate": "base", "designates": "pres", "designated": "past", "designating": "gerund"},
    "terminate": {"terminate": "base", "terminates": "pres", "terminated": "past", "terminating": "gerund"},
    "settle": {"settle": "base", "settles": "pres", "settled": "past", "settling": "gerund"},
    "mature": {"mature": "base", "matures": "pres", "matured": "past", "maturing": "gerund"},
    "expire": {"expire": "base", "expires": "pres", "expired": "past", "expiring": "gerund"},
    "unwind": {"unwind": "base", "unwinds": "pres", "unwound": "past", "unwinding": "gerund"},
    "hedge": {"hedge": "base", "hedges": "pres", "hedged": "past", "hedging": "gerund"},
    "offset": {"offset": "base", "offsets": "pres", "offsetting": "gerund"},
    "mitigate": {"mitigate": "base", "mitigates": "pres", "mitigated": "past", "mitigating": "gerund"},
    "manage": {"manage": "base", "manages": "pres", "managed": "past", "managing": "gerund"},
    "reduce": {"reduce": "base", "reduces": "pres", "reduced": "past", "reducing": "gerund"},
    "protect": {"protect": "base", "protects": "pres", "protected": "past", "protecting": "gerund"},
    "avoid": {"avoid": "base", "avoids": "pres", "avoided": "past", "avoiding": "gerund"},
    "limit": {"limit": "base", "limits": "pres", "limited": "past", "limiting": "gerund"},
    "use": {"use": "base", "uses": "pres", "used": "past", "using": "gerund"},
    "hold": {"hold": "base", "holds": "pres", "held": "past", "holding": "gerund"},
    "maintain": {"maintain": "base", "maintains": "pres", "maintained": "past", "maintaining": "gerund"},
    "purchase": {"purchase": "base", "purchases": "pres", "purchased": "past", "purchasing": "gerund"},
    "sell": {"sell": "base", "sells": "pres", "sold": "past", "selling": "gerund"},
}
TOKEN2LEMMA = {tok: (lem, ft) for lem, forms in LEMMAS.items() for tok, ft in forms.items()}

MODALS = {"may", "might", "could", "would", "can", "shall", "should", "must"}
PASSIVES = {"was", "were", "been", "be", "being"}
ERA_LEMMAS = {"enter", "designate", "terminate"}  # era splits only for these


def classify(toks: list[str], i: int, form: str) -> str:
    back = toks[max(0, i - 3):i]
    if form == "base" and any(t in MODALS for t in back):
        return "modal_base"
    if "will" in back:
        return "future"
    if "had" in back and form == "past":
        return "pluperfect"
    if any(t in ("has", "have") for t in back) and form == "past":
        return "present_perfect"
    if form == "past" and any(t in PASSIVES for t in back):
        return "past_passive"
    if form == "past":
        return "simple_past"
    if form == "gerund":
        return "gerund"
    return "present"


def nearest_dist(pos: int, plist: list[int]):
    if not plist:
        return None
    k = bisect.bisect_left(plist, pos)
    cand = [abs(pos - plist[j]) for j in (k - 1, k) if 0 <= j < len(plist)]
    return min(cand) if cand else None


_DCTX = None
DB_PATH = ""


def init_worker():
    global _DCTX
    _DCTX = zstandard.ZstdDecompressor()


def doc_work(job):
    (accession, filing_date, report_date, sha) = job
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                       (sha,)).fetchone()
    con.close()
    if blob is None:
        return {"accession": accession, "error": "blob missing"}
    raw = _DCTX.decompress(blob[0], max_output_size=256 * 1024 * 1024)
    text = html_to_text(raw)
    fy = int((report_date or filing_date or "0000")[:4] or 0)
    era = era_of(fy) if fy else "asu2017"
    toks = TOKEN_RE.findall(text.lower())
    res = {"accession": accession, "era": era, "dist": Counter(),
           "forms": Counter(), "classes_present": set(), "form_docs": set()}
    # verb occurrences by (lemma, class)
    occ = defaultdict(list)
    for i, t in enumerate(toks):
        if t in TOKEN2LEMMA:
            lem, form = TOKEN2LEMMA[t]
            cls = classify(toks, i, form)
            occ[(lem, cls)].append(i)
            res["forms"][(lem, t)] += 1
            res["form_docs"].add((lem, t))
            res["classes_present"].add((lem, cls))
            if lem == "enter":
                res["forms"][("enter_into" if i + 1 < len(toks) and toks[i + 1] == "into"
                              else "enter_no_into", t)] += 1
    # state-verb copula forms: (is|are|was|were) + (outstanding|designated)
    for i in range(len(toks) - 1):
        if toks[i] in ("is", "are", "was", "were") and toks[i + 1] in ("outstanding", "designated"):
            lem = "be_" + toks[i + 1]
            cls = "state_present" if toks[i] in ("is", "are") else "state_past"
            occ[(lem, cls)].append(i + 1)
            res["forms"][(lem, toks[i] + " " + toks[i + 1])] += 1
            res["form_docs"].add((lem, toks[i] + " " + toks[i + 1]))
            res["classes_present"].add((lem, cls))
    instr_pos = [(i, INSTR_TOKEN2LEMMA[t]) for i, t in enumerate(toks)
                 if t in INSTR_TOKEN2LEMMA]
    for (lem, cls), plist in occ.items():
        for i, ilem in instr_pos:
            d = nearest_dist(i, plist)
            if d is None:
                continue
            bucket = d if d <= 50 else (100 if d <= 100 else 999)
            res["dist"][("all", lem, cls, ilem, bucket)] += 1
            if lem in ERA_LEMMAS:
                res["dist"][("era:" + era, lem, cls, ilem, bucket)] += 1
    res["classes_present"] = sorted(res["classes_present"])
    res["form_docs"] = sorted(res["form_docs"])
    return res


def main() -> int:
    global DB_PATH
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()
    DB_PATH = args.db

    known = defaultdict(dict)
    with open(args.knowns) as fh:
        for row in csv.DictReader(fh):
            known[row["accession"]][row["risk_class"]] = row["state"]

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    jobs = [(c["accession"], c["filing_date"], c["report_date"], c["body_sha256"])
            for c in con.execute(
                "SELECT accession, filing_date, report_date, body_sha256 FROM cases "
                "ORDER BY filing_date, accession")]
    con.close()
    print(f"cases={len(jobs)}", flush=True)

    agg = {"docs": 0, "failures": [], "dist": Counter(), "forms_occ": Counter(),
           "forms_docs": Counter(),
           "reg_profile": Counter(),   # (lemma, class, profile)
           "reg_class": Counter()}     # (lemma, class, risk_class, state)
    with Pool(args.workers, initializer=init_worker) as pool:
        for idx, res in enumerate(pool.imap_unordered(doc_work, jobs, chunksize=4)):
            if idx % 200 == 0:
                print(f"progress {idx}/{len(jobs)}", flush=True)
            if "error" in res:
                agg["failures"].append(res)
                continue
            agg["docs"] += 1
            agg["dist"].update(res["dist"])
            agg["forms_occ"].update(res["forms"])
            for fd in res["form_docs"]:
                agg["forms_docs"][tuple(fd)] += 1
            reg = known.get(res["accession"], {})
            if reg:
                states = set(reg.values())
                if "ACTIVE_YE" in states:
                    profile = "has_active"
                elif "EXITED_YE" in states:
                    profile = "has_exited_no_active"
                elif states == {"INACTIVE"}:
                    profile = "inactive_only"
                else:
                    profile = "other_mix"
                for lem, cls in res["classes_present"]:
                    agg["reg_profile"][(lem, cls, profile)] += 1
                    if lem in ERA_LEMMAS or lem.startswith("be_"):
                        for rc, st in reg.items():
                            agg["reg_class"][(lem, cls, rc, st)] += 1
    out = {"docs": agg["docs"], "failures": agg["failures"],
           "dist": {str(k): v for k, v in agg["dist"].items()},
           "forms_occ": {str(k): v for k, v in agg["forms_occ"].items()},
           "forms_docs": {str(k): v for k, v in agg["forms_docs"].items()},
           "reg_profile": {str(k): v for k, v in agg["reg_profile"].items()},
           "reg_class": {str(k): v for k, v in agg["reg_class"].items()}}
    with open(args.out_json, "w") as fh:
        json.dump(out, fh)
    print(f"DONE docs={agg['docs']} failures={len(agg['failures'])}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
