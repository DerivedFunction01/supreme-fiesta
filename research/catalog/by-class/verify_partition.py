#!/usr/bin/env python3
"""Set-equality verification for the per-class catalog partition.
Asserts: candidate_id sets equal, per-class counts identical to the
expected census, and no candidate record mutated (full-record equality).
Exit 0 = PASS, 1 = FAIL."""
import json, pathlib, sys, collections
_SELF = pathlib.Path(__file__).resolve()
_HERE = _SELF.parent
_UP = _HERE.parent
R = _UP.parent
EXPECTED = {"cp": 872, "fx": 508, "general": 204, "ir": 68, "eq": 56, "cr": 40}
pooled = json.load(open(R / "cascade-catalog-20261217.json"))
pc = {c["candidate_id"]: c for c in pooled["candidates"]}
merged = {}
ok = True
for rc, n in EXPECTED.items():
    doc = json.load(open(R / "catalog" / "by-class" / f"catalog_{rc}.json"))
    got = doc["candidates"]
    if len(got) != n:
        print(f"FAIL count {rc}: expected {n} got {len(got)}"); ok = False
    if any(c["risk_class"] != rc for c in got):
        print(f"FAIL class purity {rc}"); ok = False
    for c in got:
        if c["candidate_id"] in merged:
            print(f"FAIL duplicate {c['candidate_id']}"); ok = False
        merged[c["candidate_id"]] = c
if set(merged) != set(pc):
    print(f"FAIL id sets differ: missing={sorted(set(pc)-set(merged))[:5]} extra={sorted(set(merged)-set(pc))[:5]}"); ok = False
mut = [k for k in pc if merged.get(k) != pc[k]]
if mut:
    print(f"FAIL mutated records: {mut[:5]}"); ok = False
print(f"counts per class: {dict(sorted(collections.Counter(c['risk_class'] for c in merged.values()).items()))}")
print(f"total pooled={len(pc)} partitioned={len(merged)}")
print("PASS set-equality: ids equal, counts identical, no record mutated" if ok else "FAIL")
sys.exit(0 if ok else 1)
