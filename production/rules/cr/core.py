"""Guarantee, risk-participation, protection, and general credit derivative rules."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cr_v110_notional_risk_swap",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("notional", "risk", 6),
                ENear("value", "obligations", 6),
                ENear("credit", "swap", 6),
                EToken("{fy}"),
                EToken("hedges"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("no", "credit", 3), ENear("credit", "derivative", 2))
            ),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v74_rpa_m2_std",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("risk", "participation", 2),
                EToken("agreements"),
                EToken("{fy}"),
                EToken("hedged"),
                EToken("derivative"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),
            EFTSQuery(
                legs=(ENear("no", "risk", 2), ENear("participation", "agreements", 3))
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v71_rpa_guarantor_s1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("risk", "participation", 2),
                EToken("guarantor"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),
            EFTSQuery(
                legs=(ENear("no", "risk", 2), ENear("participation", "agreements", 3))
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("not", "material", 3),)),
            EFTSQuery(legs=(ENear("expired", "unexercised", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_p_cp_notamt_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit protection"),
                EPhrase("notional amount"),
                EToken("{fy}"),
                EToken("values"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("matured at the"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("reached maturity"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("net cash amount"), EToken("settled"))),
            EFTSQuery(legs=(EPhrase("terminated"), EPhrase("scheduled maturity"))),
            EFTSQuery(legs=(EPhrase("matured and settle"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("no credit default"),)),
            EFTSQuery(legs=(ENear("no", "credit", 3), ENear("credit", "swaps", 4))),
            EFTSQuery(legs=(EPhrase("no credit derivatives"),)),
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
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
            EFTSQuery(legs=(EPhrase("nonrecurring basis"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v123_adj_tr_notional",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("adjusted total return"),
                EPhrase("notional amounts"),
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
                    EPhrase("default swap spreads"),
                    ENear("credit", "spreads", 3),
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
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v160_cl_deriv_sfy2_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit linked"),
                EPhrase("derivative"),
                EToken("{fy}"),
                EToken("ineffective"),
            )
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v180_10_credit_exposures_otc_derivat",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit exposures"),
                EPhrase("otc derivative"),
                EToken("{fy}"),
            )
        ),
        neg=(
            (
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
                EFTSQuery(
                    legs=(
                        EPhrase("impact of counterparty"),
                        EPhrase("of counterparty credit"),
                        EPhrase("counterparty credit risk"),
                        ENear("impact", "risk", 4),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no longer was"),)),
                EFTSQuery(legs=(EPhrase("longer was party"),)),
                EFTSQuery(legs=(EPhrase("economically equivalent"),)),
            )
            + (EFTSQuery(legs=(EPhrase("hypothetical"),)),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_b_default_derivs_not_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("default", "derivatives", 6),
                EToken("notional"),
                EToken("{fy}"),
                EToken("designation"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(ENear("not", "credit", 3),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_w8_default_derivs_c3",
        risk_class="cr",
        pos=EFTSQuery(legs=(ENear("default", "derivatives", 4), EToken("{fy}"))),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(ENear("not", "credit", 3),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="cr_w8_prot_derivs_not_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("protection", "derivatives", 8),
                EToken("notional"),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(
                legs=(ENear("settled", "credit", 6), ENear("credit", "event", 3))
            ),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_cred_deri_sfas133_c5",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivatives", 4),
                ENear("sfas", "133", 2),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("not", "engage", 4),)),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="cr_defa_swap_sfas133_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(ENear("default", "swap", 2), ENear("sfas", "133", 2), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_defa_swap_bif_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(ENear("default", "swap", 2), EToken("bifurcated"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_retu_swap_bif_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swaps", 2),
                EToken("bifurcated"),
                EToken("{fy}"),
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
        rule_id="cr_g_cd_pl_crev_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivatives", 2),
                ENear("credit", "event", 2),
                EToken("{fy}"),
                EToken("designated"),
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
        rule_id="cr_g_cp_sg_not_c4",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(ENear("credit", "protection", 2), EToken("notional"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="cr_g_cd_pl_bif_c5",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivatives", 2),
                EToken("bifurcated"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="cr_g_cd_sg_bif_c3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivative", 2),
                EToken("bifurcated"),
                EToken("{fy}"),
                EToken("hedged"),
            )
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_3z_cd_sw_crev_purch_c2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "swap", 2),
                ENear("credit", "event", 2),
                EToken("purchased"),
                EToken("{fy}"),
                EToken("notional"),
                EToken("designation"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v180_01_credit_event_credit_derivati",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit event"),
                EPhrase("credit derivatives"),
                EToken("{fy}"),
                EToken("ineffective"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("settled", "credit", 6), ENear("credit", "event", 3))
            ),
            EFTSQuery(
                legs=(ENear("no", "credit", 3), ENear("credit", "derivatives", 2))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_sprd_lk_hedg",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("spread lock"),
                EToken("hedging"),
                EToken("{fy}"),
                EPhrase("table summarizes"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),
            EFTSQuery(
                legs=(ENear("no", "risk", 2), ENear("participation", "agreements", 3))
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_d2_swap_creating",
        risk_class="cr",
        pos=EFTSQuery(legs=(ENear("swap", "creating", 6), EToken("{fy}"))),
        neg=(EFTSQuery(legs=(ENear("does", "not", 2), EToken("use"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v26_ref_obl_swap",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("reference", "obligation", 2),
                EToken("referenced"),
                EToken("swap"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("no", "derivatives", 4),
                    EPhrase("held or"),
                    EToken("issued"),
                )
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_c_cd_not_fy8",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "notional", 8),
                EPhrase("credit derivative"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("designation"),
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
                    EPhrase("impact of counterparty"),
                    EPhrase("of counterparty credit"),
                    EPhrase("counterparty credit risk"),
                    ENear("impact", "risk", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_e_default_notional_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("default", "notional", 6),
                EPhrase("credit default"),
                EToken("swap"),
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
                    EPhrase("impact of counterparty"),
                    EPhrase("of counterparty credit"),
                    EPhrase("counterparty credit risk"),
                    ENear("impact", "risk", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("warrants rights contracts"),)),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v180_06_swaps_and_total_credit",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("swaps and total"),
                EToken("credit"),
                EToken("{fy}"),
                EToken("designation"),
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
        rule_id="cr_v134_cr_purch_emb_fy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit risk"),
                ENear("risk", "purchased", 8),
                ENear("purchased", "embedded", 8),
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
                    EPhrase("default swap spreads"),
                    ENear("credit", "spreads", 3),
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
                    EPhrase("counterparty credit risk"),
                    EPhrase("credit default swap"),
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
            EFTSQuery(
                legs=(
                    EPhrase("impact of counterparty"),
                    EPhrase("of counterparty credit"),
                    EPhrase("counterparty credit risk"),
                    ENear("impact", "risk", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v202_risk_part_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "value", 8, ordered=True),
                EPhrase("risk participation"),
                EToken("{fy}"),
                EToken("hedged"),
            ),
            or_series=(
                "credit",
                "notional",
                "swap",
                "swaps",
                "counterparty",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("terminate"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v202_cderiv_fv_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "value", 8, ordered=True),
                EPhrase("credit derivative"),
                EToken("{fy}"),
                EToken("designation"),
            ),
            or_series=("notional", "counterparty", "credit risk", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("redeemed"),)),
            EFTSQuery(legs=(ENear("were", "converted", 3),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v205_freest_cr_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "risk", 2, ordered=True),
                EPhrase("freestanding derivatives"),
                EToken("{fy}"),
            ),
            or_series=("counterparty", "exposure", "nominal", "notional", "swap"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v205_open_fwd_mh2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("open", "forward", 2, ordered=True),
                EPhrase("open forward contracts"),
                EToken("counterparty"),
                EToken("{fy}"),
            ),
            or_series=("settlement", "unrealized", "derivative", "credit"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EPhrase("clearing broker"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v325_fin_guar_notl_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("financial", "guarantee", 3),
                EPhrase("fair value"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("oci"),
            ),
            or_series=(
                "derivative",
                "credit",
                "default",
                "swap",
                "protection",
                "insurance",
            ),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v327_prot_purch_notl_m2",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("protection", "purchased", 2),
                EPhrase("notional"),
                EToken("{fy}"),
            ),
            or_series=(
                "credit",
                "default",
                "swap",
                "swaps",
                "cds",
                "derivative",
                "reference",
            ),
        ),
        neg=(EFTSQuery(legs=(ENear("settled", "credit", 8),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v334_rpa_not_ord_cmp",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("risk", "participation", 6, ordered=True),
                EPhrase("notional"),
                EToken("{fy}"),
            ),
            or_series=("swap", "swaps", "credit", "fair"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("not material"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v348 additions (CR unstuck after 4 flat releases) ---
    EFTSRule(
        rule_id="cr_v348_chfv_fin_guar",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="change in fair"),
                EPhrase(text="financial guarantee"),
                EToken(token="{fy}"),
                EToken("forwards"),
                EToken("sheet"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v348_carry_val_sub_int",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="carrying value"),
                EPhrase(text="subordinated interest"),
                EToken(token="{fy}"),
                EToken("unobservable"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v348_cred_guar_deriv",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="credit guarantee"),
                EToken(token="derivative"),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v349 additions (ENear-bridged sent_fy2 non-CDS/TRS) ---
    EFTSRule(
        rule_id="cr_v349_carry_amt_sub_ints",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("carrying", "amount", 3),
                ENear("subordinated", "interests", 3),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v349_chfv_guar_liab",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("change", "fair", 4),
                ENear("guarantee", "liability", 3),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v349_not_amt_loss_share",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("notional", "amount", 3),
                ENear("loss", "sharing", 3),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v351 addition (CR breaks 80% ALL R!) ---
    EFTSRule(
        rule_id="cr_v351_gain_ch_rpa_w8",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("gain", "change", 8, ordered=False),
                ENear("risk", "participation", 8, ordered=False),
                EToken(token="{fy}"),
                EToken("hedged"),
                EToken("notional"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v353 additions (DEV-FN mined deposit~collateral & guarantee~liability) ---
    EFTSRule(
        rule_id="cr_v353_guar_liab_mtm",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("guarantee", "liability", 6),
                ENear("mark", "market", 6, ordered=True),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v353_deposit_col_notional",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("deposit", "collateral", 6),
                EToken(token="notional"),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v355 addition (width 7-8 ENear x lifecycle cross-seed) ---
    EFTSRule(
        rule_id="cr_v355_guar_liab_w8_restruct",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("guarantee", "liability", 8),
                EToken(token="restructuring"),
                EToken(token="{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v358 additions (margin/collateral/netting + Auto-Steer enrichment) ---
    EFTSRule(
        rule_id="cr_v358_cr_def_w8_subord",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "default", 8),
                EToken(token="subordination"),
                EToken(token="{fy}"),
                EToken("hedges"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v359 additions (v358 winner cross-seed + clearing/margin/benchmark/ag) ---
    EFTSRule(
        rule_id="cr_v359_sub_i_w8_syndc",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("subordinated", "interest", 8),
                EToken(token="syndicated"),
                EToken(token="{fy}"),
                EToken("unrealized"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v359_loss_s_w8_elgcol",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("loss", "share", 8),
                ENear("eligible", "collateral", 4),
                EToken(token="{fy}"),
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
    # --- v360 additions (v359 winner cross-seed + currency/rate/metal/collateral) ---
    EFTSRule(
        rule_id="cr_v360_cr_sw_w8_jpy",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "swap", 8),
                EToken(token="jpy"),
                EToken(token="{fy}"),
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
    # --- v362 additions (CP 90%, CR 82%, EQ 75% ALL R milestone EXPAND) ---
    # --- v373 additions (structural pre-2009 CDO/CDS ordered EXPAND) ---
    EFTSRule(
        rule_id="cr_v373_cdo_cds_str",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "default", 4, ordered=True),
                EToken(token="cdo"),
                EToken(token="{fy}"),
                EToken("values"),
            ),
            or_series=(
                "credit default",
                "credit derivative",
                "cds",
                "total return",
                "protection",
                "swap",
                "swaps",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="possible"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v376 additions (first CR {fy_p1} pin + mark-to-market cross-seed EXPAND) ---
    EFTSRule(
        rule_id="cr_v376_cds_mtm_p1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken(token="cds"),
                EPhrase("mark to market"),
                EToken(token="{fy_p1}"),
                EToken("ineffective"),
            ),
            or_series=(
                "credit default",
                "credit derivative",
                "cds",
                "total return",
                "protection",
                "swap",
                "swaps",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken(token="subsequent"),), or_series=()),
            EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v418 EXPAND: Gate-10-composed zero-bleed CR rules ---
    EFTSRule(
        rule_id="cr_v418_cred_cont_subo_guar_fy_p1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "contracts", 4),
                EToken("subordination"),
                EToken("guarantees"),
                EPhrase("credit risk"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "credit",
                "cds",
                "default",
                "trs",
                "swap",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v422 EXPAND: Gate-10-composed zero-bleed CR rules ---
    EFTSRule(
        rule_id="cr_v422_part_nett_inde_fy_p1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("index swap"),
                EToken("participation"),
                EToken("netting"),
                EToken("{fy_p1}"),
                EToken("collar"),
            ),
            or_series=("default", "cds"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v432 EXPAND: Gate-10-composed zero-bleed CR rules ---
    EFTSRule(
        rule_id="cr_v432_bask_mort_cred_fy_p1",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit derivatives"),
                EToken("basket"),
                EToken("mortgage"),
                EToken("{fy_p1}"),
            ),
            or_series=("swap", "swaps", "cds", "derivative", "derivatives", "hedge"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v438 EXPAND: sent_pos wider ENear(w=6) 3-leg zero-bleed CR rule ---
    EFTSRule(
        rule_id="cr_v438_cdo_dura_creder_w6",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "derivatives", 6),
                EToken("cdo"),
                EToken("duration"),
                EToken("mark"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v440 EXPAND: sent_pos wider ENear(w=8) 3-leg zero-bleed CR rule ---
    EFTSRule(
        rule_id="cr_v440_auct_conc_creeve_w8",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("credit", "event", 8),
                EToken("auction"),
                EToken("concentration"),
                EToken("sheets"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v446 EXPAND: exact phrase sent_pos 3-leg zero-bleed CR rule ---
    EFTSRule(
        rule_id="cr_v446_notion_bask_tran",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("notional amount of"),
                EToken("basket"),
                EToken("tranche"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v448 EXPAND: exact phrase (notional amount of) sent_pos 3-leg zero-bleed CR rule ---
    EFTSRule(
        rule_id="cr_v448_notion_tran_synt",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("notional amount of"),
                EToken("tranches"),
                EToken("synthetic"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v449 EXPAND (gen2 CR 8->9 recovery, mh=2, HF +0/+0 zero bleed, solo_tp=20) ---
    EFTSRule(
        rule_id="cr_v449_cred_der_bif_sec",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit derivatives"),
                EToken("bifurcated"),
                EToken("securitized"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v454 EXPAND: sibling accounting phrase (unobservable inputs) zero-bleed CR rule ---
    EFTSRule(
        rule_id="cr_v454_unobse_bask_tran",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("unobservable inputs"),
                EToken("basket"),
                EToken("tranche"),
                EToken("{fy}"),
            ),
            or_series=("credit", "cds", "derivative", "derivatives", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="strong",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v462 EXPAND: fresh CR anchor pivot (credit derivatives, credit spread, min_hits=1) ---
    EFTSRule(
        rule_id="cr_v496_ep_trs_earn_mont",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="total return swap"),
                EToken("earnout"),
                EToken("monte"),
                EToken("{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "derivatives", "cds"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v500_ep_der__nova_call",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="derivative contract"),
                EToken("novation"),
                EToken("callable"),
                EToken("{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "derivatives", "cds"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
