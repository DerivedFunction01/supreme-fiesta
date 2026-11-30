#!/usr/bin/env python3
"""Lane 04 — gold-join pricing of IR candidate tranche 1 and six-field
staging. Joins lane 02's ircand hit sets (scratch/efts-hits/ircand/
hits.jsonl, 637,322 lines, run derivative-efts-counts-ircand-
20261130T090746Z) to register gold by accession (exact) and to the
Campbell panel by (cik, filing-year) as a secondary pooled check.
Emits pricing/ir-candidate-tranche1-prices.json and appends the
six-field staging objects to mining/discovery-candidates.jsonl.
"""
import csv, json
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ERAS = [(1996, 2000, "pre2001"), (2001, 2008, "fas133"), (2009, 2012, "fas161"),
        (2013, 2018, "offsetting"), (2019, 2025, "asu2017-12")]
def era_of(y):
    for lo, hi, name in ERAS:
        if lo <= y <= hi: return name
    return "out"

# register gold: last-in-file per (cik, fy, ir)
gold = {}
with open(REPO / "register/knowns.csv") as fh:
    for r in csv.DictReader(fh):
        if r["risk_class"] == "ir":
            gold[(int(r["cik"]), int(r["fiscal_year"]))] = r
by_acc = {}
for (cik, fy), r in gold.items():
    if r["accession"]:
        by_acc[r["accession"]] = (cik, fy, r["state"])
panel = {}
with open(REPO / "data/oracle/derivatives_data.csv") as fh:
    for r in csv.DictReader(fh):
        if r["ir_user"] in ("0", "1") and r["year"]:
            panel[(int(r["cik"]), int(r["year"]))] = int(r["ir_user"])

hits = defaultdict(set)          # leaf -> {(cik, fy)} via accession join
hits_panel = defaultdict(set)    # leaf -> {(cik, year)} raw
unjoined = defaultdict(int)
with open(REPO / "scratch/efts-hits/ircand/hits.jsonl") as fh:
    for line in fh:
        h = json.loads(line)
        leaf = h["leaf"]
        year = int(h["cell"][:4])
        for c in h["ciks"]:
            hits_panel[leaf].add((int(c), year))
        j = by_acc.get(h["adsh"])
        if j:
            hits[leaf].add((j[0], j[1]))
        else:
            unjoined[leaf] += 1

QUERIES = {
 "ir.cand_value_risk_w10": "value NEAR(10) risk", "ir.cand_risk_notional_w20": "risk NEAR(20) notional",
 "ir.cand_sensitivity_swap_w20": "sensitivity NEAR(20) swap", "ir.cand_entered_swap_w10": "entered NEAR(10) swap",
 "ir.cand_entered_swaps_w10": "entered NEAR(10) swaps", "ir.cand_utilize_swaps_w20": "utilize NEAR(20) swaps",
 "ir.cand_utilizes_swaps_w20": "utilizes NEAR(20) swaps", "ir.cand_lock_swap_w20": "lock NEAR(20) swap",
 "ir.cand_lock_notional_w20": "lock NEAR(20) notional", "ir.cand_locks_commitment_w20": "locks NEAR(20) commitment",
 "ir.cand_rate_lock_w10": "rate NEAR(10) lock", "ir.cand_swaption_notional_w20": "swaption NEAR(20) notional",
 "ir.cand_swaptions_notional_w20": "swaptions NEAR(20) notional", "ir.cand_forward_agreement_w6": "forward NEAR(6) agreement",
 "ir.cand_basis_swap_w10": "basis NEAR(10) swap", "ir.cand_cap_notional_w20": "cap NEAR(20) notional",
 "ir.cand_cap_designated_w20": "cap NEAR(20) designated", "ir.cand_floor_notional_w20": "floor NEAR(20) notional"}
DIRECTION = {  # spotting/precision-leaning vs mass/recall-leaning, from the deriving prices
 "ir.cand_value_risk_w10": "precision-side (VaR spotting form, lane 12 body price)",
 "ir.cand_risk_notional_w20": "precision-side (VaR combination leg)",
 "ir.cand_sensitivity_swap_w20": "precision-side (SENS-ir lean, corroboration grain)",
 "ir.cand_swaption_notional_w20": "precision-side (niche spotting)",
 "ir.cand_swaptions_notional_w20": "precision-side (niche spotting)",
 "ir.cand_locks_commitment_w20": "precision-side (IRLC spotting)",
 "ir.cand_cap_designated_w20": "precision-side (designation composition)",
 "ir.cand_entered_swap_w10": "recall-side (usage-verb mass form)",
 "ir.cand_entered_swaps_w10": "recall-side (usage-verb mass form)",
 "ir.cand_utilize_swaps_w20": "recall-side (usage-verb form)",
 "ir.cand_utilizes_swaps_w20": "recall-side (usage-verb form)",
 "ir.cand_lock_swap_w20": "recall-side (lock family mass)",
 "ir.cand_lock_notional_w20": "recall-side (lock family)",
 "ir.cand_rate_lock_w10": "recall-side (lock family mass)",
 "ir.cand_forward_agreement_w6": "recall-side (FRA surface)",
 "ir.cand_basis_swap_w10": "recall-side (basis-swap surface)",
 "ir.cand_cap_notional_w20": "recall-side (cap composition)",
 "ir.cand_floor_notional_w20": "recall-side (floor composition)"}

def state_class(s):
    return ("ACTIVE_YE" if s.startswith("ACTIVE_YE") else "INACTIVE" if s.startswith("INACTIVE")
            else "EXITED_YE" if s.startswith("EXITED_YE") else "UNRESOLVED")

out = {}
staging = []
for leaf, q in QUERIES.items():
    hs = hits.get(leaf, set())
    per_era = {}
    tp_keys, fp_keys, ex_keys = [], [], []
    for era in ["pre2001", "fas133", "fas161", "offsetting", "asu2017-12"]:
        g = {(c, f): state_class(r["state"]) for (c, f), r in gold.items() if era_of(f) == era}
        tp = sorted(k for k in hs if g.get(k) == "ACTIVE_YE")
        fp = sorted(k for k in hs if g.get(k) == "INACTIVE")
        ex = sorted(k for k in hs if g.get(k) == "EXITED_YE")
        act = [k for k, s in g.items() if s == "ACTIVE_YE"]
        per_era[era] = {"gold_active": len(act), "tp": len(tp), "fp": len(fp), "exited_hit": len(ex),
                        "precision": round(len(tp) / (len(tp) + len(fp)), 4) if tp or fp else None,
                        "recall": round(len(tp) / len(act), 4) if act else None}
        tp_keys += [f"{c}/{f}" for c, f in tp]; fp_keys += [f"{c}/{f}" for c, f in fp]; ex_keys += [f"{c}/{f}" for c, f in ex]
    hp = hits_panel.get(leaf, set())
    ptp = sum(1 for k in hp if panel.get(k) == 1); pfp = sum(1 for k in hp if panel.get(k) == 0)
    pfn = sum(1 for k, v in panel.items() if v == 1 and k not in hp)
    out[leaf] = {"query": q, "gold_hits": len(hs), "per_era": per_era,
                 "panel_pooled": {"tp": ptp, "fp": pfp, "fn": pfn,
                                  "precision": round(ptp / (ptp + pfp), 4) if ptp + pfp else None,
                                  "recall": round(ptp / (ptp + pfn), 4) if ptp + pfn else None},
                 "tp_specimens": tp_keys, "fp_specimens": fp_keys, "exited_specimens": ex_keys}
    staging.append({
        "1_identity_and_set": f"{leaf} — query '{q}' — would join the ir cascade candidate set (lane 04 standing-fill tranche 1)",
        "2_class_era_scope": "ir x {pre2001, fas133, fas161, offsetting, asu2017-12}, priced per era, never pooled",
        "3_direction_and_numbers": {"direction": DIRECTION[leaf], "per_era": per_era},
        "4_gold_basis": ("register gold by accession-exact join (knowns.csv last-in-file per cik x fy x ir; "
                         f"{len(gold)} ir keys at pricing time) + EFTS counts run derivative-efts-counts-ircand-20261130T090746Z "
                         "(counts master 578 leaves / 43,350 cells; hit sets scratch/efts-hits/ircand/hits.jsonl, 637,322 lines)"),
        "5_specimen_pointers": {"tp_active_keys": tp_keys, "fp_inactive_keys": fp_keys, "exited_keys": ex_keys},
        "6_provenance": "(d) lane 04 standing fill tranche 1 (owner via coordinator, 2026-11-30); derived from lane 12 body-firing account, lane 04 verbs scan (ddf3be7), acct-cik checklist ir rows, lane 04 passes 1-4; counted by lane 02 run derivative-efts-counts-ircand-20261130T090746Z; gold-join priced by pricing/price_ir_candidates.py"})

(REPO / "pricing/ir-candidate-tranche1-prices.json").write_text(json.dumps(out, indent=1))
cand_file = REPO / "mining/discovery-candidates.jsonl"
existing = cand_file.read_text() if cand_file.exists() else ""
existing_leaves = set()
for line in existing.splitlines():
    if line.strip():
        try: existing_leaves.add(json.loads(line)["1_identity_and_set"].split(" — ")[0])
        except Exception: pass
with open(cand_file, "a") as fh:
    for s in staging:
        if s["1_identity_and_set"].split(" — ")[0] not in existing_leaves:
            fh.write(json.dumps(s) + "\n")
print(f"priced {len(out)} candidates; staged {len(staging)}")
for leaf, v in sorted(out.items(), key=lambda kv: -kv[1]['gold_hits']):
    eras = {e: (d['precision'], d['recall'], d['tp'], d['fp']) for e, d in v['per_era'].items() if d['tp'] or d['fp']}
    print(f"{leaf:34s} goldhits={v['gold_hits']:3d} panelP={v['panel_pooled']['precision']} eras={eras}")
