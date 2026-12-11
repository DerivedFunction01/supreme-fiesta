#!/usr/bin/env python3
"""Build harvest/query-register.csv — the standing query register.

Owner direction (2026-11-30): "I want to know what is being queried" —
every counted leaf published as leaf id -> literal EFTS query expression
-> family/class/role, with its standing. The form columns carry the
owner's phrase-first refinement (SPEC s7): a leaf's form states phrase
(exact phrase leaf - the construction is contiguous) or NEAR(w) (the
list fallback for the interrupted construction, its width pricing the
interruption); a NEAR leaf standing where the construction is
contiguous reads as a defect on the register's face. Sources, in precedence order:
harvest/build_leaves.py (the leaf list of record), the repo's tranche
files (the owning lanes' current role/classification marks), then the
venue job leaf files. Standing is read from build_leaves' marking sets and the leaf's
role; the cascade column carries the SPEC s7 companion rule (a leaf
whose form only proves a phrase exists is context/population, never a
cascade leaf). Rerun after every counts merge.

Levels marks (PHRASE-LOCK-PLAN levels form, owner 2026-11-30): every
leaf carries a track — precision (the phrase-lock sets and the cascade
material) or recall (variety-draw and stage-supply populations, which
lock nothing in and are never priced as cascade material). A precision
composition carries its level once lane 13 admits it on its residue
price; the level enters through LEVELS below, keyed by leaf id, and
renders as a prefix on the cascade column. No level is admitted until
lane 13's classification lands — the dict stands empty by design.
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "harvest"))
import build_leaves

JOBS = str(_binding_root("workhorse_root") / "pipeline" / "venue" / "adapters" / "local" / "jobs")

by_id = {}
def add(leaf, origin):
    lid = leaf.get("id")
    if lid and lid not in by_id:
        by_id[lid] = (leaf, origin)

for leaf in build_leaves.LEAVES:
    add(leaf, "leaf-list")
for p in sorted(glob.glob(os.path.join(ROOT, "pricing/*.json"))) + sorted(glob.glob(os.path.join(ROOT, "mining/*.json"))):
    try:
        data = json.load(open(p))
    except Exception:
        continue
    rows = data if isinstance(data, list) else data.get("leaves", [])
    for leaf in rows:
        if isinstance(leaf, dict):
            add(leaf, "file:" + os.path.basename(p))
for p in sorted(glob.glob(os.path.join(JOBS, "derivative-efts-counts-*/leaves.json"))):
    try:
        data = json.load(open(p))
    except Exception:
        continue
    for leaf in (data if isinstance(data, list) else data.get("leaves", [])):
        add(leaf, "job:" + os.path.basename(os.path.dirname(p)))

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
    # lane 10 classification (yield account 1effcb9): context/population,
    # never cascade
    "term.t1.ir_swap_december": ("standing", "context/population"),
    "term.t1.gen_discontinued_hedge": ("standing", "context/population"),
    "term.t1.ir_payoff_swap": ("standing", "context/population"),
    # lane 10 unmarked six (corrections record f8ffd83): priced standings
    # struck; anchored re-runs staged as termntR
    "term.t1.gen_expired_unexercised": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    "term.t1.gen_terminated_outstanding": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    "term.t1.gen_reclassified_discontinued": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    "term.t1.gen_settled_cash": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    "term.t1.ir_rights_exercised": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    "term.t1.eq_repurchase_completed": ("unmarked", "ineligible - unmarked; anchored re-run staged"),
    # lane 05 classification (pricing/fx-near-tranche1.md): the bare-token
    # dollar pairs are mention compositions - context/population as
    # leaves, cascade only in composition with a usage/activity leg
    "fx.nt1_dollar_near15_forwards": ("standing", "context/population"),
    "fx.nt1_dollar_near15_swaps": ("standing", "context/population"),
}

# lane 10 classification (1effcb9): every anchor x closure-verb NEAR pair
# in tranches 1/2 and the anchored re-runs is a cascade candidate in the
# closure-leg role.
# lane 07 classification (tranche 1 record's classification section;
# tranche 1b record's Staging classification section): per-tuple marks.
LANE07_CASCADE = {
    "pos-entered-swap": "cascade candidate (lane 07 classification)",
    "pos-entered-swaps": "cascade candidate (lane 07 classification)",
    "pos-notional-amount": "context/population",
    "pos-purchase-grain": "cascade candidate (lane 07 classification)",
    "pos-swap-effect": "cascade candidate (lane 07 classification)",
    "exit-swaps-terminated": "cascade candidate (lane 07 classification)",
    "exit-swaps-settled": "cascade candidate (lane 07 classification)",
    "exit-swap-matured": "cascade candidate (lane 07 classification)",
    "pos-swaps-outstanding": "context/population",
    "pos-forwards-outstanding": "context/population",
    "nil-no-irs-agreements": "context/population",
    "nil-no-swaps-closedbook": "context/population",
    "nil-list-contracts-outstanding": "context/population",
    "nil-no-options": "context/population",
    "nil-derivative-outstanding": "context/population",
    "practice-time-swaps": "context/population",
    "practice-time-forwards": "context/population",
    "practice-periodically-forward": "context/population",
    "practice-may-swaps": "context/population",
}

def lane14_cascade(leaf):
    # lane 14 restaging (2026-11-30): the generation tranche's forms are
    # mention-finding populations entire - context/population, never
    # cascade candidates as composed
    if leaf.get("source") == "gen-tranche1-lane14":
        return "context/population"
    return None

def lane10_cascade(leaf):
    lid = leaf["id"]
    if lid.startswith(("term.t1.", "term.t2.", "term.t1r.", "term.t2r.")) and leaf.get("kind") == "near":
        return "cascade candidate (closure-leg role, lane 10 classification)"
    return None

# Track derivation (levels form): recall = variety-draw / stage-supply
# sources — mining supply, the vocabulary-intake draw, the owner's tail
# and exotic probes, and the growth/discovery families as they count.
# Everything else is precision track. Owning seats correct their own
# sources' marks here.
RECALL_SOURCES = {"mined", "vocab-intake-1130", "owner-tail-search", "owner-exotic-check"}
RECALL_PREFIXES = ("growth", "disc", "grw", "g5")

def track(leaf):
    src = leaf.get("source", "")
    if src in RECALL_SOURCES or src.startswith(RECALL_PREFIXES):
        return "recall"
    return "precision"

# Level admissions (lane 13, on residue price): leaf id -> level number.
# Entered as classifications land; the level renders on the cascade
# column. Empty until the first admission.
LEVELS = {}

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
    c10 = lane10_cascade(leaf)
    if c10:
        return c10
    c14 = lane14_cascade(leaf)
    if c14:
        return c14
    if leaf["id"] in LANE07_CASCADE:
        return LANE07_CASCADE[leaf["id"]]
    if leaf.get("role") == "context":
        return "context/population"
    return "cascade-eligible (role of record; owning lane's classification governs composition)"

import re
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

def form_mark(leaf):
    kind = leaf.get("kind", "")
    if kind == "phrase":
        return "phrase", "contiguous construction - exact phrase leaf"
    if kind == "term":
        return "term", "bare term leaf"
    if kind == "near":
        m = re.search(r"NEAR\((\d+)\)", leaf.get("query", ""))
        w = m.group(1) if m else "?"
        return f"NEAR({w})", "interrupted construction - width prices the interruption"
    return kind, ""

rows, missing = [], []
for lid in sorted(master):
    if lid not in by_id:
        missing.append(lid)
        rows.append([lid, "", "", "", "", "", "standing", "query not recovered at register build", "", "", "precision"])
        continue
    leaf, origin = by_id[lid]
    st = standing(leaf)
    fm, fb = form_mark(leaf)
    casc = cascade(leaf, st)
    if lid in LEVELS:
        casc = f"level {LEVELS[lid]} · {casc}"
    rows.append([lid, leaf.get("query", ""), leaf.get("class", ""), leaf.get("kind", ""),
                 leaf.get("source", ""), leaf.get("role", ""), st, casc, fm, fb, track(leaf)])

out = os.path.join(ROOT, "harvest/query-register.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["leaf_id", "query", "class", "kind", "family_source", "role", "standing", "cascade", "form", "form_basis", "track"])
    w.writerows(rows)
print(f"register: {len(rows)} counted leaves; queries recovered {len(rows) - len(missing)}; unrecovered {len(missing)}: {missing[:10]}")
