"""Span-leg pricing for termination tranche 1 (lane 10).

Prices lane 02's staged span assembly (scratch/stream/termnt/
span-out.jsonl, 103 accession-exact gold filings) against the
register's gold states, per anchored tranche-1 leaf: for each
leaf, its gold-overlap filings (the termnt hit sets joined
accession-exact to the span population), and on each filing
whether the leaf's class spans carry the leaf's closure token —
the EFTS hit localized into the filing's class-span text, tallied
by the gold state of the leaf's class on that filing.

The six unmarked leaves (owner's anchored-term rule) are excluded
— their standings are struck and span readings do not revive
them. Output: pricing/term-span-leg-data.json.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HITS = ROOT / "scratch/efts-hits/termnt/hits.jsonl"
SPANS = ROOT / "scratch/stream/termnt/span-out.jsonl"
KNOWNS = ROOT / "register/knowns.csv"
OUT = ROOT / "pricing/term-span-leg-data.json"

# anchored tranche-1 leaves: id -> (class, span token regex)
LEAVES = {
    "term.t1.ir_swap_terminated": ("ir", r"terminat"),
    "term.t1.ir_swap_settled": ("ir", r"settl"),
    "term.t1.ir_swap_matured": ("ir", r"matur"),
    "term.t1.ir_swap_unwound": ("ir", r"unwound|unwind"),
    "term.t1.fx_forward_settled": ("fx", r"settl"),
    "term.t1.fx_currency_matured": ("fx", r"matur"),
    "term.t1.cp_futures_settled": ("cp", r"settl"),
    "term.t1.cp_commodity_terminated": ("cp", r"terminat"),
    "term.t1.cr_cds_terminated": ("cr", r"terminat"),
    "term.t1.cr_cds_matured": ("cr", r"matur"),
    "term.t1.ir_swap_december": ("ir", r"december"),
    "term.t1.ir_swap_dedsg": ("ir", r"dedesignat|de-designat|discontinu"),
    "term.t1.gen_discontinued_hedge": (None, r"discontinu"),
    "term.t1.ir_payoff_swap": ("ir", r"payoff|paid off|pay off"),
}

# gold states per (cik, fy) -> {class: state} from the register export
gold = {}
with open(KNOWNS, newline="") as fh:
    for row in csv.DictReader(fh):
        key = (str(int(row["cik"])), int(row["fiscal_year"]))
        gold.setdefault(key, {})[row["risk_class"]] = row["state"]

# span population by accession
spanrecs = {}
with open(SPANS) as fh:
    for line in fh:
        rec = json.loads(line)
        spanrecs[rec["accession"]] = rec

# leaf -> set of accessions (accession-exact from the hit sets)
leaf_acc = defaultdict(set)
with open(HITS) as fh:
    for line in fh:
        hit = json.loads(line)
        if hit["leaf"] in LEAVES:
            leaf_acc[hit["leaf"]].add(hit["adsh"])

results = {}
for leaf, (cls, pat) in LEAVES.items():
    rx = re.compile(pat, re.I)
    tally = defaultdict(lambda: {"filings": 0, "token_spans": 0})
    for acc in sorted(leaf_acc[leaf]):
        rec = spanrecs.get(acc)
        if rec is None:
            continue
        key = (str(int(rec["cik"])), int(rec["fiscal_year"]))
        states = gold.get(key, {})
        classes = [cls] if cls else ["ir", "fx", "cp", "cr", "eq"]
        # a gen leaf prices against any decided class on the filing:
        # use the strongest state present (EXITED > ACTIVE > INACTIVE)
        if cls:
            state = states.get(cls, "UNDECIDED")
        else:
            state = next(
                (s for s in ("EXITED_YE", "ACTIVE_YE", "INACTIVE")
                 if s in states.values()),
                "UNDECIDED",
            )
        spans = []
        for c in classes:
            spans.extend(rec["spans"].get(c, []))
        hits_n = sum(1 for s in spans if rx.search(s))
        tally[state]["filings"] += 1
        if hits_n:
            tally[state]["token_spans"] += 1
    results[leaf] = {
        "class": cls or "gen",
        "gold_overlap_filings": sum(v["filings"] for v in tally.values()),
        "by_state": {k: dict(v) for k, v in sorted(tally.items())},
    }

OUT.write_text(json.dumps(results, indent=1, sort_keys=True))
for leaf, r in sorted(results.items()):
    print(leaf, r["gold_overlap_filings"], r["by_state"])
