#!/usr/bin/env python3
"""Lane 09 — phrase-side scoring for the AOCI mechanical signature
(joint pass, lanes 08 / 09 / 10; record: pricing/aoci-signature.md).

Third statement of the joint report: for every specimen x class in
lane 08's module population (SPECIMENS + PANEL, imported from
pricing/aoci_table_score.py so the two halves score the identical
assembly), the boil/phrase side's reading over the same held bodies
(regbodies.sqlite, the term-pass-2 substrate):

  - boil form firings (the pass-1 set, imported from boil_pass1)
  - pooled stem-window frame (boil_pass2.frame_stats): windows,
    pure windows, A0/A1 anchor counts, pure share
  - AOCI phrase material in-window: reclassification / accumulated
    other comprehensive firings near the class's stem windows

The phrase side's question is the one pass 1 left open: whether any
phrase form separates the residue positive from the live negative
inside one filing. This module emits the readings; the verdict is
stated in the joint report, not here.

Run form: sibling-window venue fire beside the joint fire, same
bodies store SHA-verified in run.sh by the firing seat.
Output: aoci-phrase-data.json beside this script.
"""
import json, re, sqlite3, sys
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from boil_pass1 import FORMS, html_to_text  # noqa: E402
from boil_pass2 import ANCHORS, frame_stats  # noqa: E402
from aoci_table_score import PANEL, SPECIMENS  # noqa: E402

DB = HERE / "regbodies.sqlite" if (HERE / "regbodies.sqlite").exists() else HERE.parent / "scratch" / "regbodies.sqlite"
AOCI_RX = re.compile(r"accumulated other comprehensive|reclassif\w+ (?:out of|from) accumulated|"
                     r"\breclassif\w+\b[^.]{0,60}accumulated other comprehensive", re.I)

def main():
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    sha_of = {a: s for a, s in db.execute("SELECT accession, body_sha256 FROM cases")}
    blobs = {s: c for s, c in db.execute("SELECT body_sha256, compressed_body FROM body_blobs")}
    dctx = zstandard.ZstdDecompressor()
    bodies_dir = HERE / "bodies"
    texts = {}
    rows = []
    not_held = []
    for spec in SPECIMENS + PANEL:
        acc = spec["accession"]
        if acc not in texts:
            if acc in sha_of and sha_of[acc] in blobs:
                raw = dctx.decompress(blobs[sha_of[acc]], max_output_size=256 * 1024 * 1024)
                texts[acc] = (html_to_text(raw), "canonical html_to_text over regbodies store body")
            elif (bodies_dir / f"{acc}.txt").exists():
                staged = (bodies_dir / f"{acc}.txt").read_text(errors="replace")
                texts[acc] = (" ".join(staged.split()), "whitespace collapse of lane 08's staged text (bodies/<accession>.txt)")
            else:
                texts[acc] = None
        if texts[acc] is None:
            not_held.append(spec)
            continue
        text, text_form = texts[acc]
        forms = {}
        for name, (_fam, rx) in sorted(FORMS.items()):
            n = len(rx.findall(text))
            if n:
                forms[name] = n
        res, exh, n_hits = frame_stats(text, re.compile(r"\b(?:deriv\w*|hedg\w*|swaps?)\b", re.I))
        frame = {"windows": n_hits, "exhibit_windows": exh[0], "exhibit_pure_A0": exh[1],
                 "per_anchor": {a: {"windows": v[0], "pure": v[1], "anchored": v[2]} for a, v in res.items()}}
        rows.append({**spec, "text_form": text_form, "boil_forms": forms, "frame": frame,
                     "aoci_phrase_hits": len(AOCI_RX.findall(text)),
                     "anchors": {k: len(rx.findall(text)) for k, rx in ANCHORS.items()}})
    out = {"store": str(DB), "rows": rows, "not_held": not_held}
    (HERE / "aoci-phrase-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"rows": len(rows), "not_held": [s["accession"] for s in not_held],
                      "accessions": sorted({r["accession"] for r in rows})}, indent=1))

if __name__ == "__main__":
    main()
