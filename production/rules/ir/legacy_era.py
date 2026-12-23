"""Era-bounded pre-2009 interest-rate derivative rules (era_max <= 2008)."""

from production.rules.common import (
    SHARED_NEG_02,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="ir_v111_pre05_swaps_deriv",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "derivatives", 6),
                ENear("rate", "swaps", 6),
                ENear("interest", "notional", 6),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v111_pre05_agr_fixed_flt",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("agreements", "credit", 6),
                ENear("fixed", "floating", 6),
                EToken("swap"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_g77_rate_swap_reduce_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 2),
                ENear("reduce", "impact", 3),
                EToken("entered"),
                EToken("{fy}"),
                EToken("equity"),
                EToken("amount"),
                EToken("prior"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "interest", 3), ENear("interest", "swaps", 3))),
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_g77_rate_caps_float_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "caps", 2),
                ENear("floating", "rate", 2),
                EToken("{fy}"),
                EToken("maturity"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "interest", 3), ENear("interest", "swaps", 3))),
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_p04_swaps_fair_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("swaps", "fair", 6), EToken("swaps"), EToken("{fy}"))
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
            EFTSQuery(
                legs=(
                    EPhrase("synthetic instruments including"),
                    EPhrase("instruments including credit"),
                    ENear("synthetic", "credit", 3),
                )
            ),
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
            EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v93_pre04_comm_int_133",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("commitments", "interest", 4),
                ENear("133", "derivative", 4),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
            EFTSQuery(legs=(ENear("did", "not", 2), EToken("hold"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v151_rates_hedge_pre08",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rates", "hedge", 6),
                ENear("interest", "rates", 2),
                EPhrase("interest rates"),
                EToken("{fy}"),
            ),
            or_series=("swap", "swaps", "hedging", "derivative"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivative", 4),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(EPhrase("do not use"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("safe harbor"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=2008,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v152_interest_hedge_debt_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "hedge", 6),
                ENear("interest", "debt", 6),
                EToken("{fy}"),
                EToken("losses"),
                EToken("treasury"),
            ),
            or_series=("interest rate", "swap", "swaps", "hedging", "derivative"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivative", 4),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(EPhrase("do not use"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("safe harbor"),)),
            EFTSQuery(legs=(ENear("was", "liquidated", 3),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy5",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v166_net_lower_int_pre08",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("net interest"),
                EPhrase("lower interest"),
                EToken("{fy}"),
                EToken("liability"),
                EToken("asset"),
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
            EFTSQuery(legs=(ENear("did", "not", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v161_rate_prob_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "probability", 8),
                EPhrase("interest rate"),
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
            EFTSQuery(legs=(EPhrase("no longer"),)),
            EFTSQuery(legs=(EToken("uncertain"),)),
            EFTSQuery(legs=(ENear("not", "material", 3),)),
            EFTSQuery(legs=(EToken("contingency"),)),
            EFTSQuery(legs=(EToken("extinguish"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v168_rate_swap_price_fair_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate swap"),
                ENear("price", "fair", 8),
                EToken("{fy_m1}"),
                EToken("assets"),
            ),
            or_series=("interest rate", "notional", "fair value", "hedges"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EPhrase("no longer"),)),
            EFTSQuery(legs=(EToken("settled"),)),
            EFTSQuery(legs=(EPhrase("deferred tax"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v169_rate_hedge_swaps_pre00",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "hedge", 8),
                ENear("rate", "swaps", 8),
                EToken("{fy}"),
                EToken("pricing"),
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
            EFTSQuery(legs=(EToken("terminated"), ENear("no", "outstanding", 3))),
            EFTSQuery(legs=(EPhrase("no longer"),)),
            EFTSQuery(legs=(EPhrase("on behalf of"),)),
            EFTSQuery(legs=(EPhrase("periodically enters"),)),
            EFTSQuery(legs=(EPhrase("off balance sheet"),)),
            EFTSQuery(legs=(EPhrase("not currently use"),)),
            EFTSQuery(legs=(ENear("rate", "settled", 5),)),
            EFTSQuery(legs=(ENear("swaps", "settled", 5),)),
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v267_ir_swap_notlib_p01",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("interest", "rate", 2),
                EToken("swap"),
                EToken("notional"),
                EToken("libor"),
                EToken("asset"),
                EToken("derivative"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
            EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
            EFTSQuery(legs=(ENear("contracts", "terminated", 6),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 6),)),
            EFTSQuery(legs=(ENear("swaps", "expired", 6),)),
            EFTSQuery(legs=(ENear("swaps", "settled", 6),)),
            EFTSQuery(legs=(ENear("swaps", "terminated", 6),)),
            EFTSQuery(legs=(ENear("swaps", "matured", 6),)),
            EFTSQuery(legs=(ENear("futures", "expired", 6),)),
            EFTSQuery(legs=(ENear("futures", "settled", 6),)),
            EFTSQuery(legs=(ENear("futures", "terminated", 6),)),
            EFTSQuery(legs=(ENear("futures", "matured", 6),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v268_florat_not6",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("interest", "rate", 2),
                EToken("swaps"),
                EToken("floating"),
                EToken("rate"),
                EToken("notional"),
                EToken("values"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
            EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
            EFTSQuery(legs=(ENear("contracts", "terminated", 6),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 6),)),
            EFTSQuery(legs=(ENear("swaps", "expired", 6),)),
            EFTSQuery(legs=(ENear("swaps", "settled", 6),)),
            EFTSQuery(legs=(ENear("swaps", "terminated", 6),)),
            EFTSQuery(legs=(ENear("swaps", "matured", 6),)),
            EFTSQuery(legs=(ENear("futures", "expired", 6),)),
            EFTSQuery(legs=(ENear("futures", "settled", 6),)),
            EFTSQuery(legs=(ENear("futures", "terminated", 6),)),
            EFTSQuery(legs=(ENear("futures", "matured", 6),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=6,
    ),
    EFTSRule(
        rule_id="ir_v268_notamo_5",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("interest", "rate", 2),
                EToken("swaps"),
                EToken("notional"),
                EToken("amount"),
                EToken("designated"),
                EToken("hedges"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v268_sw_var_5",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("interest", "rate", 2),
                EToken("swap"),
                EToken("variable"),
                EToken("rate"),
                EToken("fair"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v278_fixed_rsw_2000_m4",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("fixed"),
                ENear("rate", "swap", 2),
                EToken(token="hedge"),
                EToken("hedging"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="ir_v279_borrowings_rsws_2007_m5",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("borrowings"),
                ENear("rate", "swaps", 2),
                EToken("notional"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v279_cap_rsws_2007_m5",
        risk_class="ir",
        pos=EFTSQuery(legs=(EToken("{fy}"), EToken("cap"), ENear("rate", "swaps", 2))),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v282_libor_margin_rsw_2000_m3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("libor"),
                EToken("margin"),
                ENear("rate", "swap", 2),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v284_rlock_flt_2004_m2",
        risk_class="ir",
        pos=EFTSQuery(legs=(EPhrase("rate lock"), EToken("floating"), EToken("{fy}"))),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v287_futures_interest_w6_2000_m3",
        risk_class="ir",
        pos=EFTSQuery(legs=(ENear("futures", "interest", 6), EToken("{fy}"))),
        neg=tuple(
            q
            for q in SHARED_NEG_02
            if q != EFTSQuery(legs=(ENear("futures", "settled", 6),))
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v340_cap_rsws_07_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swaps", 2),
                EPhrase("interest rate"),
                EToken("cap"),
                EToken("{fy}"),
                EToken("comprehensive"),
                EToken("notional"),
            ),
            or_series=("interest rate", "swap", "swaps", "cap"),
        ),
        neg=(EFTSQuery(legs=(ENear("settled", "in", 2),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=5,
    ),
]
