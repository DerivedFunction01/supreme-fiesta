#!/usr/bin/env python3
"""Lane 06 — trap specimen check: which candidate CP forms fire on the
register's named CP specimens, and whether the fire is correct.
Run with the edgar-sec venv python (zstandard). Prints a markdown table.
"""
import re
import sqlite3
import sys
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path

import zstandard

REPO = Path(__file__).resolve().parent.parent
FIXTURE_DB = _binding_root("edgar_root") / ".artifacts/document_acquisition/fixtures/fix-renderer-10k-htm/fixture.sqlite"
sys.path.insert(0, str(REPO / "mining"))
sys.path.insert(0, str(REPO / "pricing"))
from mine_pilot import html_to_text  # noqa: E402
from cp_pass1 import PHRASES, NEARS, COMMODITY, INSTRUMENT, phrase_positions  # noqa: E402
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

TOKEN_RE = re.compile(r"[a-z][a-z0-9'’.-]*")

TRAPS = [
    ("0000899751-12-000018", "Titan FY2011", "INACTIVE", "negation-blind: non-use sentence itself"),
    ("0000052827-14-000060", "Rayonier FY2013", "ACTIVE_YE", "de minimis recorded position (38K bbl)"),
    ("0000026172-17-000007", "Cummins FY2016", "ACTIVE_YE", "outside swap/futures vocab: zero-cost collars"),
    ("0000018230-03-000130", "Caterpillar FY2002", "INACTIVE", "commodity words = macro outlook only"),
    ("0000897723-11-000023", "Sanmina FY2011", "INACTIVE", "single commodity mention = risk factor"),
    ("0000046080-20-000028", "Hasbro FY2019", "INACTIVE", "commodity words = macro risk prose"),
    ("0000788965-10-000009", "Hallador FY2009", "INACTIVE", "coal futures = market commentary"),
    ("0001219601-09-000010", "Crown FY2008", "ACTIVE_YE", "aluminum forwards, $214M notional"),
    ("0001383650-12-000012", "Cheniere FY2011", "ACTIVE_YE", "gas swaps tabled in Item 7A only"),
    ("0000823277-16-000065", "CHS FY2016", "ACTIVE_YE", "large exchange-traded book"),
    ("0000030554-13-000006", "DuPont FY2012", "ACTIVE_YE", "OTC + exchange-traded, designated + not"),
    ("0000091142-21-000025", "A.O. Smith FY2020", "INACTIVE", "standing programme, none outstanding at YE"),
]


def near_fire(pa, pb, w):
    for a in pa:
        j = bisect_left(pb, a - w)
        if j < len(pb) and pb[j] <= a + w:
            return True
    return False


def main():
    con = sqlite3.connect(FIXTURE_DB)
    con.row_factory = sqlite3.Row
    dctx = zstandard.ZstdDecompressor()
    forms = list(PHRASES) + list(NEARS) + ["instr NEAR25 fair value", "commod* NEAR20 fair value"]
    print("| specimen | register CP | " + " | ".join(forms) + " |")
    print("|" + "---|" * (len(forms) + 2))
    for acc, label, state, trap in TRAPS:
        case = con.execute(
            "SELECT body_sha256 FROM cases WHERE accession = ?", (acc,)).fetchone()
        if case is None:
            print(f"| {label} | {state} | NOT IN FIXTURE STORE |")
            continue
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        raw = dctx.decompress(blob[0], max_output_size=64 * 1024 * 1024)
        tokens = TOKEN_RE.findall(html_to_text(raw).lower())
        pos = defaultdict(list)
        for i, t in enumerate(tokens):
            pos[t].append(i)
        cells = []
        for name in forms:
            if name in PHRASES:
                hit = bool(phrase_positions(tokens, pos, PHRASES[name]))
            elif name == "instr NEAR25 fair value":
                ip = sorted(i for t in INSTRUMENT for i in pos[t])
                hit = near_fire(ip, phrase_positions(tokens, pos, ("fair", "value")), 25)
            elif name == "commod* NEAR20 fair value":
                cs = sorted(pos["commodity"] + pos["commodities"])
                hit = near_fire(cs, phrase_positions(tokens, pos, ("fair", "value")), 20)
            else:
                sa, sb, w = NEARS[name]
                pa = sorted(i for t in sa for i in pos[t])
                pb = sorted(i for t in sb for i in pos[t])
                hit = bool(pa and pb and near_fire(pa, pb, w))
            cells.append("FIRE" if hit else "·")
        print(f"| {label} ({trap}) | {state} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
