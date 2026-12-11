"""Lane 07 prose pass 1 — register/panel-side extraction over held priced artefacts.

Local form only (register-side counting over held artefacts; no body compute).
Sources:
  mining/pre2001-pass1.json / pre2001-pass2.json  cand_panel splits (panel basis, ir/fx/cp)
  pricing/nonuse-pass1-data.json                 NU-form pricings (era + class marginals)
  pricing/nonuse-pass3-data.json                 S1-S5 EXITED-separation features (keyed cik/fy/class)
Trim (2026-12-09): the four input faces' home is the results branch
  (trim-scratch-20261209/); _face() materializes them into a cache home.
Output: pricing/lane07-prose-pass1-data.json
"""
import ast
import json
from collections import Counter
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

OUT = "pricing/lane07-prose-pass1-data.json"
ERAS = {"pre133": lambda fy: fy < 2001, "fas133": lambda fy: 2001 <= fy <= 2008}

# --- Shape 4: bare comparison phrases, pre-133 panel splits -------------------
COMPARISON = ["compared with", "compared to", "relative to", "in comparison with",
              "when compared with", "in the prior year", "in contrast to", "as opposed to"]
shape4 = {}
for name in ["mining/pre2001-pass1.json", "mining/pre2001-pass2.json"]:
    d = json.load(open(_face(name)))
    cp = {}
    for k, v in d["cand_panel"].items():
        try:
            cp[ast.literal_eval(k)] = v
        except Exception:
            continue
    per = {}
    for cand in COMPARISON:
        row = {}
        for cls in ["ir", "fx", "cp"]:
            a = cp.get((cand, cls, 1), 0)
            i = cp.get((cand, cls, 0), 0)
            row[cls] = {"panel_active": a, "panel_inactive": i,
                        "precision": round(a / (a + i), 3) if (a + i) else None}
        per[cand] = {"docs": d["cand_docs"].get(cand), "occ": d["cand_occ"].get(cand), "by_class": row}
    shape4[name.split("/")[-1]] = per

# --- Shape 3: NU-form era marginals (all states) -------------------------------
nu = json.load(open(_face("pricing/nonuse-pass1-data.json")))
shape3 = {}
for form, states in nu["forms"].items():
    entry = {}
    for state, s in states.items():
        entry[state] = {"rows": s.get("rows"), "filings": s.get("filings"),
                        "by_era": s.get("by_era", {}), "by_class": s.get("by_class", {})}
    shape3[form] = entry

# --- Shapes 3/4 compound side: S-features era-stratified from keyed lists ------
p3 = json.load(open(_face("pricing/nonuse-pass3-data.json")))
sfeat = {}
for feat, v in p3["features"].items():
    if not isinstance(v, dict):
        continue
    e = {}
    for side in ["exited_keys", "nu2_inactive_keys"]:
        keys = v.get(side, [])
        eras = Counter()
        for k in keys:
            try:
                fy = int(k.split("/")[1])
            except Exception:
                continue
            for era, test in ERAS.items():
                if test(fy):
                    eras[era] += 1
            else:
                pass
            if not any(test(fy) for test in ERAS.values()):
                eras["other_era"] += 1
        e[side] = {"n": len(keys), "by_era": dict(eras), "keys": keys}
    sfeat[feat] = e
shape34 = {"exited_heads": p3["exited_heads"], "nu2_inactive_heads": p3["nu2_inactive_heads"],
           "exited_carrying_nu2": p3["exited_carrying_nu2"], "features": sfeat}

json.dump({"shape4_bare_comparison_pre133_panel": shape4,
           "shape3_nu_forms": shape3,
           "shape34_s_features": shape34}, open(OUT, "w"), indent=1)
print("wrote", OUT)
for cand, v in shape4["pre2001-pass1.json"].items():
    print(cand, {c: v["by_class"][c]["precision"] for c in ["ir", "fx", "cp"]})
