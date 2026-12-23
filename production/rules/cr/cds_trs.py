"""Credit default swap (CDS), total return swap (TRS), and credit-linked rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_03,
    SHARED_NEG_10,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cr_v142_trs_pot_swap",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swaps", 6),
                ENear("potential", "swap", 6),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=SHARED_NEG_10,
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v131_cdss_written_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "written", 8),
                EPhrase("credit default swaps"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no credit default"),)),
            EFTSQuery(legs=(EPhrase("no credit derivatives"),)),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any credit"),
                    ENear("did", "credit", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any credit"),
                    ENear("did", "credit", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any credit"),
                    ENear("not", "credit", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("swap execution facility"),)),
            EFTSQuery(
                legs=(
                    EPhrase("normal purchases and"),
                    EPhrase("purchases and normal"),
                    EPhrase("and normal sales"),
                    ENear("normal", "sales", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("credit default swap"),
                    EPhrase("default swap valuation"),
                    ENear("credit", "valuation", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("cumulative total return"),
                    EPhrase("total return assuming"),
                    ENear("cumulative", "assuming", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("tax credit investment"),)),
            EFTSQuery(
                legs=(
                    EPhrase("senior secured credit"),
                    EPhrase("secured credit facilities"),
                    ENear("senior", "facilities", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("off balance sheet"),
                    EPhrase("balance sheet arrangements"),
                    EPhrase("sheet arrangements and"),
                    EPhrase("arrangements and include"),
                    EPhrase("and include commitments"),
                    ENear("off", "commitments", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("new products such"),
                    EPhrase("products such as"),
                    EPhrase("such as credit"),
                    EPhrase("as credit derivatives"),
                    ENear("new", "derivatives", 5),
                )
            ),
            EFTSQuery(legs=(EPhrase("no longer was"),)),
            EFTSQuery(legs=(EPhrase("longer was party"),)),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_c_cds2_mil_n8",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("derivatives", "million", 8),
                EPhrase("credit derivatives"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("cumulative total return"),
                    EPhrase("total return assuming"),
                    ENear("cumulative", "assuming", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("credit default swap"),
                    EPhrase("default swap valuation"),
                    ENear("credit", "valuation", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("commercial banking customers"),)),
            EFTSQuery(legs=(EPhrase("tax credit investment"),)),
            EFTSQuery(
                legs=(
                    EPhrase("senior secured credit"),
                    EPhrase("secured credit facilities"),
                    ENear("senior", "facilities", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("off balance sheet"),
                    EPhrase("balance sheet arrangements"),
                    EPhrase("sheet arrangements and"),
                    EPhrase("arrangements and include"),
                    EPhrase("and include commitments"),
                    ENear("off", "commitments", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("new products such"),
                    EPhrase("products such as"),
                    EPhrase("such as credit"),
                    EPhrase("as credit derivatives"),
                    ENear("new", "derivatives", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("transfer credit default"),
                    EPhrase("credit default risk"),
                    EPhrase("default risk on"),
                    EPhrase("risk on mortgage"),
                    EPhrase("on mortgage loans"),
                    ENear("transfer", "loans", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("banks and investment"),
                    EPhrase("and investment firms"),
                    ENear("banks", "firms", 3),
                )
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_m_trs_sg_refg_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return swap"),
                EToken("referencing"),
                EToken("{fy}"),
                EToken("hedged"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_g_cp_sg_cds_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(ENear("credit", "protection", 2), EToken("cds"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_3z_trs_sg_trs_spr_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swap", 2),
                EToken("trs"),
                EToken("spread"),
                EToken("{fy}"),
                EToken("unobservable"),
            )
        ),
        neg=(() + (EFTSQuery(legs=(ENear("not", "use", 2), EToken("derivative"))),)),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_3z_trs_pl_emb_spr_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swaps", 2),
                EToken("embedded"),
                EToken("spread"),
                EToken("{fy}"),
                EToken("hedges"),
                EToken("ineffective"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_g_trs_sg_sfas133_c1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(ENear("return", "swap", 2), ENear("sfas", "133", 2), EToken("{fy}"))
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "credit", 3), ENear("credit", "derivatives", 2))
            ),
            EFTSQuery(legs=(ENear("not", "credit", 3),)),
            EFTSQuery(legs=(ENear("no", "credit", 3),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_trs_prot",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return swap"),
                EPhrase("credit protection"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "credit", 3), ENear("credit", "derivatives", 2))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_m16_cdss_crev_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("default", "swaps", 2),
                ENear("credit", "event", 2),
                EToken("{fy}"),
                EToken("notional"),
                EToken("unobservable"),
            )
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v26_trs_thou_deriv",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swaps", 4),
                ENear("thousands", "derivatives", 6),
                EToken("{fy}"),
                EToken("ineffectiveness"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "credit", 3), ENear("credit", "derivatives", 2))
            ),
            EFTSQuery(
                legs=(ENear("not", "hold", 5), ENear("credit", "derivatives", 2))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v27_cd_indices_cds",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "indices", 4),
                ENear("credit", "default", 3),
                ENear("default", "swaps", 2),
                EToken("{fy}"),
                EToken("values"),
            )
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v201_cds_fv_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "value", 8, ordered=True),
                EPhrase("credit default"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "notional",
                "protection",
                "counterparty",
                "credit risk",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("reached maturity"),)),
            EFTSQuery(legs=(EToken("settled"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("collateralized"),)),
            EFTSQuery(legs=(EToken("terminate"),)),
            EFTSQuery(legs=(EToken(token="discontinued"),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v204_cds_protection_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "default", 2, ordered=True),
                EPhrase("credit default swap"),
                EPhrase("purchased protection"),
                EToken("{fy}"),
            ),
            or_series=("notional", "counterparty", "reference", "spread", "hedging"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("matured"),)),
            EFTSQuery(legs=(EPhrase("held no"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v214_cds_prod_gen2_ord",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken("credit"),
                ENear("credit", "product", 3),
                EPhrase("credit default swaps"),
                EToken("{fy}"),
            ),
            or_series=(
                "securitizations",
                "notional amount",
                "fair value",
                "counterparty",
                "gross assets",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no credit"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v305_cred_linked_margin_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit linked"),
                EToken("margin"),
                EToken("{fy}"),
                EToken("record"),
                EToken("settle"),
            ),
            or_series=(
                "credit",
                "linked",
                "margin",
                "collateral",
                "derivative",
                "swap",
                "default",
                "note",
            ),
        ),
        neg=SHARED_NEG_03,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v306_cdss_fas133_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(EPhrase("credit default swaps"), EPhrase("fas 133"), EToken("{fy}")),
            or_series=(
                "credit",
                "default",
                "swaps",
                "swap",
                "fas",
                "133",
                "derivative",
                "fair",
            ),
        ),
        neg=SHARED_NEG_03,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v306_cdss_sfas161_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(EPhrase("credit default swaps"), EPhrase("sfas 161"), EToken("{fy}")),
            or_series=(
                "credit",
                "default",
                "swaps",
                "swap",
                "sfas",
                "161",
                "derivative",
                "fair",
            ),
        ),
        neg=SHARED_NEG_03,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v316_nr_cds_notl_level_3_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("cds", "notional", 5),
                EPhrase("level 3"),
                EToken("{fy}"),
                EToken("values"),
            ),
            or_series=(
                "cds",
                "notional",
                "level",
                "credit",
                "default",
                "swap",
                "derivative",
                "fair",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v343 additions ---
    EFTSRule(
        rule_id="cr_v343_carry_val_cderiv",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="carrying value"),
                EPhrase(text="credit derivative"),
                EToken(token="{fy}"),
                EToken("hedged"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v343_notional_val_trs",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="notional value"),
                EPhrase(text="total return swap"),
                EToken(token="{fy}"),
                EToken("hedged"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v348 addition ---
    # --- v402 EXPAND: Gate-10-compliant {fy_p1}-anchored zero-bleed CR CDS/ISDA rule (1527590/2018 DEV) ---
    EFTSRule(
        rule_id="cr_v402_cds_isda_fyp1_prime_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("default swap"),
                EToken("isda"),
                EToken("{fy_p1}"),
                EToken("prime"),
                EToken("notional"),
            ),
            or_series=("cds", "credit default", "default swap"),
        ),
        neg=SHARED_NEG_02[:6],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v412_cred_deri_cds_fy_p1_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivatives", 2),
                EToken("cds"),
                EPhrase("credit default"),
                EToken("{fy_p1}"),
                EToken("values"),
            ),
            or_series=("credit", "default", "swap", "swaps", "protection"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v414 EXPAND: Gate-10-composed zero-bleed CR rule (ALL +2/+0, CIK 1013871) ---
    EFTSRule(
        rule_id="cr_v414_cred_cont_secur_fy_p1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "contract", 3),
                EToken("securitization"),
                EPhrase("credit exposure"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "credit",
                "default",
                "swap",
                "swaps",
                "protection",
                "cds",
                "derivative",
            ),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v575_total_re_obl_spr_amo_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="total return swaps"),
                EToken("obligor"),
                EToken("spread"),
                EToken("amortized"),
                EToken("{fy}"),
            ),
            or_series=(
                "credit",
                "default",
                "swap",
                "swaps",
                "protection",
                "derivative",
                "derivatives",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v600 EXPAND (CR +1 DEV TP / +0 FP) ---
    EFTSRule(
        rule_id="cr_v600_cr_deriv_sens_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit derivatives"),
                EPhrase("sensitivity analysis"),
                EToken("{fy}"),
            ),
            or_series=(
                "credit",
                "default",
                "swap",
                "swaps",
                "protection",
                "cds",
                "derivative",
                "derivatives",
                "guarantee",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v602 EXPAND (CR +1 OOS TP / +0 FP) ---
    EFTSRule(
        rule_id="cr_v602_rpa_near_aoci_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("participation", "derivative", 6, False),
                EPhrase("risk participation"),
                EToken("aoci"),
                EToken("{fy}"),
            ),
            or_series=(
                "credit",
                "default",
                "cds",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
                "protection",
                "counterparty",
                "reference",
                "obligation",
                "notional",
                "spread",
                "index",
                "cdx",
                "itrx",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v644 EXPAND (CR +1 OOS TP / +0 FP) ---
    EFTSRule(
        rule_id="cr_v644_cds_single_name_ref_ent",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(EPhrase("credit default"), EToken("swap"), EToken("{fy}")),
            or_series=("single name", "reference entity"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
]
