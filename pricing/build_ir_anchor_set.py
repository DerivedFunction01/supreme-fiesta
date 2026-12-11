#!/usr/bin/env python3
"""Lane 04 — IR priced positive-use anchor set, supplied for lane 02's
NEAR-draw form (SPEC S7). Joinable form: pricing/ir-anchor-set.csv.
Prices are pass 3's (fixture population; panel join 196, register
join 150) combination prices for carrier & anchor — the anchors were
priced as combinations with the carrier, per derivation-by-combination;
the single-anchor rows carry those combination prices, and the two
combination rows (any, >=2) carry the set-level prices.
Anchor definitions are pass 1's, unchanged (pricing/ir_pass2.py
OPERANDS/NEARS): instrument operand {swap, swaps}; widths are token
windows in the passes and word distances in EFTS NEAR form.
"""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent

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
d = json.loads(_face("pricing/ir-pass3-data.json").read_text())
C = d["combos"]

def prow(combo):
    v = C[combo]
    p = v["panel"]; r = v["register"]
    return {"docs": v["docs"], "panel_precision": p["precision"], "panel_recall": p["recall"],
            "panel_tp": p["tp"], "panel_fp": p["fp"],
            "reg_ACTIVE_fired": r.get("ACTIVE_YE|fired", 0),
            "reg_INACTIVE_fired": r.get("INACTIVE|fired", 0),
            "reg_EXITED_fired": r.get("EXITED_YE|fired", 0)}

ROWS = [
    # anchor, operand as priced, efts leaf, efts query form, width, era bound, combo key, note
    ("notional", 'term "notional"', "ir.near_swap_notional", 'swap NEAR({w}) notional', 20, "all eras — the pre-133 anchor of record (lane 03: 20.2% of swap occurrences within 20 words pre-133)", "C & n_swap_notional_w20", ""),
    ("notional", 'term "notional"', "ir.near_swap_notional", 'swap NEAR({w}) notional', 35, "all eras (sensitivity width)", "C & n_swap_notional_w35", ""),
    ("designated", 'term "designated"', "ir.near_swap_designated", 'swap NEAR({w}) designated', 20, "ERA-BOUND: post-2001 only — collapses pre-133 (1.5% within 20 words; era recall .05, lane 03 pre-2001 mining)", "C & n_swap_designated_w20", "designation language; deepest INACTIVE cut among singles at w35"),
    ("designated", 'term "designated"', "ir.near_swap_designated", 'swap NEAR({w}) designated', 35, "ERA-BOUND: post-2001 only", "C & n_swap_designated_w35 (sensitivity)", ""),
    ("fairvalue", 'phrase "fair value"', "ir.near_swap_fv", 'swap NEAR({w}) "fair value"', 20, "all eras priced", "C & n_swap_fairvalue_w20", "best single anchor at w20 (panel P 1.000 / R .756); the ir.near_swap_fv leaf is counted in the merged basis (lane 02 correction: the absence was on the register-join basis)"),
    ("fairvalue", 'phrase "fair value"', "ir.near_swap_fv", 'swap NEAR({w}) "fair value"', 35, "all eras priced (sensitivity width)", "C & n_swap_fairvalue_w35", ""),
    ("outstanding", 'term "outstanding"', "ir.near_swap_outstanding", 'swap NEAR({w}) outstanding', 20, "all eras priced", "C & n_swap_outstanding_w20", "position-statement anchor"),
    ("outstanding", 'term "outstanding"', "ir.near_swap_outstanding", 'swap NEAR({w}) outstanding', 35, "all eras priced (sensitivity width)", "C & n_swap_outstanding_w35", ""),
    ("ANY (union of the four)", "any anchor fires", "", 'swap NEAR({w}) (notional OR designated OR "fair value" OR outstanding)', 20, "as members", "C & any-anchor20", "set-level combination"),
    ("ANY (union of the four)", "any anchor fires", "", 'swap NEAR({w}) (notional OR designated OR "fair value" OR outstanding)', 35, "as members", "C & any-anchor35", "set-level combination"),
    (">=2 anchors", "two or more distinct anchors fire", "", "two of the four NEAR({w}) forms on the same document", 20, "as members", "C & >=2-anchors20", "the verdict-grade combination: panel fp 0 on the pass-3 basis"),
    (">=2 anchors", "two or more distinct anchors fire", "", "two of the four NEAR({w}) forms on the same document", 35, "as members", "C & >=2-anchors35", ""),
]

out = []
for anchor, operand, leaf, qform, w, era, key, note in ROWS:
    r = {"anchor": anchor, "anchor_operand_as_priced": operand,
         "instrument_operand_as_priced": "{swap, swaps} (bare instrument token; in draw use the target instrument phrase replaces it)",
         "width_tokens": w, "efts_leaf": leaf,
         "efts_query_form": qform.format(w=w), "era_bound": era,
         "price_basis": "pass 3 fixture basis: carrier & anchor (panel join 196; register join 150: 47 ACTIVE / 91 INACTIVE / 3 EXITED)",
         **prow(key), "note": note}
    out.append(r)

with open(HERE / "ir-anchor-set.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    wr.writeheader()
    for r in out:
        wr.writerow(r)
print(f"wrote {len(out)} rows")
for r in out:
    print(f"{r['anchor'][:22]:22s} w{r['width_tokens']} P={r['panel_precision']} R={r['panel_recall']} regA={r['reg_ACTIVE_fired']} regI={r['reg_INACTIVE_fired']} regE={r['reg_EXITED_fired']}")
