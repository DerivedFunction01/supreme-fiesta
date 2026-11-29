#!/usr/bin/env python3
"""Lane 14 — CR FAS 133 draw selection (draw-spec.md, named cell: FAS 133 era
CR positives draw first inside the CR leg).

Thread-bound selection over lane 02's COLLECTED hit sets
(scratch/efts-hits-collected/*/hits.jsonl). No EFTS access: this script reads
only what the harvest has already collected. If the CR leaves' shards have
not been collected, it reports the pool as empty and exits 2 — a queue
defect, named, never silently filled from another source.

Form (draw-spec.md + SPEC S7):
- Pool: 10-K filings in filing-date cells 2001-2008 (the counts grid's year
  basis; the blind read fixes fiscal year at deposit, era-misses recorded).
- Feature-selected stratum: filings where >= 2 CR-leg leaves co-fire
  (combination form — the store-side proxy for the NEAR conjunctions, whose
  counts read zero in the 210-leaf table at draw time). This co-fire form
  is the store-side shape of the register's generic-instruments rule
  (owner, recalled 2026-11-29): a generic instrument term with no class
  prefix requires class context to count toward CR — it prices only in
  combination, never as a bare leaf. CR-leg leaves:
  cr.cds, cr.cds_pl, cr.credit_default, cr.credit_derivatives,
  cr.protection_contract, cr.credit_linked*, cr.basket_default_swap,
  cr.cds_index.
- Selection symmetry, paired in the same pass (draw-spec.md):
  (a) feature-negative: same-pool filings whose only CR-leaf hits are the
      ambient leaves (cr.cds_acronym, cr.credit_risk);
  (b) unselected: same-pool filings in the store universe with no CR-leaf
      hit at all.
- Sizing: the S4 floor of 30 first, pushed to 100 feature-selected where
  the lane idles (owner direction 2026-11-29, 30 -> 100 where idle), the
  paired strata scaling with it (50 + 50); where a pool cannot carry the
  size, the draw stands at what it carries and the accounting says so.
- Exclusions: CIK x filing-year already in register/knowns.csv (any row),
  per the draw-queue contract's skip rule.
- Outputs: rows appended to scratch/stream/enlarged/unseen-ledger.csv
  (status UNSEEN, stage fields empty — specimens carry no label and no
  prediction into the read), and a blind worklist
  scratch/stream/enlarged/cr-fas133-draw-worklist.jsonl carrying only
  specimen_id, cik, accession, filing year — shuffled, stratum-free, so
  the reader is blind to which stratum a specimen arrived from.
"""
import csv
import glob
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HITS = ROOT / "scratch" / "efts-hits-collected"
LEDGER = ROOT / "scratch" / "stream" / "enlarged" / "unseen-ledger.csv"
WORKLIST = ROOT / "scratch" / "stream" / "enlarged" / "cr-fas133-draw-worklist.jsonl"
SEED = 20261129

CR_LEG = {
    "cr.cds", "cr.cds_pl", "cr.credit_default", "cr.credit_derivatives",
    "cr.protection_contract", "cr.basket_default_swap", "cr.cds_index",
}
AMBIENT = {"cr.cds_acronym", "cr.credit_risk"}


def is_cr_leg(leaf: str) -> bool:
    return leaf in CR_LEG or leaf.startswith("cr.credit_linked")


def main() -> int:
    known = set()
    with open(ROOT / "register" / "knowns.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            known.add((str(int(row["cik"])), int(row["fiscal_year"])))

    # filing -> {leg leaves, ambient leaves, any leaf}
    leg = defaultdict(set)
    amb = defaultdict(set)
    universe = {}
    for path in sorted(glob.glob(str(HITS / "*" / "hits.jsonl*"))):
        with open(path) as fh:
            for line in fh:
                try:
                    hit = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if hit.get("form") != "10-K":
                    continue
                year = int(hit["cell"][:4])
                if not 2001 <= year <= 2008:
                    continue
                adsh = hit["adsh"]
                cik = str(int(hit["ciks"][0])) if hit.get("ciks") else ""
                universe[adsh] = (cik, year)
                leaf = hit["leaf"]
                if is_cr_leg(leaf):
                    leg[adsh].add(leaf)
                elif leaf in AMBIENT:
                    amb[adsh].add(leaf)

    def fresh(adsh):
        cik, year = universe[adsh]
        return (cik, year) not in known

    feature = sorted(a for a, s in leg.items() if len(s) >= 2 and fresh(a))
    feat_neg = sorted(
        a for a in amb if a not in leg and fresh(a)
    )
    unselected = sorted(
        a for a in universe if a not in leg and a not in amb and fresh(a)
    )
    print(f"pool: feature-selected {len(feature)}, feature-negative "
          f"{len(feat_neg)}, unselected {len(unselected)}")
    if not feature:
        print("QUEUE DEFECT: no CR-leg combination filings in the collected "
              "hit sets for 2001-2008 — the CR leaves' fanout shards have "
              "not been collected. Draw not taken.")
        return 2

    rng = random.Random(SEED)
    rng.shuffle(feature)
    rng.shuffle(feat_neg)
    rng.shuffle(unselected)
    draw = (
        [(a, "feature_selected", "+".join(sorted(leg[a]))) for a in feature[:100]]
        + [(a, "feature_negative", "+".join(sorted(amb[a]))) for a in feat_neg[:50]]
        + [(a, "unselected", "") for a in unselected[:50]]
    )
    if len(feature) < 100:
        print(f"SIZING: feature pool carries {len(feature)} of the 100 "
              "idle-push size; the draw stands at what the pool carries.")

    existing = 0
    if LEDGER.exists():
        with open(LEDGER, newline="") as fh:
            existing = sum(1 for _ in csv.DictReader(fh))
    rows = []
    worklist = []
    for i, (adsh, category, leaves) in enumerate(draw, start=existing + 1):
        cik, year = universe[adsh]
        rows.append({
            "specimen_id": i, "source_leaf": leaves, "cik": cik,
            "fiscal_year": year, "class_focus": "cr",
            "sample_category": category, "neighbour_check": "",
            "era": "fas133", "status": "UNSEEN", "stage_prediction": "",
            "stage_p": "", "manual_verdict": "", "manual_reader": "",
            "manual_date": "", "disposition": "",
        })
        worklist.append({"specimen_id": i, "cik": cik, "accession": adsh,
                         "filing_year": year})
    rng.shuffle(worklist)
    with open(LEDGER, "a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writerows(rows)
    with open(WORKLIST, "w") as fh:
        for item in worklist:
            fh.write(json.dumps(item) + "\n")
    print(f"drew {len(rows)} specimens ({sum(1 for r in rows if r['sample_category'] == 'feature_selected')} feature-selected, "
          f"{sum(1 for r in rows if r['sample_category'] == 'feature_negative')} feature-negative, "
          f"{sum(1 for r in rows if r['sample_category'] == 'unselected')} unselected); "
          f"ledger now {existing + len(rows)} rows; blind worklist written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
