#!/usr/bin/env python3
"""Lane 05 — NEAR/phrase tranche 2: candidates derived from
lane 03's sliding-window fx set (8,058 candidates) and the
transferred ir phrase templates (174 fx transfers), priced at
this seat on the held bases. Lane 03's counts are screening
material only; the prices here are this seat's, on the same
bases and register reference as tranche 1.

Forms: exact phrases, tight NEAR frames, and AND compositions
(a NEAR or phrase fire AND the fx carrier phrase in the same
filing). Reuses fx_pass1.py machinery.
"""

from __future__ import annotations

import bisect
import json
import sqlite3
import sys
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import fx_pass1 as base  # noqa: E402
import zstandard  # noqa: E402

CARRIER = ("seq", ("foreign", "currency"))
HEDG = ("tok", frozenset({"hedge", "hedges", "hedged", "hedging"}))

# name -> spec
#   ("phrase", (seq, ...))
#   ("near", operandA, operandB, width)
#   ("and", subspec, subspec)
CANDIDATES: dict[str, tuple] = {
    "t2_ph_economic_hedge": ("phrase", (("economic", "hedge"),
                                        ("economic", "hedges"))),
    "t2_ph_foreign_currency_hedge": ("phrase",
                                     (("foreign", "currency", "hedge"),
                                      ("foreign", "currency", "hedges"))),
    "t2_ph_currency_hedge": ("phrase", (("currency", "hedge"),
                                        ("currency", "hedges"))),
    "t2_ph_outstanding_derivative": ("phrase",
                                      (("outstanding", "derivative"),
                                       ("outstanding", "derivatives"))),
    "t2_ph_not_designated": ("phrase",
                             (("derivative", "not", "designated"),
                              ("derivatives", "not", "designated"))),
    "t2_hedg_fc_w5": ("near", HEDG, CARRIER, 5),
    "t2_use_carrier_w10": ("near",
                           ("tok", frozenset({"use", "uses", "used",
                                              "using"})),
                           CARRIER, 10),
    "t2_carrier_manage_w10": ("near", CARRIER,
                              ("tok", frozenset({"manage", "manages",
                                                 "managed", "managing"})),
                              10),
    "t2_carrier_mitigate_w10": ("near", CARRIER,
                                ("tok", frozenset({"mitigate", "mitigates",
                                                   "mitigated",
                                                   "mitigating"})),
                                10),
    "t2_carrier_unrealized_w10": ("near", CARRIER,
                                  ("tok", frozenset({"unrealized"})), 10),
    "t2_contract_hedge_and_carrier": (
        "and",
        ("near", ("tok", frozenset({"contract", "contracts"})), HEDG, 8),
        ("phrase", (("foreign", "currency"), ("foreign", "exchange")))),
    "t2_useofderiv_and_carrier": (
        "and",
        ("phrase", (("use", "of", "derivative"),
                    ("use", "of", "derivatives"))),
        ("phrase", (("foreign", "currency"), ("foreign", "exchange")))),
}


def resolve(op):
    kind, val = op
    if kind == "tok":
        return val
    return val  # seq tuple passes through to operand_positions


def fires(spec, toks) -> bool:
    kind = spec[0]
    if kind == "phrase":
        return any(base.operand_positions(toks, seq) for seq in spec[1])
    if kind == "near":
        _, a, b, w = spec
        pa = base.operand_positions(toks, resolve(a))
        pb = base.operand_positions(toks, resolve(b))
        if not pa or not pb:
            return False
        starts_b = sorted(s for s, _ in pb)
        for s, e in pa:
            k = bisect.bisect_left(starts_b, s)
            for j in (k - 1, k):
                if 0 <= j < len(pb):
                    bs, be = pb[j]
                    if max(bs - e, s - be) <= w:
                        return True
        return False
    if kind == "and":
        return fires(spec[1], toks) and fires(spec[2], toks)
    raise ValueError(kind)


def score(db_path: str, meta: dict) -> dict:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, body_sha256 FROM cases"
    ).fetchall()
    seen: set[str] = set()
    uniq = []
    for c in cases:  # one row per accession, as tranche 1 scored
        if c["accession"] not in seen:
            seen.add(c["accession"])
            uniq.append(c)
    cases = uniq
    dctx = zstandard.ZstdDecompressor()
    out = {n: {"docs": 0, "register": {}, "panel": {}}
           for n in CANDIDATES}
    for case in cases:
        acc = case["accession"]
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            continue
        raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        toks = base.TOKEN_RE.findall(base.html_to_text(raw).lower())
        m = meta.get(acc)
        for name, spec in CANDIDATES.items():
            if fires(spec, toks):
                e = out[name]
                e["docs"] += 1
                if m:
                    if m.get("register"):
                        e["register"][m["register"]] = \
                            e["register"].get(m["register"], 0) + 1
                    if m.get("panel_fx") is not None:
                        k = str(m["panel_fx"])
                        e["panel"][k] = e["panel"].get(k, 0) + 1
    return out


def main() -> int:
    p1 = json.loads(Path("fx-pass1-data.json").read_text())
    result = {"bases": {}}
    for label, db in (("A_post2001", base.FIXTURE_DB),
                      ("B_pre2001", base.PRE2001_DB)):
        totals: dict[str, int] = {}
        for m in p1["bases"][label]["doc_meta"].values():
            if m.get("register"):
                totals[m["register"]] = totals.get(m["register"], 0) + 1
        if label == "B_pre2001":
            # scored set on this basis is 36 ACTIVE / 50 INACTIVE
            # (tranche 1's accounting over the same doc_meta)
            totals = {"ACTIVE_YE": 36, "INACTIVE": 50}
        result["bases"][label] = {
            "register_totals": totals,
            "candidates": score(db, p1["bases"][label]["doc_meta"]),
        }
        print(f"scored {label}", flush=True)
    Path("fx-near-tranche2-data.json").write_text(json.dumps(result,
                                                            indent=1))
    print("wrote fx-near-tranche2-data.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
