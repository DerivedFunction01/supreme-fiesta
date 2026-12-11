#!/usr/bin/env python3
"""Lane 05 standing fill — NEAR-phrase tranche 1 (2026-11-30).

Candidates derived from incoming results, none priced before:
  tranche 1a (coverage-census A-fx outside survivors x anchors):
    exchange-rates bigram x forward/contract/swap, currency-exchange
    bigram x contract, dollar x forward/swap, foreign-currency x
    exposures.
  tranche 1b (pass-2 separation data + checklist untested fx
  strata — EXITED hunt, designation side):
    net-investment x hedg, foreign-currency x cash-flow,
    settled/matured x foreign-currency, expired x forward,
    terminated x foreign-exchange.
Forms: NEAR over bare tokens at counted widths {10, 15}.
Scored against register + panel on both held bases, reusing
fx_pass1.py's corpus machinery. Output: fx-near-tranche1-data.json.
"""

from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fx_pass1 as base  # noqa: E402
import zstandard  # noqa: E402

def _face(rel):
    # Repo trim (2026-12-09): this face's home is the results branch
    # (results/derivative-user:trim-scratch-20261209/<rel>); materialize
    # it into the filesystem cache home on first read.
    # TRIM_FACE_HOME overrides the home.
    import os, subprocess
    home = Path(os.environ.get("TRIM_FACE_HOME") or (Path(__file__).resolve().parent.parent / ".trim-faces"))
    path = home / rel
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.run(
            ["git", "show", f"origin/results/derivative-user:trim-scratch-20261209/{rel}"],
            capture_output=True, check=True).stdout)
    return path

P = base.P

CANDIDATES = {
    # tranche 1a — census survivors
    "t1a_exchrates_forward_w15": (P("exchange", "rates"), "forward", 15),
    "t1a_exchrates_contract_w15": (P("exchange", "rates"), "contract", 15),
    "t1a_exchrates_swap_w10": (P("exchange", "rates"), "swap", 10),
    "t1a_curexchange_contract_w15": (P("currency", "exchange"), "contract", 15),
    "t1a_dollar_forward_w15": ({"dollar", "dollars"}, "forward", 15),
    "t1a_dollar_swap_w15": ({"dollar", "dollars"}, "swap", 15),
    "t1a_fc_exposure_w10": (P("foreign", "currency"),
                            {"exposure", "exposures"}, 10),
    # tranche 1b — separation data + checklist strata
    "t1b_netinv_hedg_w15": (P("net", "investment"), "hedg", 15),
    "t1b_fc_cashflow_w15": (P("foreign", "currency"), P("cash", "flow"), 15),
    "t1b_settled_fc_w15": ({"settled"}, P("foreign", "currency"), 15),
    "t1b_matured_fc_w15": ({"matured"}, P("foreign", "currency"), 15),
    "t1b_expired_forward_w15": ({"expired"}, "forward", 15),
    "t1b_terminated_fe_w15": ({"terminated"}, P("foreign", "exchange"), 15),
}
OPERAND_EXTRA = {"hedg": base.OPERANDS["hedg"], "forward": base.OPERANDS["forward"],
                 "contract": base.OPERANDS["contract"], "swap": base.OPERANDS["swap"]}


def resolve(spec):
    if isinstance(spec, str):
        return OPERAND_EXTRA[spec]
    return spec


def score_db(db_path, meta):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, body_sha256 FROM cases").fetchall()
    docs = []
    dctx = zstandard.ZstdDecompressor()
    for case in cases:
        acc_d = case["accession"]
        m = meta.get(acc_d)
        if not m:
            continue
        st, pfx = m.get("register"), m.get("panel_fx")
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            continue
        raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        toks = base.TOKEN_RE.findall(base.html_to_text(raw).lower())
        pos = {name: base.operand_positions(toks, resolve(a))
               for name, (a, b, w) in CANDIDATES.items()}
        posb = {name: base.operand_positions(toks, resolve(b))
                for name, (a, b, w) in CANDIDATES.items()}
        fired = [n for n, (a, b, w) in CANDIDATES.items()
                 if base.near_fires(pos[n], posb[n], w)]
        docs.append({"accession": acc_d, "register": st, "panel_fx": pfx,
                     "fired": fired})
    stats = {}
    for name in CANDIDATES:
        fd = [d for d in docs if name in d["fired"]]
        reg = [d for d in fd if d["register"]]
        gold = {"ACTIVE_YE": 0, "INACTIVE": 0, "EXITED_YE": 0}
        for d in reg:
            gold[d["register"]] = gold.get(d["register"], 0) + 1
        allreg = [d for d in docs if d["register"]]
        tot_a = sum(1 for d in allreg if d["register"] == "ACTIVE_YE")
        pj = [d for d in fd if d["panel_fx"] in (0, 1)]
        stats[name] = {
            "docs": len(fd), "register_docs": len(reg), "gold": gold,
            "register_recall_active": round(
                gold["ACTIVE_YE"] / tot_a, 3) if tot_a else None,
            "panel": {"n": len(pj), "pos": sum(d["panel_fx"] for d in pj)},
        }
    return {"n_docs_scored": len(docs), "candidates": stats,
            "doc_fired": {d["accession"]: d["fired"] for d in docs if d["fired"]}}


def main() -> int:
    t0 = time.time()
    p1 = json.loads(_face("pricing/fx-pass1-data.json").read_text())
    out = {"bases": {}}
    for label, db in (("A_post2001", base.FIXTURE_DB),
                      ("B_pre2001", base.PRE2001_DB)):
        out["bases"][label] = score_db(db, p1["bases"][label]["doc_meta"])
        print(label, "done", round(time.time() - t0), "s", flush=True)
    Path("fx-near-tranche1-data.json").write_text(json.dumps(out, indent=1))
    print("wall", round(time.time() - t0), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
