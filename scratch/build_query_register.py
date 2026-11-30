#!/usr/bin/env python3
"""Build harvest/query-register.csv — the standing query register.

Owner direction (2026-11-30): "I want to know what is being queried" —
every counted leaf published as leaf id -> literal EFTS query expression
-> family/class/role, with its standing. Sources, in precedence order:
harvest/build_leaves.py (the leaf list of record), the counts master's
merged tranche leaf files (venue job leaf files + tranche files in the
repo). Standing is read from build_leaves' marking sets and the leaf's
role; the cascade column carries the SPEC s7 companion rule (a leaf
whose form only proves a phrase exists is context/population, never a
cascade leaf). Rerun after every counts merge.
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "harvest"))
import build_leaves

JOBS = os.path.expanduser("~/workspace/supreme-octo-robot/pipeline/venue/adapters/local/jobs")

by_id = {}
def add(leaf, origin):
    lid = leaf.get("id")
    if lid and lid not in by_id:
        by_id[lid] = (leaf, origin)

for leaf in build_leaves.LEAVES:
    add(leaf, "leaf-list")
for p in sorted(glob.glob(os.path.join(JOBS, "derivative-efts-counts-*/leaves.json"))):
    try:
        data = json.load(open(p))
    except Exception:
        continue
    for leaf in (data if isinstance(data, list) else data.get("leaves", [])):
        add(leaf, "job:" + os.path.basename(os.path.dirname(p)))
for p in sorted(glob.glob(os.path.join(ROOT, "pricing/*.json"))) + sorted(glob.glob(os.path.join(ROOT, "mining/*.json"))):
    try:
        data = json.load(open(p))
    except Exception:
        continue
    rows = data if isinstance(data, list) else data.get("leaves", [])
    for leaf in rows:
        if isinstance(leaf, dict):
            add(leaf, "file:" + os.path.basename(p))

master = json.load(open(os.path.join(ROOT, "harvest/efts-counts.json")))["counts"]
W = build_leaves.WITHDRAWN_NONUSE
C = build_leaves.COMPOSITION_ONLY_NONUSE | build_leaves.UNANCHORED_COMPOSITION

# Master-only leaves whose standing was struck or classified at their
# owning seats under the anchor rule / cascade companion rule (the leaf
# list's marking sets govern leaf-list leaves; these ride the register).
OVERRIDES = {
    "ir.cand_locks_commitment_w20": ("struck", "context/population"),
    "ir.cand_value_risk_w10": ("struck", "context/population"),
    "t08.n1_eq_asr": ("struck", "context/population"),
}

def standing(leaf):
    lid = leaf["id"]
    if lid in OVERRIDES:
        return OVERRIDES[lid][0]
    if lid in W:
        return "withdrawn"
    if lid in C:
        return "composition-only"
    if lid.startswith("gen.sig_") or leaf.get("source") == "tree-pass-pnl-aoci":
        return "signal"
    return "standing"

def cascade(leaf, st):
    if leaf["id"] in OVERRIDES:
        return OVERRIDES[leaf["id"]][1]
    if st in ("withdrawn", "composition-only", "signal"):
        return st
    if leaf.get("role") == "context":
        return "context/population"
    return "cascade-eligible (role of record; owning lane's classification governs composition)"

rows, missing = [], []
for lid in sorted(master):
    if lid not in by_id:
        missing.append(lid)
        rows.append([lid, "", "", "", "", "", "standing", "query not recovered at register build"])
        continue
    leaf, origin = by_id[lid]
    st = standing(leaf)
    rows.append([lid, leaf.get("query", ""), leaf.get("class", ""), leaf.get("kind", ""),
                 leaf.get("source", ""), leaf.get("role", ""), st, cascade(leaf, st)])

out = os.path.join(ROOT, "harvest/query-register.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["leaf_id", "query", "class", "kind", "family_source", "role", "standing", "cascade"])
    w.writerows(rows)
print(f"register: {len(rows)} counted leaves; queries recovered {len(rows) - len(missing)}; unrecovered {len(missing)}: {missing[:10]}")
