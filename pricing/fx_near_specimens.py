#!/usr/bin/env python3
"""Lane 05 — specimen windows for tranche-1 survivors.

For each surviving candidate, emit windows around its firing
occurrences in register-ACTIVE filings on both held bases, so
the construction (contiguous phrase vs interrupted) can be
read off the specimens. Reuses fx_pass1.py machinery and the
candidate definitions in fx_near_tranche1.py.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fx_pass1 as base  # noqa: E402
import fx_near_tranche1 as tr  # noqa: E402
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

SURVIVORS = [
    "t1a_exchrates_forward_w15", "t1a_exchrates_contract_w15",
    "t1a_exchrates_swap_w10", "t1a_curexchange_contract_w15",
    "t1a_dollar_forward_w15", "t1a_dollar_swap_w15",
    "t1b_netinv_hedg_w15", "t1b_fc_cashflow_w15",
]
W = 30
MAXW = 5


def run(db_path, meta):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute("SELECT accession, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    out = {}
    for case in cases:
        acc = case["accession"]
        m = meta.get(acc)
        if not m or m.get("register") != "ACTIVE_YE":
            continue
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            continue
        raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        toks = base.TOKEN_RE.findall(base.html_to_text(raw).lower())
        for name in SURVIVORS:
            a, b, w = tr.CANDIDATES[name]
            pa = base.operand_positions(toks, tr.resolve(a))
            pb = base.operand_positions(toks, tr.resolve(b))
            import bisect
            starts_b = sorted(s for s, _ in pb)
            hits = []
            for s, e in pa:
                k = bisect.bisect_left(starts_b, s)
                for j in (k - 1, k):
                    if 0 <= j < len(pb):
                        bs, be = pb[j]
                        gap = max(bs - e, s - be)
                        if gap <= w:
                            hits.append((s, e, bs, be, gap))
                            break
                if len(hits) >= MAXW:
                    break
            if hits:
                wins = []
                for s, e, bs, be, gap in hits[:MAXW]:
                    lo, hi = min(s, bs), max(e, be)
                    wins.append(f"[gap {gap}] …{' '.join(toks[max(0, lo - W):hi + W])}…")
                out.setdefault(name, []).append((acc, wins))
    return out


def main() -> int:
    p1 = json.loads(_face("pricing/fx-pass1-data.json").read_text())
    lines = []
    for label, db in (("A_post2001", base.FIXTURE_DB),
                      ("B_pre2001", base.PRE2001_DB)):
        res = run(db, p1["bases"][label]["doc_meta"])
        for name in SURVIVORS:
            docs = res.get(name, [])
            lines.append(f"\n===== {label} {name} ({len(docs)} ACTIVE docs)")
            for acc, wins in docs[:6]:
                lines.append(f"-- {acc}")
                lines += wins
    Path("fx-near-specimens.txt").write_text("\n".join(lines))
    print("wrote fx-near-specimens.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
