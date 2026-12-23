#!/usr/bin/env python3
"""
Step 1: Prior-Delta & Past-Work Regression Audit.
RETIRED as an entry point (see RETIRED_REASON); its static
feature-mapping record stands below as data.
"""

import sys

RETIRED_REASON = (
    "audit_delta_gaps is retired: its runtime inputs "
    "(production.feature_matrix.evaluate_filing_cascade, "
    "production.train_era_models.simulate_efts_leaves_on_record, "
    "tracks1_5_unified_pass.load_all_5class, "
    "production/artifacts/v1.2/manifest.json) exist only in the "
    "fork's workspace and were never landed; no landed surface "
    "carries them."
)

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


def main() -> int:
    print(f"[Step 1] RETIRED: {RETIRED_REASON}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
