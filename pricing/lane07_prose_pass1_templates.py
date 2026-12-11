"""Lane 07 prose pass 1, shapes 1-2 — price template firings against gold states.

Input: a firings.jsonl in lane 02's return form (accession/cik/fiscal_year/
class/state/era + firings{template: count}) and the run's summary json.
A record "fires" a template at count >= 1. Target state for both families
is ACTIVE_YE (dated-position sentences state a position at a date;
future-maturity sentences state a position extending past year-end).
Prices per era x class and per era pooled: precision (ACTIVE share of
firings), recall (fired share of gold ACTIVE_YE), with the EXITED_YE firing
share named separately (a dated sentence firing on an EXITED row is a
closure-side error, priced, not folded into precision silently).
Output: pricing/lane07-prose-pass1-templates-data.json (keyed by basis).
"""
import json
import sys
from collections import Counter, defaultdict

FIRINGS = sys.argv[1] if len(sys.argv) > 1 else "scratch/stream/lane07/firings.jsonl"
BASIS = sys.argv[2] if len(sys.argv) > 2 else "96-body"
OUT = "pricing/lane07-prose-pass1-templates-data.json"

TEMPLATES = ["NVY", "NVNY", "ACT_NV_YEAR", "ACT_FV_YEAR", "MAT_FUT_NV", "MAT_FUT_FV"]
SETS = {"DATED": ["NVY", "NVNY", "ACT_NV_YEAR", "ACT_FV_YEAR"],
        "MATURITY": ["MAT_FUT_NV", "MAT_FUT_FV"],
        "ALL": TEMPLATES}

recs = [json.loads(l) for l in open(FIRINGS)]


def price(rows):
    out = {}
    for name in TEMPLATES + list(SETS):
        members = SETS.get(name, [name])
        fired = [r for r in rows if any(r["firings"].get(t, 0) >= 1 for t in members)]
        act = [r for r in rows if r["state"] == "ACTIVE_YE"]
        f_act = [r for r in fired if r["state"] == "ACTIVE_YE"]
        f_exit = [r for r in fired if r["state"] == "EXITED_YE"]
        out[name] = {
            "fired": len(fired),
            "fired_active": len(f_act),
            "fired_exited": len(f_exit),
            "gold_active": len(act),
            "precision_active": round(len(f_act) / len(fired), 3) if fired else None,
            "recall_active": round(len([r for r in act if any(r["firings"].get(t, 0) >= 1 for t in members)]) / len(act), 3) if act else None,
        }
    return out


result = {"basis": BASIS, "records": len(recs), "by_era": {}, "by_era_class": {}}
for era in ["pre133", "fas133"]:
    rows = [r for r in recs if r["era"] == era]
    result["by_era"][era] = price(rows)
    for cls in ["ir", "fx", "cp", "cr", "eq"]:
        result["by_era_class"][f"{era}/{cls}"] = price([r for r in rows if r["class"] == cls])

try:
    existing = json.load(open(OUT))
except Exception:
    existing = {}
existing[BASIS] = result
json.dump(existing, open(OUT, "w"), indent=1)
print("priced basis", BASIS, "records", len(recs))
for era in ["pre133", "fas133"]:
    for name in ["DATED", "MATURITY", "NVY", "NVNY", "ACT_NV_YEAR", "ACT_FV_YEAR", "MAT_FUT_NV", "MAT_FUT_FV"]:
        p = result["by_era"][era][name]
        print(era, name, "fired", p["fired"], "P", p["precision_active"], "R", p["recall_active"], "fired_exited", p["fired_exited"])
