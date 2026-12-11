"""Lane 07 tiered fallback — price the tier-1 return per era x class.
USER_ANY (gold) = ACTIVE_YE or EXITED_YE; NOT_ACTIVE = INACTIVE.
Bar: precision and recall both >= .90. Reads lane07-tier1-fallback-data.json (results-branch face:
trim-scratch-20261209/pricing/; _face() materializes it)."""
import json
from pathlib import Path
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

d = json.load(open(_face("pricing/lane07-tier1-fallback-data.json")))
recs = d["records"]
def price(rows, leg):
    user = [r for r in rows if r["state"] in ("ACTIVE_YE", "EXITED_YE")]
    notact = [r for r in rows if r["state"] == "INACTIVE"]
    fu = len([r for r in user if r[leg]]); fn = len([r for r in notact if r[leg]])
    return {"user_gold": len(user), "notact_gold": len(notact), "fired_user": fu, "fired_notact": fn,
            "precision": round(fu / (fu + fn), 3) if (fu + fn) else None,
            "recall": round(fu / len(user), 3) if user else None}
out = {"population": d["population"], "cells": {}}
for era in ["pre2001", "fas133"]:
    for cls in ["ir", "fx", "cp", "cr", "eq"]:
        rows = [r for r in recs if r["era"] == era and r["class"] == cls]
        if rows:
            out["cells"][f"{era}/{cls}"] = {leg: price(rows, leg) for leg in ["tier1", "prose", "table_any"]}
print(json.dumps(out, indent=1))
