#!/usr/bin/env python3
"""Lane 05 pass 2 — window extraction for the carrier's INACTIVE fires.

For the 28 register-INACTIVE filings the pass-1 carrier fires
(22 post-2001 + 6 pre-2001), emit the text windows around every
carrier-phrase occurrence so the separation read works on the
deciding prose. Reuses fx_pass1.py's corpus machinery. Output:
fx-pass2-windows.txt beside the script (or $FX_OUT).
"""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import fx_pass1 as base  # noqa: E402
import zstandard  # noqa: E402

TARGETS = {
    "A_post2001": [
        "0000004127-17-000033", "0000030697-09-000011",
        "0000720005-07-000143", "0000912057-02-010766",
        "0000940944-18-000050", "0000950123-10-024194",
        "0000950153-02-001553", "0001009448-11-000009",
        "0001042893-17-000004", "0001047469-10-002352",
        "0001072725-11-000018", "0001116463-24-000012",
        "0001138118-22-000010", "0001144204-05-007953",
        "0001193125-13-112263", "0001206774-07-002222",
        "0001493152-23-007850", "0001560327-20-000046",
        "0001580808-16-000073", "0001581760-25-000008",
        "0001624794-19-000021", "0000037808-20-000004",
    ],
    "B_pre2001": [
        "0000950129-98-001122", "0001017062-01-000630",
        "0000067472-99-000012", "0000890566-97-000542",
        "0000950134-99-002970", "0000950168-98-001051",
    ],
}
W = 55          # tokens either side of a carrier occurrence
MAXW = 14       # windows per filing


def windows_for(db_path, targets):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    want = set(targets)
    out = {}
    cases = con.execute(
        "SELECT accession, report_date, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    for case in cases:
        acc = case["accession"]
        if acc not in want:
            continue
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            out[acc] = ["<<body missing>>"]
            continue
        raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        text = base.html_to_text(raw)
        toks = base.TOKEN_RE.findall(text.lower())
        spans = []
        for name in base.CARRIER_NAMES:
            spec = base.ALL_PHRASES.get(name)
            if spec:
                spans += [(i, i + len(spec), name)
                          for i in base.phrase_positions(toks, spec)]
        for nm, a, b, w in base.NEARS:
            if nm in base.CARRIER_NAMES:
                spans_a = base.operand_positions(toks, base.OPERANDS[a])
                spans_b = base.operand_positions(toks, base.OPERANDS[b])
                starts_b = sorted(s for s, _ in spans_b)
                import bisect as _bs
                for s, e in spans_a:
                    k = _bs.bisect_left(starts_b, s)
                    hit = False
                    for j in (k - 1, k):
                        if 0 <= j < len(spans_b):
                            bs, be = spans_b[j]
                            if max(bs - e, s - be) <= w:
                                hit = True
                    if hit:
                        spans.append((s, e, nm))
        spans.sort()
        wins, last_end = [], -10 ** 9
        for s, e, name in spans:
            if s - W <= last_end:
                continue
            seg = " ".join(toks[max(0, s - W):e + W])
            wins.append(f"[{name}] …{seg}…")
            last_end = e + W
            if len(wins) >= MAXW:
                break
        out[acc] = wins or ["<<no carrier span found>>"]
    return out


def main() -> int:
    lines = []
    for label, db in (("A_post2001", base.FIXTURE_DB),
                      ("B_pre2001", base.PRE2001_DB)):
        res = windows_for(db, TARGETS[label])
        for acc in TARGETS[label]:
            lines.append(f"\n===== {label} {acc}")
            lines += res.get(acc, ["<<not in store>>"])
    out = Path(os.environ.get("FX_OUT", "fx-pass2-windows.txt"))
    out.write_text("\n".join(lines))
    print("wrote", out, out.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
