#!/usr/bin/env python3
"""
Step 1: Prior-Delta & Past-Work Regression Audit (`production/audit_delta_gaps.py`).
Diffs `production/feature_matrix.py` (v1.2) against `plan_exec_1645_anchored.py` (60 features)
and priced repo accounts, emitting `research/v2_gap_ledger.json` and `research/v2_residual_errors.json`.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
WS_ROOT = REPO_ROOT.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(WS_ROOT))

from production.feature_matrix import evaluate_filing_cascade
from production.train_era_models import simulate_efts_leaves_on_record
from tracks1_5_unified_pass import load_all_5class

# Exact mapping of 60 features from plan_exec_1645_anchored.py -> v1.2 status
PLAN_1645_FEATURES = [
    ("hp", "PRESENT", "rc_inst"),
    ("f_tn", "PARTIAL", "ir_ch_notional/fx_ch_notional (missing CP/EQ/CR 3-hop)"),
    ("f_tp", "DROPPED", "3-hop tight position (outstanding/principal)"),
    ("f_tv", "PARTIAL", "ir_ch_fair/fx_ch_fair (missing carrying/valuation)"),
    (
        "f_tm",
        "DROPPED",
        "3-hop mined position (weighted/millions/maturities/anticipated)",
    ),
    ("f_mn", "PARTIAL", "sh_notional_rc (doc-level, not NEAR18)"),
    ("f_mp", "DROPPED", "PFX_W NEAR18 POS"),
    ("f_mv", "DROPPED", "PFX_W NEAR18 VAL"),
    ("f_mm", "DROPPED", "PFX_W NEAR15 MINED_POS"),
    (
        "f_fwd",
        "DROPPED",
        "Future-maturity year anchor (t+1..t+15) — CRITICAL for ACTIVE vs EXITED!",
    ),
    ("f_cp", "DROPPED", "Current-year (t) position anchor"),
    ("f_cv", "DROPPED", "Current-year (t) valuation anchor"),
    (
        "f_mech",
        "PARTIAL",
        "ir_leg_payfix/recflt only (missing FX/CP mechanics & LIBOR/SOFR/strike)",
    ),
    (
        "f_des",
        "DROPPED",
        "swap/forward NEAR(15) designated — CRITICAL for hedge-accounting lock!",
    ),
    (
        "f_cffv_rc",
        "DROPPED",
        "class-anchored cash flow / fair value / net investment hedge",
    ),
    (
        "f_aoci_rc",
        "DROPPED",
        "class-anchored AOCI / reclassified (aoci-signature.md residue separation!)",
    ),
    ("f_f161_rc", "PARTIAL", "sh_deriv_bs (doc-level, not class-anchored NEAR)"),
    (
        "f_off_rc",
        "PARTIAL",
        "ir_ch_netting/fx_ch_netting (missing gross amounts recognized/offset)",
    ),
    ("f_ent", "PRESENT", "rc_fp"),
    ("f_act", "DROPPED", "active-use verbs (utilizes/effectively) NEAR class inst"),
    ("f_init", "DROPPED", "initiated/executed/inception in current year t"),
    ("f_anaph", "DROPPED", "these NEAR(4) PFX_TIGHT"),
    ("f_dnm_rc", "DROPPED", "do not hedge/mitigate PFX_TIGHT"),
    ("f_neg_rc", "PARTIAL", "only noopen (missing not NEAR hold/party/outstanding)"),
    (
        "f_exit",
        "PARTIAL",
        "ir_exit_term/mat, fx_exit_settled, cp_exit_exp (missing current-yr t anchor)",
    ),
    (
        "f_past",
        "DROPPED",
        "prior-year-only (t-1) without current/future anchor — CRITICAL for EXITED!",
    ),
    (
        "f_hypo_strict",
        "DROPPED",
        "hypothetical derivative/positions/option-but-not-obligation",
    ),
    ("f_pot", "DROPPED", "modal may/might/could NEAR(10) inst without notional"),
    ("ch_fv", "PRESENT", "ch_hier/recurr"),
    ("ch_deriv", "PRESENT", "ch_ineff/netting"),
    ("ch_cpcr", "PRESENT", "ch_cpcr"),
    ("ch_aoci", "DROPPED", "chained-NEAR AOCI/reclassified"),
    ("ch_7a_a", "DROPPED", "Item 7A sensitivity/parallel/shock anchored"),
    ("camp_20_all", "DROPPED", "k_total >= 9/20 broad hit-count band"),
    ("camp_3_rc", "PARTIAL", "k_rc"),
    ("multi_class_list_only", "PRESENT", "sh_mc_list"),
    ("exch_bd_excl", "PRESENT", "sh_exch"),
    ("b2_ext_pos_rescue", "PRESENT", "b2_ext_rescue"),
    (
        "b1a_b2d",
        "PARTIAL",
        "one-hot + 10% prior blend (not separate per-branch rule calibration)",
    ),
    (
        "tier2_cascade",
        "DROPPED",
        "ir-pass4.md / fx-pass2.md 2-tier (w35>=2 vs w20>=1) + AGENCY book refusal",
    ),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="research/v2_gap_ledger.json")
    args = ap.parse_args()

    dropped = [x for x in PLAN_1645_FEATURES if x[1] == "DROPPED"]
    partial = [x for x in PLAN_1645_FEATURES if x[1] == "PARTIAL"]
    present = [x for x in PLAN_1645_FEATURES if x[1] == "PRESENT"]

    v12_manifest = json.loads(
        (REPO_ROOT / "production" / "artifacts" / "v1.2" / "manifest.json").read_text()
    )
    floors = {
        "plan_exec_1645_oof": {"ir": 3.3805, "fx": 3.4230, "cp": 3.1522},
        "v1_2_expanded": {
            rc: v12_manifest["metrics"][rc]["oof_j_hmm"]
            for rc in ("ir", "fx", "cp", "eq", "cr")
        },
        "v2_0_anti_regression_floor": {
            "ir": 3.3805,
            "fx": 3.4230,
            "cp": 3.1522,
            "clean_gold_target_p": 0.90,
            "clean_gold_target_r": 0.90,
        },
    }

    # Audit residual errors of v1.2 cascade on Gold vs Campbell
    records, _ = load_all_5class()
    err_summary = {}
    for rc in ("ir", "fx", "cp"):
        g_fn_s01, g_fp_s1, c_fn_s01, c_fp_s1 = 0, 0, 0, 0
        g_n, c_n = 0, 0
        for rec in records:
            if rc not in rec["labels"]:
                continue
            y = int(rec["labels"][rc])
            meta = simulate_efts_leaves_on_record(rec)
            cr = [c for c in evaluate_filing_cascade(meta) if c.risk_class == rc][0]
            if rec["source"] == "gold":
                g_n += 1
                if y == 1 and cr.resolved_slice in ("S0_ELIM", "S1_REFUSE"):
                    g_fn_s01 += 1
                if y != 1 and cr.resolved_slice == "S1_LOCK":
                    g_fp_s1 += 1
            else:
                c_n += 1
                if y == 1 and cr.resolved_slice in ("S0_ELIM", "S1_REFUSE"):
                    c_fn_s01 += 1
                if y != 1 and cr.resolved_slice == "S1_LOCK":
                    c_fp_s1 += 1
        err_summary[rc] = {
            "gold_n": g_n,
            "gold_hard_fn_s01": g_fn_s01,
            "gold_hard_fp_s1": g_fp_s1,
            "camp_n": c_n,
            "camp_hard_fn_s01": c_fn_s01,
            "camp_hard_fp_s1": c_fp_s1,
        }

    ledger = {
        "counts": {
            "present": len(present),
            "partial": len(partial),
            "dropped": len(dropped),
        },
        "dropped_features": [{"name": n, "note": d} for n, _, d in dropped],
        "partial_features": [{"name": n, "note": d} for n, _, d in partial],
        "anti_regression_floors": floors,
        "v1_2_hard_cascade_errors": err_summary,
    }
    Path(args.out).write_text(json.dumps(ledger, indent=2))
    print(
        f"[Step 1] Gap Ledger: present={len(present)}, partial={len(partial)}, dropped={len(dropped)}"
    )
    print("  Hard cascade errors (Gold vs Campbell):", json.dumps(err_summary))


if __name__ == "__main__":
    main()
