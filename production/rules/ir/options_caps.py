"""Interest-rate caps, floors, collars, rate locks, FRAs, and futures rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_05,
    SHARED_NEG_10,
    SHARED_NEG_11,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="ir_v113_treas_not_deriv",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "notional", 8),
                ENear("treasury", "interest", 8),
                ENear("rate", "derivative", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(ENear("expired", "during", 2),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v114_treas_hedg_fix_mh2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "hedging", 8),
                ENear("rate", "fixed", 8),
                EToken("treasury"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("settled", "swaps", 6))
            ),
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivative", 6),
                    ENear("without", "derivative", 6),
                )
            ),
            EFTSQuery(legs=(ENear("cancelled", "rate", 5), ENear("rate", "{fy}", 6))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v111_rate_cap_fixed_a",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "cap", 6),
                ENear("swaps", "caps", 6),
                ENear("fixed", "value", 6),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("terminated", "rate", 6), ENear("terminated", "caps", 6))
            ),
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
        rule_id="ir_v105_fut_fair_unrl_a",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("futures", "fair", 3),
                ENear("futures", "unrealized", 3),
                EToken("futures"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("dealer", "swap", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v105_fut_fair_unrl_b",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("futures", "fair", 3),
                ENear("contracts", "unrealized", 3),
                EToken("futures"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("dealer", "swap", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v104_fut_unrl_mh2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("futures", "contracts", 3),
                ENear("contracts", "unrealized", 3),
                EToken("futures"),
                EToken("{fy}"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(
                        ENear("not", "derivative", 6),
                        ENear("trading", "derivative", 6),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
                EFTSQuery(legs=(EPhrase("no interest rate"),)),
                EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
                EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v98_floor_comm_fc_mh1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("rate", "floor", 2),
                ENear("rate", "commitments", 6),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=SHARED_NEG_10,
        local_neg_win=12,
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_e_rt_cap_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "cap", 3),
                ENear("cap", "{fy}", 8),
                EToken("operations"),
                EToken("following"),
                EToken("transactions"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("unwound", "swaps", 6), ENear("unwound", "swap", 6))
                ),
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
                EFTSQuery(legs=(ENear("cap", "matured", 6),)),
                EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
                EFTSQuery(legs=(ENear("notes", "repaid", 4),)),
                EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
                EFTSQuery(legs=(ENear("voluntarily", "terminated", 4),)),
            )
            + (EFTSQuery(legs=(EPhrase("do not hold"),)),)
        ),
        tier="standard",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_2p__rate_caps_notional",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate caps"),
                EPhrase("notional"),
                EToken("{fy}"),
                EToken("outstanding"),
                EToken(token="contracts"),
                EToken("aggregate"),
                EToken("contract"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("terminated", "cap", 6), ENear("terminated", "caps", 6))
            ),
            EFTSQuery(
                legs=(ENear("without", "derivative", 6), ENear("no", "interest", 6))
            ),
            EFTSQuery(legs=(EPhrase("on settlement of"), EToken("reclassify"))),
            EFTSQuery(
                legs=(
                    EPhrase("loans that have"),
                    EPhrase("that have rate"),
                    EPhrase("have rate floors"),
                    ENear("loans", "floors", 4),
                )
            ),
            EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
            EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v180_06_rate_risk_rate_cap_c4",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate risk"),
                EPhrase("rate cap"),
                EToken("{fy}"),
                EToken("values"),
                EToken("derivative"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("counterparty", "cap", 6), ENear("not", "swaps", 6))
                ),
                EFTSQuery(
                    legs=(
                        ENear("settled", "derivatives", 5),
                        ENear("derivatives", "{fy}", 6),
                    )
                ),
                EFTSQuery(legs=(ENear("cap", "matured", 6),)),
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_phr_rate_lock_commitments_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate lock commitments"),
                EToken("{fy}"),
                EToken("counterparty"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "rate", 6),
                    ENear("discontinued", "hedging", 6),
                )
            ),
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
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_collar_notional",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate collar"),
                ENear("collar", "notional", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("loss on settlement"), EToken("amortized"))),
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
            EFTSQuery(legs=(ENear("swaps", "matured", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_tail_fra_not",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward rate agreements"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("positions"),
                EToken("hedged"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("on settlement of"), EToken("reclassified"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v87_tlock_mtm_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("treasury", "lock", 2),
                ENear("mark", "market", 3),
                ENear("lock", "{fy}", 8),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v87_treas_fut_mtm_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("mark", "market", 3),
                EPhrase("treasury futures"),
                EToken("{fy}"),
            )
        ),
        neg=(),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v87_treas_fut_dur_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("treasury futures"),
                EToken("duration"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v87_cap_letter_agr_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate cap"),
                EPhrase("letter agreement"),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("notes", "repaid", 4),)),),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v87_cap_sr_cred_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate cap"),
                EPhrase("senior credit"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("terminated", "rate", 6), ENear("terminated", "caps", 6))
            ),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v87_ir_caps_ineff_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate caps"),
                EToken("ineffectiveness"),
                EToken("{fy}"),
                EToken(token="contracts"),
                EToken("values"),
                EToken("hedged"),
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
        rule_id="ir_v91_fut_rate_comm_fwd",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("futures", "rate", 4),
                ENear("commitments", "forward", 4),
                EToken("{fy}"),
                EPhrase(text="carrying amount"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "derivative", 3),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v91_rate_lock_fv",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate lock commitments"),
                EPhrase("fair value"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "rate", 6),
                    ENear("discontinued", "hedging", 6),
                )
            ),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
            EFTSQuery(legs=(ENear("not", "hold", 4), EToken("any"))),
            EFTSQuery(legs=(ENear("did", "not", 3), EToken("have"))),
            EFTSQuery(legs=(ENear("not", "party", 3), EToken("to"))),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v93_fair_fut_deriv_open",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "futures", 3),
                ENear("derivative", "open", 3),
                EToken("{fy}"),
                EToken("maturities"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v189_gains_loss_options_fy_m1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("gains", "loss", 6),
                ENear("gains", "options", 6),
                EToken("{fy_m1}"),
            ),
            or_series=(
                "interest rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "floors",
                "collar",
                "collars",
                "swaption",
                "swaptions",
                "derivative",
                "derivatives",
                "hedge",
                "hedges",
                "hedging",
                "futures",
                "forward",
            ),
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
                EFTSQuery(legs=(ENear("did", "not", 3),)),
                EFTSQuery(legs=(EToken("pension"),)),
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v200_ir_collar_mh2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate collar"), EToken("{fy}")),
            or_series=(
                "interest rate",
                "notional",
                "fair value",
                "hedge",
                "hedging",
                "cap",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("deferred gain"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v204_prime_fra_mh2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward rate agreement"),
                EPhrase("prime rate"),
                EToken("{fy}"),
            ),
            or_series=("hedge", "hedges", "fair value", "notional", "embedded"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v210_floors_not_ord",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "floors", 6, ordered=True),
                EPhrase("notional"),
                EToken("{fy}"),
            ),
            or_series=("swap", "swaps", "forward", "forwards"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("revolving"), EToken("floor"))),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v213_max_cap_ord",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 3, ordered=True),
                EPhrase("maximum interest rate"),
                EToken("{fy}"),
            ),
            or_series=("caps", "notional", "principal", "debt"),
        ),
        neg=SHARED_NEG_11,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v216_caps_reset_tok_ord",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                EPhrase("rate caps"),
                EToken("reset"),
                EToken("features"),
                EToken("embedded"),
                EToken("{fy}"),
            ),
            or_series=(
                "fair value",
                "comprehensive income",
                "hedges",
                "notional",
                "earnings",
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
        rule_id="ir_v314_rate_lock_bifurc_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate lock"), EToken("bifurcated"), EToken("{fy}")),
            or_series=(
                "rate",
                "lock",
                "bifurcated",
                "interest",
                "swap",
                "derivative",
                "hedge",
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
    EFTSRule(
        rule_id="ir_v314_rate_lock_otc_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate lock"), EToken("otc"), EToken("{fy}"), EToken("hedge")),
            or_series=(
                "rate",
                "lock",
                "otc",
                "interest",
                "swap",
                "derivative",
                "hedge",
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
    EFTSRule(
        rule_id="ir_v315_nr_rate_floor_cap_agr_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("rate", "floor", 3), EPhrase("cap agreement"), EToken("{fy}")),
            or_series=(
                "rate",
                "floor",
                "cap",
                "agreement",
                "interest",
                "swap",
                "derivative",
                "hedge",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v339_fut_fair_unrl_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("futures", "fair", 3),
                ENear("contracts", "unrealized", 3),
                EPhrase("interest rate"),
                EToken("futures"),
                EToken("{fy}"),
                EToken("hedged"),
            ),
            or_series=("interest", "rate", "futures", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v340_rate_lock_c2_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate lock commitments"), EToken("{fy}"), EToken("notional")),
            or_series=("rate lock", "interest rate", "swap", "derivative"),
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "rate", 6),
                    ENear("discontinued", "hedging", 6),
                )
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_v341_cap_letter_agr_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate cap"),
                EPhrase("letter agreement"),
                EToken("{fy}"),
            ),
            or_series=("interest rate", "cap", "swap", "derivative"),
        ),
        neg=SHARED_NEG_05,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v344 additions ---
    EFTSRule(
        rule_id="ir_v344_bs_rate_lock",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="black scholes"),
                EPhrase(text="rate lock"),
                EToken(token="{fy}"),
                EToken("loan"),
                EToken("level"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v344_bif_rate_cap",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EToken(token="bifurcated"),
                EPhrase(text="rate cap"),
                EToken(token="{fy}"),
                EToken("hedges"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v344_swap_agr_rate_cap",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="swap agreement"),
                EPhrase(text="rate cap"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v345 additions ---
    EFTSRule(
        rule_id="ir_v345_unrl_loss_rate_floor",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="unrealized loss"),
                EPhrase(text="rate floor"),
                EToken(token="{fy}"),
                EPhrase("notional amount"),
                EToken("hedges"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v345_mtm_rate_floor",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="mark to market"),
                EPhrase(text="rate floor"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v350 addition (ordered=True width 5-6 ENear bridge) ---
    EFTSRule(
        rule_id="ir_v350_mtm_rate_flr_o6",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("mark", "market", 6, ordered=True),
                ENear("rate", "floor", 5, ordered=True),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v352 addition (width 7-8 ENear cross-seed) ---
    EFTSRule(
        rule_id="ir_v352_mtm_rate_flr_w8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("mark", "market", 8, ordered=True),
                ENear("rate", "floor", 7),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v354 additions (lifecycle/clearing sweep) ---
    EFTSRule(
        rule_id="ir_v354_ir_cap_unwound",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "cap", 6),
                EToken(token="unwound"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v354_rate_lck_clearing",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "lock", 6),
                EToken(token="clearing"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v356 additions (fresh instruments x lifecycle sweep) ---
    EFTSRule(
        rule_id="ir_v356_t_fut_w8_restruct",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("treasury", "futures", 8),
                EToken(token="restructuring"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v356_t_fut_w8_reclass",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("treasury", "futures", 8),
                EToken(token="reclassified"),
                EToken(token="{fy}"),
                EToken("unrealized"),
                EToken("notional"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v357 additions (plural/singular lifecycle sweep) ---
    EFTSRule(
        rule_id="ir_v357_ir_fut_w8_collar",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "futures", 8),
                EToken(token="collar"),
                EToken(token="{fy}"),
                EToken("designation"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v357_t_fut_w8_restructd",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("treasury", "futures", 8),
                EToken(token="restructured"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v358 additions (margin/collateral/netting + Auto-Steer enrichment) ---
    EFTSRule(
        rule_id="ir_v358_ir_fwd_w8_restrd",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "forward", 8),
                EToken(token="restructured"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_ir_sws_w8_novat",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swaps", 8),
                EToken(token="novation"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_ir_fut_w8_initmrg",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "futures", 8),
                ENear("initial", "margin", 4),
                EToken(token="{fy}"),
                EToken("outstanding"),
                EToken(token="asc"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_ir_fut_w8_csa",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "futures", 8),
                ENear("credit", "support", 4),
                EToken(token="{fy}"),
                EToken("unobservable"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_flt_sw_w8_sofr",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("floating", "swap", 8),
                EToken(token="sofr"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_ir_fwd_w8_post",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "forward", 8),
                EToken(token="posting"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v358_ir_caps_w8_net",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "caps", 8),
                EToken(token="netting"),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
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
        rule_id="ir_v359_ir_sws_w8_ois",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("rate", "swaps", 8), EToken(token="ois"), EToken(token="{fy}")),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v360 additions (v359 winner cross-seed + currency/rate/metal/collateral) ---
    EFTSRule(
        rule_id="ir_v360_ir_opt_w8_clsout",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "option", 8),
                ENear("close", "out", 4),
                EToken(token="{fy}"),
                EToken("level"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v361 additions (CP 90% push + FX/energy/industrial cross-seed) ---
    # --- v362 additions (CP 90%, CR 82%, EQ 75% ALL R milestone EXPAND) ---
    EFTSRule(
        rule_id="ir_v366_rt_sw_w8_critm",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 8),
                ENear("critical", "terms", 2),
                EToken(token="{fy}"),
                EToken(token="amortization"),
            ),
            or_series=(
                "interest",
                "rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "collar",
                "collars",
                "floor",
                "floors",
                "swaption",
                "derivative",
            ),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v369 additions (DEV-mined strictly domain-native EXPAND) ---
    EFTSRule(
        rule_id="ir_v369_insw_amor",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "swap", 8),
                EToken(token="amortizing"),
                EToken(token="{fy}"),
            ),
            or_series=(
                "interest rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "collar",
                "swaption",
                "derivative",
                "hedge",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="historical"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v369_raca_lock",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "cap", 8),
                EToken(token="lock"),
                EToken(token="{fy}"),
                EToken("derivative"),
            ),
            or_series=(
                "interest rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "collar",
                "swaption",
                "derivative",
                "hedge",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="prior"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v370 additions (DEV-mined strictly domain-native EXPAND) ---
    EFTSRule(
        rule_id="ir_v370_rasw_csa_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 8),
                EToken(token="csa"),
                EToken(token="{fy_p1}"),
            ),
            or_series=(
                "interest rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "collar",
                "swaption",
                "derivative",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken(token="canceled"),), or_series=()),
            EFTSQuery(legs=(EToken(token="replaced"),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v371 additions (data-driven DEV-FN efts_vocab EXPAND) ---
    EFTSRule(
        rule_id="ir_v371_inde_coll",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "derivative", 8),
                EToken(token="collateralized"),
                EToken(token="{fy}"),
            ),
            or_series=(
                "interest rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "collar",
                "swaption",
                "derivative",
                "hedge",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="amended"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v388_fut_mat_rates_cash_fyp1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("futures", "maturity", 8),
                ENear("rates", "cash", 8),
                EToken("{fy_p1}"),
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
        rule_id="ir_v388_rate_locks_deriv_fyp1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "locks", 8),
                ENear("lock", "derivatives", 8),
                EToken("{fy_p1}"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v392 EXPAND addition (zero-bleed {fy_p1} recovery) ---
    EFTSRule(
        rule_id="ir_v392_cap_libor_fyp1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "cap", 3),
                ENear("cap", "{fy_p1}", 8),
                ENear("cap", "libor", 8),
            ),
            or_series=(
                "cap",
                "caps",
                "swap",
                "swaps",
                "collar",
                "floor",
                "derivative",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("did not hold"), EPhrase("interest rate"))),
            EFTSQuery(legs=(EPhrase("no interest rate"), EPhrase("outstanding"))),
            EFTSQuery(legs=(EPhrase("terminated all interest"),)),
            EFTSQuery(legs=(EPhrase("no open interest"),)),
            EFTSQuery(legs=(EPhrase("cap matured"),)),
            EFTSQuery(legs=(ENear("no", "cap", 3),)),
            EFTSQuery(legs=(ENear("zero", "swaps", 3),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v412_rate_coll_notio_fy_p1_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "collar", 2),
                EToken("notional"),
                EPhrase("rate swap"),
                EToken("{fy_p1}"),
            ),
            or_series=("interest", "rate", "swap", "swaps", "derivative"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v555_treasury_lock_cpty_notl_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("treasury lock"),
                EToken("counterparty"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("carrying"),
                EToken("termination"),
            ),
            or_series=("treasury", "lock", "rate", "swap", "derivative"),
        ),
        neg=(
            EFTSQuery((EPhrase("no open"),)),
            EFTSQuery((EPhrase("no outstanding"),)),
            EFTSQuery((EPhrase("did not have any"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v555_ir_futures_desig_hedge_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate futures"),
                EToken("designated"),
                EToken("hedge"),
                EToken("{fy}"),
                EToken("hedged"),
            ),
            or_series=("interest", "rate", "futures", "hedge", "derivative"),
        ),
        neg=(
            EFTSQuery((EPhrase("no open"),)),
            EFTSQuery((EPhrase("no outstanding"),)),
            EFTSQuery((EPhrase("did not have any"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v606 EXPAND (IR +1 OOS TP / +0 FP) ---
    EFTSRule(
        rule_id="ir_v606_n_swap_eff_asc_820_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "effective", 5, False),
                EPhrase("asc 820"),
                EToken("{fy}"),
            ),
            or_series=(
                "interest",
                "rate",
                "swap",
                "swaps",
                "cap",
                "caps",
                "floor",
                "floors",
                "collar",
                "swaption",
                "swaptions",
                "derivative",
                "derivatives",
                "hedge",
                "hedges",
                "hedging",
                "notional",
                "libor",
                "sofr",
            ),
        ),
        neg=(EFTSQuery(legs=(EPhrase("no derivatives"),)),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v641 EXPAND (IR +1 DEV TP / +0 FP, 4/4 raw across 4 CIKs) ---
    EFTSRule(
        rule_id="ir_v641_treas_lock_hedged_item",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("treasury lock"), EToken("{fy}")),
            or_series=("hedged item", "hedging instrument"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
]
