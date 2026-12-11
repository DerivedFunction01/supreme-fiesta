"""Build the stage-reading store beside the register.

One row per (cik, fiscal year, class) the decision stage has decided and the
register does not carry: stage_state, basis, n_spans, the (assembly,
instrument, bar) provenance triple, and the batch of origin. Certified and
zero-span cells are stored readings; residue cells are a worklist and are
never stored. The store is a reading store, never gold: no row counts toward
a floor, and a key that enters the register by blind read leaves the store
on the next build (the build prints how many graduated).

Sources: queue/seen-pass1/stage-labels.jsonl (seen pass, shards 1-3) and the
Batch 1 partial snapshot (scratch/stream/seen47/results-snapshot.jsonl),
rolled up with verify_partial.py's own cell logic. The Batch 1 terminal
roll-up replaces the snapshot source when the re-fire lands.

    python3 register/build_stage_store.py            # write + census
    python3 register/build_stage_store.py --check    # census only
"""
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "register" / "stage-readings.csv"
CLASSES = ["ir", "fx", "cp", "cr", "eq"]

# --- register heads (latest event per key wins, file order) -----------------
reg = {}
for r in csv.DictReader(open(ROOT / "register" / "knowns.csv")):
    reg[(r["cik"], int(r["fiscal_year"]), r["risk_class"])] = r["state"]

cells = {}  # (cik, fy, cls) -> row dict

# --- seen pass, shards 1-3 ---------------------------------------------------
for line in open(ROOT / "queue" / "seen-pass1" / "stage-labels.jsonl"):
    r = json.loads(line)
    if r["stage_state"] == "RESIDUE":
        continue  # worklist, not a stored reading
    key = (r["cik"], int(r["fy"]), r["cls"])
    cells[key] = {
        "stage_state": r["stage_state"],
        "basis": r.get("basis") or ("span accepted present_use at bar" if r["stage_state"] == "ACTIVE_YE" else ""),
        "n_spans": r.get("n_spans", ""),
        "assembly": "v6",
        "instrument": "liquid/d1.2",
        "bar": "0.70",
        "batch": "seen-pass-shards1-3",
    }

# --- Batch 1 (shards 4-7), partial snapshot, verify_partial's cell logic -----
sys.path.insert(0, str(ROOT / "scratch" / "stream"))
sys.path.insert(0, str(ROOT / "scratch" / "stream" / "seen47"))
import seen47_pass as sp

done = {}
for line in open(ROOT / "scratch" / "stream" / "seen47" / "results-d12.jsonl"):
    r = json.loads(line)
    if "decision" in r:
        done[r["span_key"]] = r

# the snapshot-time job universe: fill_buffer's construction WITHOUT its
# register skip (the register has since absorbed ~150 of the batch's filings;
# the roll-up of record prices the batch as it stood at the snapshot)
jobs = []
for sd in ["shard4", "shard5", "shard6", "shard7"]:
    base = sp.HERE / sd
    for d in sorted(base.iterdir()):
        if not re.fullmatch(r"\d+_\d+", d.name):
            continue
        cik, fy = d.name.rsplit("_", 1)
        fy = int(fy)
        cand = d / "candidates.md"
        if not cand.exists():
            continue
        cells_d = sp.parse_candidates(cand)
        spans = []
        for cls, lst in cells_d.items():
            for sid, text in lst:
                spans.append({"span_id": f"{cik}_{fy}_{cls}_{sid}", "cik": cik, "fy": fy,
                              "cls": cls, "span_key": f"{cik}_{fy}_{cls}_{sid}"})
        jobs.extend(spans)
        jobs.append({"filing_only": (cik, fy), "n_spans": len(spans), "dir": str(d)})
filings = {}
span_instruments = defaultdict(set)
for j in jobs:
    if "filing_only" in j:
        filings[j["filing_only"]] = {"classes": {}}
for j in jobs:
    if "span_key" not in j:
        continue
    key = (j["cik"], j["fy"])
    c = filings.setdefault(key, {"classes": {}})["classes"]
    cell = c.setdefault(j["cls"], {"spans": 0, "accepted_pu": 0.0, "below": 0, "undecided": 0})
    cell["spans"] += 1
    r = done.get(j["span_key"])
    if not r:
        cell["undecided"] += 1
    else:
        span_instruments[(j["cik"], j["fy"], j["cls"])].add((r.get("instrument", "liquid/d1.2"), r.get("bar", sp.BAR)))
        bar_r = r.get("bar", sp.BAR)
        if r["decision"] == "present_use" and r["probabilities"].get("present_use", 0) >= bar_r:
            cell["accepted_pu"] = max(cell["accepted_pu"], r["probabilities"]["present_use"])
        elif r["probabilities"].get(r["decision"], 0) >= bar_r:
            pass
        else:
            cell["below"] += 1

batch1_states = Counter()
for (cik, fy), f in sorted(filings.items()):
    for cls in CLASSES:
        cell = f["classes"].get(cls)
        if cell is None or cell["spans"] == 0:
            state, basis, n = "INACTIVE", "zero-span", 0
        elif cell["accepted_pu"]:
            state, basis, n = "ACTIVE_YE", "span accepted present_use at bar", cell["spans"]
        elif cell["below"] == 0 and cell["undecided"] == 0:
            state, basis, n = "INACTIVE", "all spans accepted non-present", cell["spans"]
        else:
            batch1_states["RESIDUE final" if cell["undecided"] == 0 else "RESIDUE pending"] += 1
            continue
        batch1_states[f"{state} ({basis})"] += 1
        insts = span_instruments.get((cik, fy, cls), set())
        instrument = "+".join(sorted({i for i, _ in insts})) or "liquid/d1.2"
        bar = "+".join(sorted({f"{b:.2f}" for _, b in insts})) or "0.70"
        cells[(cik, fy, cls)] = {
            "stage_state": state, "basis": basis, "n_spans": n,
            "assembly": "v6-pinned", "instrument": instrument, "bar": bar,
            "batch": "batch1-shards4-7",
        }

# --- crypto probe certified cells (R-B14 stage readings, 2026-11-29) --------
for keytag in json.loads((ROOT / "scratch" / "stream" / "crypto-probe" / "certified.json").read_text()):
    cik, fy = keytag.rsplit("_", 1)
    cells[(cik, int(fy), "cp")] = {
        "stage_state": "ACTIVE_YE",
        "basis": "crypto probe: at least one present_use span at bar over strict-leaf firings (cp.crypto stage provenance; stage reading only, not gold)",
        "n_spans": "1+", "assembly": "v6-pinned", "instrument": "liquid/d1.2",
        "bar": "0.70", "batch": "crypto-probe-20261129",
    }

# --- agreement tiers (owner refinement, 2026-11-29) ---------------------------
# Four readings per cell: panel (oracle derivatives_data.csv; fx/ir/cp flags
# only, and only where the panel carries the key), tree (the QUERY-TREE-PLAN
# boolean tree — set algebra over the stored hit sets, tier + pass that
# decided, per CORE.md; no learned model inside it: the classical ML of the
# owner's specs — TF-IDF n-grams with KMeans / L1 logistic / complement
# Naive Bayes / depth-<=4 decision trees / PU bagging — feeds its leaves and
# is a separate thing, and the decision stage is a separate instrument
# again, not a reading of this tier. No per-cell tree reading exists
# anywhere yet — the register's own tree_reading column reads 'not run' on
# every row — so the tier runs on the available instruments and
# tree concurrence binds only where a reading exists), hits basis (the
# candidate mass behind the stage: POSITIVE iff n_spans > 0), and the stage.
# Tier O: every available instrument concurs and at least one second
# instrument concurs. Tier D: any available instrument dissents. Tier S: the
# rest (stage-only). Panel flags are Campbell's in-year user boolean: flag 1
# concurs with stage ACTIVE, flag 0 with stage INACTIVE; the cross cases
# dissent for tiering (they are the read-worthy shapes).
panel = {}
for r in csv.DictReader(open(ROOT / "data" / "oracle" / "derivatives_data.csv")):
    panel[(r["cik"], int(r["year"]))] = {c: (1 if (r[f"{c}_user"] or "").strip() not in ("", "0") else 0)
                                         for c in ("fx", "ir", "cp")}

def era_of(fy):
    return ("pre-133" if fy <= 2000 else "FAS 133" if fy <= 2008 else
            "FAS 161" if fy <= 2012 else "offsetting" if fy <= 2018 else "ASU")

def tier_of(row, cik, fy, cls):
    stage_active = row["stage_state"] == "ACTIVE_YE"
    readings, concur, dissent = {}, 0, 0
    p = panel.get((cik, fy), {}).get(cls) if cls in ("fx", "ir", "cp") else None
    if p is None:
        readings["panel"] = "n/a"
    else:
        readings["panel"] = "user=1" if p else "user=0"
        if (p == 1) == stage_active: concur += 1
        else: dissent += 1
    readings["tree"] = "not run"
    n = row["n_spans"]
    hits_pos = isinstance(n, int) and n > 0
    readings["hits"] = "mass" if hits_pos else "zero-span"
    if stage_active and hits_pos: concur += 1
    elif not stage_active and not hits_pos: concur += 1
    elif not stage_active and hits_pos: readings["hits"] += " (examined)"
    else: dissent += 1  # ACTIVE with no mass cannot occur by construction
    tier = "D" if dissent else ("O" if concur else "S")
    return tier, readings

# --- join + write -------------------------------------------------------------
stored, graduated = [], 0
join = defaultdict(Counter)          # batch -> Counter((stage_state, basis))
join_filings = defaultdict(set)
tier_census = Counter()              # (tier, class, era)
for (cik, fy, cls), row in sorted(cells.items()):
    if (cik, fy, cls) in reg:
        graduated += 1
        continue
    if row["batch"].startswith("crypto"):
        tier, readings = "S", {"panel": "n/a", "tree": "not run",
                               "hits": "strict-leaf firings (located)"}
    else:
        tier, readings = tier_of(row, cik, fy, cls)
    # Horvitz-Thompson formalization (third-disposition admission, 2026-11-29):
    # stratum = tier x era x class; weight = the inverse sampling probability
    # of the row's tier under verification cycle 1's realized design (stored
    # cells / issued cells on cycle 1's build: O 1515/84, S 440/46, D read
    # entire). Hunt-sourced rows carry no design weight: stratum 'hunt',
    # weight blank, named unweighted in every accounting that uses them.
    if row["batch"].startswith("hunt"):
        stratum, weight = "hunt", ""
    else:
        stratum = f"{tier}/{era_of(fy)}/{cls}"
        weight = {"O": "18.04", "S": "9.57", "D": "1.0"}[tier]
    stored.append({"cik": cik, "fiscal_year": fy, "risk_class": cls, **row,
                   "panel_reading": readings["panel"], "tree_reading": readings["tree"],
                   "hits_reading": readings["hits"], "tier": tier,
                   "stratum": stratum, "weight": weight})
    join[row["batch"]][(row["stage_state"], row["basis"])] += 1
    join_filings[row["batch"]].add((cik, fy))
    tier_census[(tier, cls, era_of(fy))] += 1

if "--check" not in sys.argv:
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["cik", "fiscal_year", "risk_class", "stage_state",
                                           "basis", "n_spans", "assembly", "instrument", "bar", "batch",
                                           "panel_reading", "tree_reading", "hits_reading", "tier",
                                           "stratum", "weight"])
        w.writeheader()
        w.writerows(stored)

print(f"Batch 1 partial roll-up reproduced: {dict(batch1_states)}")
for batch, counts in sorted(join.items()):
    print(f"NOT IN REGISTER — {batch}: {sum(counts.values())} cells over {len(join_filings[batch])} filings")
    for (state, basis), n in sorted(counts.items()):
        print(f"  {state} / {basis}: {n}")
print(f"store rows written: {len(stored)} | decided cells already in register (graduated): {graduated}")
print("TIER CENSUS (tier x class x era), stage-touched not in register:")
for tier in ("O", "S", "D"):
    tot = sum(v for (t, _, _), v in tier_census.items() if t == tier)
    print(f"  Tier {tier}: {tot}")
    for cls in CLASSES:
        parts = [f"{era} {tier_census.get((tier, cls, era), 0)}" for era in
                 ("pre-133", "FAS 133", "FAS 161", "offsetting", "ASU") if tier_census.get((tier, cls, era), 0)]
        if parts: print(f"    {cls}: " + ", ".join(parts))
