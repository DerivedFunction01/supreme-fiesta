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
for line in open(ROOT / "scratch" / "stream" / "seen47" / "results-snapshot.jsonl"):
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
            "batch": "batch1-shards4-7-partial",
        }

# --- join + write -------------------------------------------------------------
stored, graduated = [], 0
join = defaultdict(Counter)          # batch -> Counter((stage_state, basis))
join_filings = defaultdict(set)
for (cik, fy, cls), row in sorted(cells.items()):
    if (cik, fy, cls) in reg:
        graduated += 1
        continue
    stored.append({"cik": cik, "fiscal_year": fy, "risk_class": cls, **row})
    join[row["batch"]][(row["stage_state"], row["basis"])] += 1
    join_filings[row["batch"]].add((cik, fy))

if "--check" not in sys.argv:
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["cik", "fiscal_year", "risk_class", "stage_state",
                                           "basis", "n_spans", "assembly", "instrument", "bar", "batch"])
        w.writeheader()
        w.writerows(stored)

print(f"Batch 1 partial roll-up reproduced: {dict(batch1_states)}")
for batch, counts in sorted(join.items()):
    print(f"NOT IN REGISTER — {batch}: {sum(counts.values())} cells over {len(join_filings[batch])} filings")
    for (state, basis), n in sorted(counts.items()):
        print(f"  {state} / {basis}: {n}")
print(f"store rows written: {len(stored)} | decided cells already in register (graduated): {graduated}")
