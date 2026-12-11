#!/usr/bin/env python3
"""Lane 04 — IR instrument-form satisfaction supply for lane 13's
instrument-grain account (pricing/gold-satisfaction.md extension).

Joinable form: pricing/ir-form-satisfaction.csv, one row per form.
Legs, each named in the row:
- efts_total: filing counts from lane 02's merged counts table
  (harvest/efts-counts.csv, 2001-2025, 10-K+10-Q+EX-13), plus the
  lane-04 existence tranche for previously unleafed forms
  (pricing/ir-form-existence-counts.json, when present).
- register mention census: current register (last-in-file per
  cik/fy/class over register/knowns.csv), evidence-text mention of
  the form in the row's ir evidence — an upper bound on specimens:
  a mention in evidence is not the form grounding the verdict.
- priced bases: lane 04's own passes (fixture population, register
  join as of each pass) where the form was priced as a leaf.
Novelty is stated per family in the companion .md, not per row.
"""
import csv, json, re
from collections import Counter, defaultdict
from pathlib import Path
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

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

# ---- EFTS merged counts -------------------------------------------------
efts = defaultdict(int)
with open(REPO / "harvest/efts-counts.csv") as fh:
    for r in csv.DictReader(fh):
        efts[r["leaf"]] += int(r["total"])

exist = {}
TRANCHE = set()
tp = _binding_root("workhorse_root") / "pipeline" / "venue" / "var" / "deriv-ir" / "leaves-existence.json"
if tp.exists():
    TRANCHE = {l["id"] for l in json.loads(tp.read_text())}
p = _face("pricing/ir-form-existence-counts.json")
if p.exists():
    raw = json.loads(p.read_text())
    for leaf, cells in raw.items():
        s = 0
        for form, years in cells.items():
            if isinstance(years, dict):
                for v in years.values():
                    if isinstance(v, dict):
                        s += v.get("total", 0)
        exist[leaf] = s

# ---- register mention census -------------------------------------------
rows = []
with open(REPO / "register/knowns.csv") as fh:
    for r in csv.DictReader(fh):
        if r["risk_class"] == "ir":
            rows.append(r)
cur = {}
for r in rows:
    cur[(int(r["cik"]), int(r["fiscal_year"]))] = r

def state_of(r):
    s = r["state"]
    return ("ACTIVE_YE" if s.startswith("ACTIVE_YE") else
            "INACTIVE" if s.startswith("INACTIVE") else
            "EXITED_YE" if s.startswith("EXITED_YE") else "UNRESOLVED")

def ev_of(r):
    try:
        f = json.loads(r["features"])
        return ((f.get("ir", {}) or {}).get("evidence", "") or "").lower()
    except Exception:
        return ""

EVID = {k: ev_of(r) for k, r in cur.items()}
STATES = {k: state_of(r) for k, r in cur.items()}

def mention(pat):
    c = Counter()
    for k, ev in EVID.items():
        if re.search(pat, ev):
            c[STATES[k]] += 1
    return c

# ---- priced bases (lane 04 passes) --------------------------------------
p3b = json.loads(_face("pricing/ir-pass3b-data.json").read_text())
p3 = json.loads(_face("pricing/ir-pass3-data.json").read_text())

def reg_fired(pricing):
    reg = pricing.get("register", {})
    return (reg.get("ACTIVE_YE|fired", 0), reg.get("INACTIVE|fired", 0),
            reg.get("EXITED_YE|fired", 0), reg.get("UNRESOLVED|fired", 0))

FORMS = [
    # family, form, kind, efts leaves, mention pattern, priced (dict or None), note
    ("swap base", "ph_irs (interest rate swap(s) phrase)", "phrase",
     ["ir.irs", "ir.irs_pl"], r"interest rate swaps?\b",
     {"basis": "fixture p3/p3b (reg join 150)", **dict(zip(("docs", "panel_tp", "panel_fp"),
        (293, p3b["forms"]["ph_irs"]["panel"]["tp"], p3b["forms"]["ph_irs"]["panel"]["fp"]))),
      "reg_fired": reg_fired(p3b["forms"]["ph_irs"])},
     "head form; the class's mass centre"),
    ("swap base", "n_ir_swap_w6 (interest rate NEAR6 swap)", "near",
     [], r"interest rate swaps?\b", None,
     "carrier leg; NEAR leaves are absent from the merged EFTS counts basis"),
    ("swap base", "swap agreements (irs_agreements phrase)", "phrase",
     ["ir.irs_agreements"], r"interest rate swap agreements?\b", None, ""),
    ("prefixed/special swaps", "forward-starting swaps", "phrase",
     ["ir.forward_starting"], r"forward[- ]starting",
     None, "priced as cascade leg F since pass 1 (fwdstart NEAR w10); the hyphenated twin leaf counts identically (EFTS tokenizes the hyphen) and is not summed"),
    ("prefixed/special swaps", "ccirs / cross-currency swaps", "phrase",
     [], r"cross[- ]currency|ccirs", None,
     "R-B1 v2 naming boundary (pass 3); pass-3 flag census on the earlier register edition counted 29 ccirs-flagged filings, 24 ir ACTIVE"),
    ("prefixed/special swaps", "pay fixed / receive fixed (niche legs)", "phrase",
     ["ir.pay_fixed", "ir.receive_fixed"], r"pay(s|ing)? fixed|receive(s|ing)? fixed", None,
     "cascade niche union N legs"),
    ("caps", "interest rate cap(s) phrase", "phrase",
     ["ir.ircap", "ir.ircaps"], r"interest rate caps?\b", None,
     "cap leaves priced passes 2-3 with the NOT stack; EQCAP class added pass 3"),
    ("caps", "n_ir_cap_w6 (interest rate NEAR6 cap)", "near",
     [], r"interest rate caps?\b", None, ""),
    ("floors", "interest rate floor(s) phrase", "phrase",
     ["ir.irfloor", "ir.irfloors"], r"interest rate floors?\b", None,
     "all register ACTIVE mentions are pre-2001 (5272/1996, 731939/1998-99)"),
    ("collars", "interest rate collar(s) phrase", "phrase",
     ["ir.ircollar", "ir.ircollars"], r"collars?\b", None,
     "mention-heavy: 41 of 48 register mentions sit in INACTIVE evidence (policy and other-class collars) — mention is not grounding"),
    ("swaptions", "swaption(s) term", "term",
     ["ir.swaption"], r"swaptions?\b", None,
     "live family; specimens surfaced by register reads (round 1a), not by a lane-04 pricing pass"),
    ("treasury locks", "treasury lock(s) phrase", "phrase",
     ["ir.treasury_lock", "ir.treasury_locks"], r"treasury (rate )?locks?\b", None,
     "thin-but-live: 3 register mentions, 1 ACTIVE (30371/1998)"),
    ("basis swaps", "basis swap(s) phrase", "phrase",
     ["ir.basis_swap"], r"basis swaps?\b", None, ""),
    ("fra", "forward rate agreement(s) phrase", "phrase",
     ["ir.fra"], r"forward rate agreements?\b", None,
     "thinnest leafed phrase in EFTS; register mentions all ACTIVE, era-concentrated (5272 x4)"),
    ("mortgage pipeline tail", "interest rate lock commitments / IRLC forms", "phrase",
     [], r"lock commitments?\b|interest rate locks?\b",
     {"basis": "fixture p3b (reg join 150)", "docs": 40,
      "panel_tp": p3b["forms"]["ph_irlock"]["panel"]["tp"],
      "panel_fp": p3b["forms"]["ph_irlock"]["panel"]["fp"],
      "reg_fired": reg_fired(p3b["forms"]["ph_irlock"])},
     "pass 3b's new family; carrier-disjoint recall (captures both carrier-silent ACTIVE)"),
    ("futures", "interest rate futures phrase", "phrase",
     ["ir.ir_futures"], r"interest rate futures?\b", None, ""),
    ("generic (context-bound)", "interest rate contracts phrase", "phrase",
     ["ir.ir_contracts"], r"interest rate contracts?\b", None,
     "generic form: counts toward IR only with class context (owner rule)"),
    ("corridors", "interest rate corridor(s) phrase", "phrase",
     ["ir.corridor", "ir.corridors"], r"corridors?\b", None,
     "no leaf in the 210-leaf vocabulary; register gold exists pre-2001 (731939 FY1998/99, both ACTIVE); EFTS existence from the lane-04 tranche"),
    ("generator (zero register gold)", "amortizing swap(s)", "phrase",
     ["ir.amortizing_swap", "ir.amortizing_swaps"], r"amortizing swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "accreting swap(s)", "phrase",
     ["ir.accreting_swap", "ir.accreting_swaps"], r"accreting swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "callable swap(s)", "phrase",
     ["ir.callable_swap", "ir.callable_swaps"], r"callable swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "extendable swap(s)", "phrase",
     ["ir.extendable_swap", "ir.extendable_swaps"], r"extendable swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "cancellable swap(s)", "phrase",
     ["ir.cancellable_swap", "ir.cancellable_swaps"], r"cancel+able swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "zero-coupon swap(s)", "phrase",
     ["ir.zero_coupon_swap", "ir.zero_coupon_swaps"],
     r"zero[- ]coupon swaps?", None,
     "zero register mentions; existence from the lane-04 EFTS tranche (hyphenated twin leaves count identically and are not summed)"),
    ("generator (zero register gold)", "constant maturity swap(s) / CMS", "phrase",
     ["ir.cms_swap", "ir.cms_swaps"], r"constant maturity|\bCMS\b", None,
     "zero register mentions; existence from the lane-04 EFTS tranche"),
    ("generator (zero register gold)", "range accrual swap(s)", "phrase",
     ["ir.range_accrual_swap", "ir.range_accrual_swaps"], r"range accrual", None,
     "zero register mentions; the swap forms count 0 in EFTS while the bare 'range accrual' term counts 58 — the structured-note space, not an interest rate swap form"),
    ("generator (zero register gold)", "swap option(s) (swaption synonym)", "phrase",
     ["ir.swap_option", "ir.swap_options"], r"swap options?\b", None,
     "zero register mentions under the synonym; the 'swaption' term carries the family's gold"),
    ("generator (zero register gold)", "treasury rate lock(s) (variant)", "phrase",
     ["ir.treasury_rate_lock", "ir.treasury_rate_locks"], r"treasury rate locks?\b", None,
     "variant surface of the treasury-lock family"),
    ("generator (zero register gold)", "rate lock(s) (generic IRLC surface)", "phrase",
     ["ir.rate_lock", "ir.rate_locks"], r"rate locks?\b", None,
     "generic surface over the IRLC family; context-bound under the generic-instruments rule"),
    ("generator (zero register gold)", "knock-out swap(s)", "phrase",
     ["ir.knockout_swap", "ir.knockout_swaps"], r"knock[- ]out swaps?", None,
     "exotic generator form named for the existence check"),
]

out_rows = []
for fam, form, kind, leaves, pat, priced, note in FORMS:
    m = mention(pat)
    et = sum(efts.get(l, 0) for l in leaves)
    ex = sum(exist.get(l, 0) for l in leaves)
    tranche_done = bool(exist)
    row = {
        "family": fam, "form": form, "kind": kind,
        "efts_leaves": ";".join(leaves),
        "efts_total_2001_2025": et if et else "",
        "efts_existence_tranche_total": ex if (ex or tranche_done) else (
            "pending" if any(l in TRANCHE for l in leaves) else ""),
        "register_mention_rows": sum(m.values()),
        "register_mention_ACTIVE": m["ACTIVE_YE"], "register_mention_INACTIVE": m["INACTIVE"],
        "register_mention_EXITED": m["EXITED_YE"], "register_mention_UNRESOLVED": m["UNRESOLVED"],
        "priced_basis": priced["basis"] if priced else "",
        "priced_docs_fired": priced.get("docs", "") if priced else "",
        "priced_panel_tp": priced.get("panel_tp", "") if priced else "",
        "priced_panel_fp": priced.get("panel_fp", "") if priced else "",
        "priced_register_fired_A": priced["reg_fired"][0] if priced else "",
        "priced_register_fired_I": priced["reg_fired"][1] if priced else "",
        "priced_register_fired_E": priced["reg_fired"][2] if priced else "",
        "note": note,
    }
    out_rows.append(row)

with open(HERE / "ir-form-satisfaction.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
    w.writeheader()
    for r in out_rows:
        w.writerow(r)
print(f"wrote {len(out_rows)} rows; register keys censused: {len(cur)}")
for r in out_rows:
    print(f"{r['family'][:26]:26s} {r['form'][:44]:44s} efts={r['efts_total_2001_2025'] or '-'} exist={r['efts_existence_tranche_total'] or '-'} reg={r['register_mention_rows']} (A{r['register_mention_ACTIVE']}/I{r['register_mention_INACTIVE']}/E{r['register_mention_EXITED']})")
