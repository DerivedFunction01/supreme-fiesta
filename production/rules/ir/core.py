"""General and modern interest-rate derivative rules."""

from production.rules.common import (
    SHARED_NEG_03,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="ir_v107_int_mat_unrl",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("interest", "maturity", 4),
                ENear("contracts", "unrealized", 4),
                EToken("swap"),
                EToken("{fy}"),
                EToken("loans"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_g81_mort_loan_comm_deriv",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("mortgage loan commitments"),
                EPhrase("derivative accounting"),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("no", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no swaps outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
        ),
        local_neg_win=12,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v72_irs_fix_flt_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fixed", "floating", 4),
                ENear("notional", "amount", 2),
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
                EToken("settled"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "swap", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_c_irs_fix_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                ENear("swap", "fixed", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(
                        ENear("speculative", "derivative", 6),
                        ENear("without", "derivative", 6),
                    )
                ),
                EFTSQuery(
                    legs=(ENear("without", "swap", 6), ENear("repaid", "interest", 6))
                ),
                EFTSQuery(
                    legs=(ENear("not", "derivative", 6), ENear("without", "swap", 6))
                ),
                EFTSQuery(legs=(EPhrase("future litigation may"),)),
                EFTSQuery(legs=(EPhrase("terminated its interest"),)),
                EFTSQuery(legs=(EPhrase("investment policy for"),)),
                EFTSQuery(legs=(EPhrase("would terminate and"),)),
                EFTSQuery(legs=(EPhrase("would have expired"),)),
                EFTSQuery(legs=(EPhrase("without using cash"),)),
                EFTSQuery(legs=(EPhrase("vested employee stock"),)),
                EFTSQuery(legs=(EPhrase("markets could lead"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("did not hold"),
                        EPhrase("not hold any"),
                        EPhrase("hold any interest"),
                        EPhrase("any interest rate"),
                        ENear("did", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate cap"),
                        ENear("no", "cap", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("had no interest"),
                        EPhrase("no interest rate"),
                        ENear("had", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not party to"),
                        EPhrase("party to any"),
                        EPhrase("to any interest"),
                        EPhrase("any interest rate"),
                        ENear("not", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not enter"),
                        EPhrase("not enter into"),
                        EPhrase("enter into any"),
                        EPhrase("into any interest"),
                        EPhrase("any interest rate"),
                        ENear("did", "rate", 6),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("terminated all interest"),
                        EPhrase("all interest rate"),
                        ENear("terminated", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no open interest"),
                        EPhrase("open interest rate"),
                        ENear("no", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not use interest"),
                        EPhrase("use interest rate"),
                        ENear("not", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no swap agreements"),
                        EPhrase("swap agreements outstanding"),
                        ENear("no", "outstanding", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("zero interest rate"),
                        EPhrase("interest rate swaps"),
                        ENear("zero", "swaps", 3),
                    )
                ),
                EFTSQuery(
                    legs=(EPhrase("not designate any"), EPhrase("interest rate"))
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not hold"),
                        EPhrase("not hold any"),
                        EPhrase("hold any open"),
                        ENear("did", "open", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not hold any"),
                        EPhrase("hold any interest"),
                        EPhrase("any interest rate"),
                        ENear("not", "rate", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no outstanding interest"),
                        EPhrase("outstanding interest rate"),
                        ENear("no", "rate", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("management activities may"),
                        EPhrase("activities may include"),
                        ENear("management", "include", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("client service"),)),
                EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
                EFTSQuery(legs=(EPhrase("option loans will"),)),
                EFTSQuery(legs=(EPhrase("terminated effective"),)),
                EFTSQuery(legs=(EPhrase("terminating in"),)),
                EFTSQuery(legs=(ENear("swaps", "settled", 4),)),
                EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
                EFTSQuery(legs=(ENear("expired", "unexercised", 4),)),
                EFTSQuery(legs=(ENear("had", "expired", 3),)),
                EFTSQuery(legs=(ENear("notes", "repaid", 4),)),
                EFTSQuery(legs=(ENear("rate", "settled", 5),)),
                EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
                EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
                EFTSQuery(legs=(ENear("rate", "matured", 5),)),
                EFTSQuery(legs=(ENear("loan", "settled", 5),)),
                EFTSQuery(legs=(EToken("canceled"),)),
                EFTSQuery(legs=(ENear("prior", "year", 2), EToken("expired"))),
                EFTSQuery(legs=(ENear("were", "repaid", 3),), or_series=()),
                EFTSQuery(legs=(EPhrase("did not have"),), or_series=()),
            )
            + (
                EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
                EFTSQuery(legs=(EPhrase("was terminated"),)),
            )
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v225_eb18_16_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("efforts forward"), EToken("{fy}"), EToken("collateral"))
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate cap"),
                    ENear("no", "cap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no interest"),
                    EPhrase("no interest rate"),
                    ENear("had", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all interest"),
                    EPhrase("all interest rate"),
                    ENear("terminated", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no open interest"),
                    EPhrase("open interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use interest"),
                    EPhrase("use interest rate"),
                    ENear("not", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no swap agreements"),
                    EPhrase("swap agreements outstanding"),
                    ENear("no", "outstanding", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("zero interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("zero", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any open"),
                    ENear("did", "open", 4),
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
        rule_id="ir_m_interest_rate_hedge_fy_c3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate hedge"),
                EToken("{fy}"),
                EToken("share"),
                EToken("expire"),
                EToken("notional"),
                EToken("hedges"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("no", "swaps", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swap"),
                    ENear("no", "swap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate derivatives"),
                    ENear("no", "derivatives", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate cap"),
                    ENear("no", "cap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no interest"),
                    EPhrase("no interest rate"),
                    ENear("had", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all of"),
                    EPhrase("all of its"),
                    EPhrase("of its interest"),
                    EPhrase("its interest rate"),
                    ENear("terminated", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all interest"),
                    EPhrase("all interest rate"),
                    ENear("terminated", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no open interest"),
                    EPhrase("open interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use interest"),
                    EPhrase("use interest rate"),
                    ENear("not", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no swaps outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("no swap agreements"),
                    EPhrase("swap agreements outstanding"),
                    ENear("no", "outstanding", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swap"),
                    EPhrase("rate swap agreements"),
                    ENear("no", "agreements", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("zero interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("zero", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
            EFTSQuery(
                legs=(
                    EPhrase("no derivative financial"),
                    EPhrase("derivative financial instruments"),
                    ENear("no", "instruments", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any derivative"),
                    ENear("did", "derivative", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no outstanding interest"),
                    EPhrase("outstanding interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
            EFTSQuery(
                legs=(
                    EPhrase("management activities may"),
                    EPhrase("activities may include"),
                    ENear("management", "include", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("client service"),)),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("loans that have"),
                    EPhrase("that have rate"),
                    EPhrase("have rate floors"),
                    ENear("loans", "floors", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("postretirement benefit plans"),)),
            EFTSQuery(
                legs=(
                    EPhrase("pension and other"),
                    EPhrase("and other postretirement"),
                    ENear("pension", "postretirement", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("synthetic instruments including"),
                    EPhrase("instruments including credit"),
                    ENear("synthetic", "credit", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("fixed libor"),)),
            EFTSQuery(legs=(EPhrase("option loans will"),)),
            EFTSQuery(legs=(EPhrase("the antidilutive effect"),)),
            EFTSQuery(legs=(EPhrase("commodity derivative contracts"),)),
            EFTSQuery(
                legs=(
                    EPhrase("daily mark to"),
                    EPhrase("mark to market"),
                    EPhrase("to market settlement"),
                    ENear("daily", "settlement", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_hedges_fair_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate hedges"),
                ENear("hedges", "fair", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(
                        EPhrase("did not hold"),
                        EPhrase("not hold any"),
                        EPhrase("hold any interest"),
                        EPhrase("any interest rate"),
                        ENear("did", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not have"),
                        EPhrase("not have any"),
                        EPhrase("have any interest"),
                        EPhrase("any interest rate"),
                        ENear("did", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate swaps"),
                        ENear("no", "swaps", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate swap"),
                        ENear("no", "swap", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate derivatives"),
                        ENear("no", "derivatives", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate cap"),
                        ENear("no", "cap", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("had no interest"),
                        EPhrase("no interest rate"),
                        ENear("had", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not party to"),
                        EPhrase("party to any"),
                        EPhrase("to any interest"),
                        EPhrase("any interest rate"),
                        ENear("not", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not enter"),
                        EPhrase("not enter into"),
                        EPhrase("enter into any"),
                        EPhrase("into any interest"),
                        EPhrase("any interest rate"),
                        ENear("did", "rate", 6),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("terminated all of"),
                        EPhrase("all of its"),
                        EPhrase("of its interest"),
                        EPhrase("its interest rate"),
                        ENear("terminated", "rate", 5),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("terminated all interest"),
                        EPhrase("all interest rate"),
                        ENear("terminated", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no open interest"),
                        EPhrase("open interest rate"),
                        ENear("no", "rate", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not use interest"),
                        EPhrase("use interest rate"),
                        ENear("not", "rate", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no swaps outstanding"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("no swap agreements"),
                        EPhrase("swap agreements outstanding"),
                        ENear("no", "outstanding", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no interest rate"),
                        EPhrase("interest rate swap"),
                        EPhrase("rate swap agreements"),
                        ENear("no", "agreements", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("zero interest rate"),
                        EPhrase("interest rate swaps"),
                        ENear("zero", "swaps", 3),
                    )
                ),
                EFTSQuery(
                    legs=(EPhrase("not designate any"), EPhrase("interest rate"))
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not have"),
                        EPhrase("not have any"),
                        EPhrase("have any derivative"),
                        ENear("did", "derivative", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("did not hold"),
                        EPhrase("not hold any"),
                        EPhrase("hold any open"),
                        ENear("did", "open", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("not hold any"),
                        EPhrase("hold any interest"),
                        EPhrase("any interest rate"),
                        ENear("not", "rate", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("no outstanding interest"),
                        EPhrase("outstanding interest rate"),
                        ENear("no", "rate", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("management activities may"),
                        EPhrase("activities may include"),
                        ENear("management", "include", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("client service"),)),
                EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
                EFTSQuery(
                    legs=(
                        EPhrase("loans that have"),
                        EPhrase("that have rate"),
                        EPhrase("have rate floors"),
                        ENear("loans", "floors", 4),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("pension and other"),
                        EPhrase("and other postretirement"),
                        ENear("pension", "postretirement", 3),
                    )
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("synthetic instruments including"),
                        EPhrase("instruments including credit"),
                        ENear("synthetic", "credit", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("fixed libor"),)),
                EFTSQuery(legs=(EPhrase("option loans will"),)),
                EFTSQuery(legs=(EPhrase("the antidilutive effect"),)),
                EFTSQuery(legs=(EPhrase("commodity derivative contracts"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("daily mark to"),
                        EPhrase("mark to market"),
                        EPhrase("to market settlement"),
                        ENear("daily", "settlement", 4),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no derivatives"),)),
                EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
                EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_e_rt_swp_ast_fy_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 3),
                ENear("swap", "assets", 8),
                EToken("{fy}"),
                EPhrase("notional amount"),
                EToken("sheet"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("as natural gas"),)),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("discontinued", "swap", 5),)),
            EFTSQuery(legs=(ENear("fully", "repaid", 3),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_contracts_notional",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate contracts"),
                ENear("contracts", "notional", 8),
                EToken("{fy}"),
                EToken("collateral"),
                EToken("settled"),
                EToken("designated"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("without", "swap", 6), ENear("no", "hedges", 6))),
            EFTSQuery(legs=(EPhrase("quoted foreign currency"),)),
            EFTSQuery(legs=(EPhrase("in quoted foreign"),)),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("no", "swaps", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate derivatives"),
                    ENear("no", "derivatives", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate cap"),
                    ENear("no", "cap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no interest"),
                    EPhrase("no interest rate"),
                    ENear("had", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all of"),
                    EPhrase("all of its"),
                    EPhrase("of its interest"),
                    EPhrase("its interest rate"),
                    ENear("terminated", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all interest"),
                    EPhrase("all interest rate"),
                    ENear("terminated", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no open interest"),
                    EPhrase("open interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use interest"),
                    EPhrase("use interest rate"),
                    ENear("not", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no swaps outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("no swap agreements"),
                    EPhrase("swap agreements outstanding"),
                    ENear("no", "outstanding", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("zero interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("zero", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
            EFTSQuery(
                legs=(
                    EPhrase("no derivative financial"),
                    EPhrase("derivative financial instruments"),
                    ENear("no", "instruments", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any derivative"),
                    ENear("did", "derivative", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no outstanding interest"),
                    EPhrase("outstanding interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
            EFTSQuery(
                legs=(
                    EPhrase("management activities may"),
                    EPhrase("activities may include"),
                    ENear("management", "include", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("client service"),)),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("loans that have"),
                    EPhrase("that have rate"),
                    EPhrase("have rate floors"),
                    ENear("loans", "floors", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("synthetic instruments including"),
                    EPhrase("instruments including credit"),
                    ENear("synthetic", "credit", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("fixed libor"),)),
            EFTSQuery(legs=(EPhrase("option loans will"),)),
            EFTSQuery(legs=(EPhrase("the antidilutive effect"),)),
            EFTSQuery(legs=(EPhrase("commodity derivative contracts"),)),
            EFTSQuery(
                legs=(
                    EPhrase("daily mark to"),
                    EPhrase("mark to market"),
                    EPhrase("to market settlement"),
                    ENear("daily", "settlement", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v184_04_interest_rate__c4",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate cap"),
                EPhrase("fair value"),
                EToken("{fy}"),
                EToken("notional"),
            ),
            or_series=("classified",),
        ),
        neg=(
            (EFTSQuery(legs=(ENear("repaid", "prior", 4),)),)
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="ir_v146_fwd_commit_hfs_sfy2_c3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward commitments"),
                EPhrase("held for sale"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("unwound", "swaps", 6), ENear("unwound", "swap", 6))),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate cap"),
                    ENear("no", "cap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no interest"),
                    EPhrase("no interest rate"),
                    ENear("had", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all interest"),
                    EPhrase("all interest rate"),
                    ENear("terminated", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no open interest"),
                    EPhrase("open interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use interest"),
                    EPhrase("use interest rate"),
                    ENear("not", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no swap agreements"),
                    EPhrase("swap agreements outstanding"),
                    ENear("no", "outstanding", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("zero interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("zero", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no outstanding interest"),
                    EPhrase("outstanding interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
            EFTSQuery(
                legs=(
                    EPhrase("management activities may"),
                    EPhrase("activities may include"),
                    ENear("management", "include", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("client service"),)),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("no", "swaps", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swap"),
                    ENear("no", "swap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate derivatives"),
                    ENear("no", "derivatives", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no swaps outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate swap"),
                    EPhrase("rate swap agreements"),
                    ENear("no", "agreements", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no derivative financial"),
                    EPhrase("derivative financial instruments"),
                    ENear("no", "instruments", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("option loans will"),)),
            EFTSQuery(
                legs=(
                    EPhrase("pension and other"),
                    EPhrase("and other postretirement"),
                    ENear("pension", "postretirement", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("synthetic instruments including"),
                    EPhrase("instruments including credit"),
                    ENear("synthetic", "credit", 3),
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
        rule_id="ir_c_tls_des_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("treasury locks"),
                ENear("locks", "designated", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no interest rate"),
                    EPhrase("interest rate cap"),
                    ENear("no", "cap", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no interest"),
                    EPhrase("no interest rate"),
                    ENear("had", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any interest"),
                    EPhrase("any interest rate"),
                    ENear("did", "rate", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("terminated all interest"),
                    EPhrase("all interest rate"),
                    ENear("terminated", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no open interest"),
                    EPhrase("open interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use interest"),
                    EPhrase("use interest rate"),
                    ENear("not", "rate", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no swap agreements"),
                    EPhrase("swap agreements outstanding"),
                    ENear("no", "outstanding", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("zero interest rate"),
                    EPhrase("interest rate swaps"),
                    ENear("zero", "swaps", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any interest"),
                    EPhrase("any interest rate"),
                    ENear("not", "rate", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no outstanding interest"),
                    EPhrase("outstanding interest rate"),
                    ENear("no", "rate", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("swap agreement expired"),)),
            EFTSQuery(
                legs=(
                    EPhrase("management activities may"),
                    EPhrase("activities may include"),
                    ENear("management", "include", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("client service"),)),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_p_tls_notamts_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("treasury locks"),
                EPhrase("notional amounts"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "swap", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_p_irs_recfix_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                EPhrase("receive fixed"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
            EFTSQuery(legs=(ENear("expired", "during", 2),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_m16_pay_fixed_sofr_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("pay", "fixed", 2),
                EToken("sofr"),
                EToken("swap"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("terminated", "swap", 6), ENear("trading", "derivative", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v129_ir_hedges_mil_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("rate", "hedges", 6),
                ENear("hedges", "million", 6),
                EToken("{fy}"),
                EToken("designation"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("hedge funds"), EPhrase("commodity index funds"))),
            EFTSQuery(legs=(EPhrase("with future environmental"),)),
            EFTSQuery(legs=(EPhrase("to mitigate future"),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"), EToken("swaps"))),
            EFTSQuery(legs=(EPhrase("no interest rate"), EToken("derivatives"))),
            EFTSQuery(legs=(EPhrase("did not hold"), EToken("derivative"))),
            EFTSQuery(legs=(EPhrase("did not enter"), EToken("derivative"))),
            EFTSQuery(legs=(EPhrase("not hold any"), EToken("derivative"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v159_int_fair_auc",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "auction", 8),
                ENear("fair", "auction", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "derivative",
                "derivatives",
                "cap",
                "caps",
                "floor",
                "collar",
                "futures",
                "forward",
                "hedge",
                "hedges",
                "hedging",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(EToken("pension"),)),
            EFTSQuery(legs=(ENear("no", "remaining", 3),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v172_rate_ben_chg",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "benefits", 8),
                ENear("rate", "change", 8),
                EToken("{fy}"),
                EToken("expense"),
                EToken("collateral"),
            ),
            or_series=(
                "interest rate",
                "interest rates",
                "rate swap",
                "rate swaps",
                "hedges",
                "notional",
            ),
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("normal purchases"),)),
                EFTSQuery(legs=(EPhrase("defined benefit"),)),
                EFTSQuery(legs=(EPhrase("did not"),)),
                EFTSQuery(legs=(EPhrase("settled"),)),
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v306_ir_derivs_hedged_i_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("hedged", "item", 2),
                EPhrase("interest rate derivatives"),
                EToken("{fy}"),
            ),
            or_series=(
                "interest",
                "rate",
                "derivatives",
                "hedged",
                "item",
                "hedge",
                "swap",
                "fair",
            ),
        ),
        neg=(SHARED_NEG_03 + (EFTSQuery(legs=(EPhrase("do not hold"),)),)),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v420 EXPAND: Gate-10-clean 5-leg zero-bleed IR DEV winner ---
    EFTSRule(
        rule_id="ir_v420_rat_swa_coll_amor_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 3),
                EToken("collars"),
                EToken("amortizing"),
                EPhrase("fair value"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "interest",
                "rate",
                "swap",
                "swaps",
                "cap",
                "collar",
                "floor",
                "derivative",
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
    # --- v424 EXPAND: Gate-10-composed zero-bleed IR rules ---
    EFTSRule(
        rule_id="ir_v424_matu_caps_one_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("one month"),
                EToken("maturing"),
                EToken("caps"),
                EToken("{fy_p1}"),
                EToken("hedges"),
            ),
            or_series=("swap", "swaps", "derivative"),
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
    EFTSRule(
        rule_id="ir_v424_bps_mont_cros_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("cross currency"),
                EToken("bps"),
                EToken("monthly"),
                EToken("{fy_p1}"),
            ),
            or_series=("swap", "swaps", "derivative"),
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
    # --- v426 EXPAND: Gate-10-composed zero-bleed IR rules ---
    EFTSRule(
        rule_id="ir_v426_accr_floo_cros_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("cross currency"),
                EToken("accrual"),
                EToken("floor"),
                EToken("{fy_p1}"),
                EToken("unrealized"),
                EToken("designated"),
            ),
            or_series=("swap", "swaps", "derivative"),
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
    EFTSRule(
        rule_id="ir_v426_revo_mort_rate_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate lock"),
                EToken("revolving"),
                EToken("mortgage"),
                EToken("{fy_p1}"),
            ),
            or_series=("cap", "caps", "collar", "hedges"),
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
]
