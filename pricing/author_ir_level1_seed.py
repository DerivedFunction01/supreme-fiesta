#!/usr/bin/env python3
"""Lane 04 — level-1 seed authoring from lane 03's sliding-window ir
inventory (mining/sliding-window-ir.json, master 6feeac8). Authors the
generalized usage constructions as phrase leaves (all contiguous in
their specimens; phrase-first rule), each carrying its mining price
per era — in-sample body support over the mining populations, named
as such; the cascade price comes from lane 02's EFTS counts and this
seat's gold-join, as with tranche 1. Exclusions are authored too:
modal forms (hypothetical mood), filer-named forms (generalized or
dropped), cross-class instruments (another class's seat), amt0000
table fragments (normalized amounts are not phrase leaves).
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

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
inv = json.loads(_face("mining/sliding-window-ir.json").read_text())
by_con = {}
for c in inv["candidates"]:
    by_con.setdefault(c["construction"], {})[c["era"]] = c
POPS = inv["populations"]

SEED = [
    ("ir.l1_entered_into_a_swap", "entered into a swap", "assertion"),
    ("ir.l1_entered_into_an_irs", "entered into an interest rate swap", "assertion"),
    ("ir.l1_entered_into_irs", "entered into interest rate swap", "assertion"),
    ("ir.l1_enter_into_irs", "enter into interest rate swap", "assertion"),
    ("ir.l1_had_irs", "had interest rate swap", "position-assertion (the lock rule's exemplar shape)"),
    ("ir.l1_entered_irs_agreement", "entered into interest rate swap agreement", "assertion + agreement frame"),
    ("ir.l1_irs_agreement", "interest rate swap agreement", "agreement frame"),
    ("ir.l1_swap_to_hedge", "swap to hedge", "designation/purpose"),
    ("ir.l1_irs_to_hedge", "interest rate swap to hedge", "designation/purpose"),
    ("ir.l1_irs_designated_as", "interest rate swap designated as", "designation"),
    ("ir.l1_swap_designated_as", "swap designated as", "designation"),
    ("ir.l1_hedging_instrument_irs", "hedging instrument interest rate swap", "designation"),
    ("ir.l1_notional_amount_irs", "notional amount interest rate swap", "quantity/position (table-header adjacency in specimens, named)"),
]

out = []
for leaf, phrase, frame in SEED:
    eras = {}
    for era, c in sorted(by_con.get(phrase, {}).items()):
        eras[era] = {"active_docs": c["active_docs"], "inactive_docs": c["inactive_docs"],
                     "active_occ": c["active_occ"], "inactive_occ": c["inactive_occ"],
                     "doc_precision_mining": round(c["active_docs"] / (c["active_docs"] + c["inactive_docs"]), 4) if c["active_docs"] + c["inactive_docs"] else None,
                     "locked_share_active": c["lock_slot"]["locked_share_active"], "lock_kind": c["lock_slot"]["kind"]}
    out.append({"leaf": leaf, "phrase": phrase, "frame": frame, "form": "phrase (contiguous)",
                "mining_price_per_era": eras,
                "mining_populations": POPS,
                "basis": "in-sample body support over lane 03's mining populations (gold ir bodies, both fixture stores); the cascade price is lane 02's EFTS counts + lane 04's gold-join, pending",
                "lock_disposition": "unlocked phrase candidate; locked variants stage on lane 02's lock-realization settlement (lockp)"})

(REPO / "pricing/ir-level1-seed.json").write_text(json.dumps(
    {"seed": out,
     "exclusions": [
        {"class": "modal/hypothetical", "specimens": ["may enter into swap", "may enter into swap transaction", "aig may enter into swap"],
         "reason": "permission/policy mood, not a position assertion; the hypo class priced at zero as a discriminator (lane 12 body-firing finding 1)"},
        {"class": "filer-named", "specimens": ["aig entered into a swap", "aigtg swap business notional amount"],
         "reason": "single-filer boilerplate; the generalized construction is authored instead where one exists"},
        {"class": "cross-class instrument", "specimens": ["hedge with commodity swap", "hedging transaction including equity swap"],
         "reason": "the construction carries another class's instrument in ir bodies; it authors at that class's seat, not the ir seed"},
        {"class": "amount-token fragments", "specimens": ["amt0000 interest rate swap", "amt0000 amt0000 currency swap"],
         "reason": "amt0000 is the counter's normalization, not filing text; the table-row form underneath is the instrument phrase itself, already counted in the battery"}],
     "fragments_not_authored": "the inventory's high-precision fragments (the swap / of the swap / swap are) are n-gram fragments, not usage constructions; doc-precision on a fragment is not an authoring price"}, indent=1))
print(f"authored {len(out)} seed leaves")
for s in out:
    print(s["leaf"], "|", s["phrase"], "|", {e: (v["active_docs"], v["inactive_docs"]) for e, v in s["mining_price_per_era"].items()})
