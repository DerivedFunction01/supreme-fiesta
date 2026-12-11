#!/usr/bin/env python3
"""Lane 03 glue/context mining (owner addition 2026-11-28): the
class-assignment mechanism for GENERIC instrument hits.

A generic mention = an instrument token (swap, derivative, contract,
instrument, forward, future, option families) with NO class word within
+/-3 tokens. For each generic mention this measures which class's
context terms (acct-cik shared_context glue + per-class context terms)
co-occur nearby and at what distance. Two prices come out:

  purity    — for each context term, its occurrences within 25 words of
              an instrument mention split by the class that mention
              carries (attached within +/-3, or generic): a term that
              accompanies mostly one class can assign that class; a
              term that accompanies everything cannot.
  assignment — for each generic mention, the class of its NEAREST
              context term within 25 words; validated on register
              filings whose only ACTIVE_YE class is known (single-active
              filings): assigned class vs adjudicated class.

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
from mine_full import TOKEN_RE, era_of, html_to_text  # noqa: E402
import zstandard  # noqa: E402

GENERIC = {
    "swap": ("swap", "swaps"), "derivative": ("derivative", "derivatives"),
    "contract": ("contract", "contracts"), "instrument": ("instrument", "instruments"),
    "forward": ("forward", "forwards"), "future": ("future", "futures"),
    "option": ("option", "options"),
}
TOK2GEN = {t: lem for lem, toks in GENERIC.items() for t in toks}

# class word -> class (attachment test, +/-3 tokens)
CLASS_WORDS = {
    "interest": "ir", "currency": "fx", "foreign": "fx", "exchange": "fx",
    "commodity": "cp", "commodities": "cp", "credit": "cr",
    "equity": "eq", "stock": "eq",
}

# per-class context terms: ("tok", token) or ("phrase", tuple)
CONTEXT = {
    "ir": [("phrase", ("interest", "rate")), ("tok", "rates"), ("tok", "libor"),
           ("tok", "sofr"), ("phrase", ("prime", "rate")), ("tok", "treasury"),
           ("tok", "debt"), ("tok", "borrowings"), ("tok", "loans"),
           ("phrase", ("fixed", "rate")), ("phrase", ("floating", "rate")),
           ("phrase", ("variable", "rate"))],
    "fx": [("phrase", ("foreign", "currency")), ("tok", "currency"),
           ("tok", "currencies"), ("phrase", ("exchange", "rate")),
           ("tok", "yen"), ("tok", "euro"), ("tok", "euros"), ("tok", "pound"),
           ("tok", "translation"), ("tok", "functional")],
    "cp": [("tok", "commodity"), ("tok", "commodities"), ("phrase", ("natural", "gas")),
           ("phrase", ("crude", "oil")), ("tok", "oil"), ("tok", "gas"),
           ("tok", "energy"), ("tok", "fuel"), ("tok", "corn"), ("tok", "wheat"),
           ("tok", "electricity"), ("tok", "metals"), ("tok", "power")],
    "cr": [("tok", "credit"), ("tok", "default"), ("tok", "cds"),
           ("phrase", ("reference", "entity")), ("tok", "creditworthiness"),
           ("tok", "counterparty")],
    "eq": [("tok", "equity"), ("tok", "stock"), ("tok", "shares"),
           ("phrase", ("share", "price")), ("phrase", ("stock", "price")),
           ("phrase", ("common", "stock"))],
}
GLUE = [("tok", "risk"), ("tok", "risks"), ("tok", "fluctuations"),
        ("tok", "volatility"), ("tok", "exposure"), ("tok", "exposures"),
        ("tok", "prices"), ("tok", "costs"), ("tok", "changes")]


def term_positions(toks, spec):
    kind, val = spec
    if kind == "tok":
        return [i for i, t in enumerate(toks) if t == val]
    k = len(val)
    return [i for i in range(len(toks) - k + 1) if tuple(toks[i:i + k]) == val]


def term_label(spec):
    return spec[1] if spec[0] == "tok" else " ".join(spec[1])


def nearest(pos, plist):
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
    toks = TOKEN_RE.findall(html_to_text(raw).lower())
    res = {"accession": accession, "assign": Counter(), "purity": Counter(),
           "gen_by_class": Counter(), "n_generic": 0, "n_instr": 0}

    # instrument mentions with attached class (+/-3)
    mentions = []  # (pos, generic lemma, attached class or None)
    for i, t in enumerate(toks):
        if t in TOK2GEN:
            win = toks[max(0, i - 3): i + 4]
            attached = None
            for w in win:
                if w in CLASS_WORDS:
                    attached = CLASS_WORDS[w]
                    break
            mentions.append((i, TOK2GEN[t], attached))
    res["n_instr"] = len(mentions)
    mpos = [m[0] for m in mentions]

    # context term positions per class
    ctx_pos = {}
    for cls, terms in CONTEXT.items():
        merged = []
        for spec in terms:
            merged += term_positions(toks, spec)
        ctx_pos[cls] = sorted(set(merged))
    glue_pos = sorted({p for spec in GLUE for p in term_positions(toks, spec)})

    # purity: each context term occurrence -> class of nearest mention <=25
    for cls, terms in CONTEXT.items():
        for spec in terms:
            lab = term_label(spec)
            for p in term_positions(toks, spec):
                d = nearest(p, mpos)
                if d is not None and d <= 25:
                    k = bisect.bisect_left(mpos, p)
                    near_mentions = [mentions[j] for j in (k - 1, k)
                                     if 0 <= j < len(mentions)]
                    best = min(near_mentions, key=lambda m: abs(m[0] - p))
                    res["purity"][(lab, best[2] or "generic")] += 1

    # assignment: generic mentions -> nearest class context within 25
    for pos, lem, attached in mentions:
        if attached is not None:
            continue
        res["n_generic"] += 1
        best_cls, best_d = None, None
        for cls, plist in ctx_pos.items():
            d = nearest(pos, plist)
            if d is not None and (best_d is None or d < best_d):
                best_cls, best_d = cls, d
        if best_d is not None and best_d <= 25:
            bucket = ("le5" if best_d <= 5 else "le10" if best_d <= 10
                      else "le25")
            res["assign"][(lem, best_cls, bucket)] += 1
        else:
            res["assign"][(lem, "none", "gt25")] += 1
        gd = nearest(pos, glue_pos)
        if gd is not None:
            res["gen_by_class"][("glue_le25" if gd <= 25 else "glue_gt25", lem)] += 1
        # per-class distance histograms (nearest context of each class)
        for cls, plist in ctx_pos.items():
            d = nearest(pos, plist)
            if d is not None:
                b = d if d <= 50 else (100 if d <= 100 else 999)
                res["gen_by_class"][("dist", lem, cls, b)] += 1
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
    single_active = {}
    for acc, rows in known.items():
        act = [c for c, s in rows.items() if s == "ACTIVE_YE"]
        if len(act) == 1:
            single_active[acc] = act[0]

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    jobs = [(c["accession"], c["filing_date"], c["report_date"], c["body_sha256"])
            for c in con.execute(
                "SELECT accession, filing_date, report_date, body_sha256 FROM cases "
                "ORDER BY filing_date, accession")]
    con.close()
    print(f"cases={len(jobs)} single_active_register={len(single_active)}", flush=True)

    agg = {"docs": 0, "failures": [], "assign": Counter(), "purity": Counter(),
           "gen_by_class": Counter(), "n_generic": 0, "n_instr": 0,
           "validate": Counter()}
    with Pool(args.workers, initializer=init_worker) as pool:
        for idx, res in enumerate(pool.imap_unordered(doc_work, jobs, chunksize=4)):
            if idx % 200 == 0:
                print(f"progress {idx}/{len(jobs)}", flush=True)
            if "error" in res:
                agg["failures"].append(res)
                continue
            agg["docs"] += 1
            agg["assign"].update(res["assign"])
            agg["purity"].update(res["purity"])
            agg["gen_by_class"].update(res["gen_by_class"])
            agg["n_generic"] += res["n_generic"]
            agg["n_instr"] += res["n_instr"]
            true_cls = single_active.get(res["accession"])
            if true_cls:
                for (lem, assigned, bucket), c in res["assign"].items():
                    if assigned != "none":
                        agg["validate"][(true_cls, assigned)] += c
                    else:
                        agg["validate"][(true_cls, "none")] += c
    out = {"docs": agg["docs"], "failures": agg["failures"],
           "n_generic": agg["n_generic"], "n_instr": agg["n_instr"],
           "assign": {str(k): v for k, v in agg["assign"].items()},
           "purity": {str(k): v for k, v in agg["purity"].items()},
           "gen_by_class": {str(k): v for k, v in agg["gen_by_class"].items()},
           "validate": {str(k): v for k, v in agg["validate"].items()},
           "n_single_active": len(single_active)}
    with open(args.out_json, "w") as fh:
        json.dump(out, fh)
    print(f"DONE docs={agg['docs']} generic={agg['n_generic']} instr={agg['n_instr']}",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
