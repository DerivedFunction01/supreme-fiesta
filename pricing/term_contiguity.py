"""Contiguity measurement for the phrase-first rule (lane 10).

Owner rule (2026-11-30; SPEC §7): phrase form first; NEAR is the
list fallback. A grammatically zero-distance construction (frame
and instrument contiguous) is an exact phrase leaf; NEAR is spent
only on the interrupted construction, its width pricing the
interruption.

Measured over lane 02's staged span assembly (103 gold filings):
for each anchor x closure-form pair in this seat's leaf set, over
the anchor class's span texts, count (a) adjacent occurrences —
anchor immediately beside the form token, either order, plurals
included — and (b) all spans carrying both tokens (the NEAR
population's local proxy). A pair whose specimens are
contiguity-dominant is re-expressed in phrase form; a pair whose
specimens are interruption-dominant keeps its NEAR form.

Output: pricing/term-contiguity-data.json.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPANS = ROOT / "scratch/stream/termnt/span-out.jsonl"
OUT = ROOT / "pricing/term-contiguity-data.json"

PAIRS = {  # class -> (anchor regex, [form stems])
    "ir": (r"swaps?", ["terminat", "settl", "matur", "unwound|unwind",
                        "expir", "liquidat", "conclud", "clos"]),
    "fx": (r"forwards?", ["terminat", "settl", "matur", "expir"]),
    "cp": (r"futures", ["terminat", "settl", "matur", "expir"]),
    "cr": (r"cds", ["terminat", "settl", "matur", "expir"]),
    "gen": (r"derivatives?", ["terminat", "settl", "matur", "expir",
                              "clos", "liquidat"]),
}

tot = {}
with open(SPANS) as fh:
    for line in fh:
        rec = json.loads(line)
        for cls, (anchor, forms) in PAIRS.items():
            texts = rec["spans"].get(cls, [])
            if not texts:
                continue
            for form in forms:
                key = f"{cls}:{form}"
                a = tot.setdefault(key, {"adjacent": 0, "both": 0})
                adj_rx = re.compile(
                    rf"(?:{anchor})\s+(?:\w+ly\s+)?{form}\w*|{form}\w*\s+(?:of\s+(?:the\s+)?)?{anchor}",
                    re.I,
                )
                both_rx_a = re.compile(anchor, re.I)
                both_rx_f = re.compile(rf"{form}", re.I)
                for t in texts:
                    if both_rx_a.search(t) and both_rx_f.search(t):
                        a["both"] += 1
                        if adj_rx.search(t):
                            a["adjacent"] += 1

out = {}
for key, v in sorted(tot.items()):
    if v["both"]:
        out[key] = {**v, "adjacent_share": round(v["adjacent"] / v["both"], 3)}
OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
for k, v in out.items():
    print(k, v)
