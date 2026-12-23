"""Era-bounded pre-2009 foreign-exchange derivative rules (era_max <= 2008)."""

from production.rules.common import (
    SHARED_NEG_02,
    SHARED_NEG_05,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="fx_v100_curr_contr_unrl_04a",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "contracts", 3),
                ENear("foreign", "contracts", 3),
                ENear("currency", "unrealized", 3),
                EToken("forward"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("not", "designated", 2),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_d_foreign_forward_p04_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "forward", 2),
                ENear("forward", "contracts", 2),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "use", 2),)),
            EFTSQuery(legs=(EPhrase("these fluctuations may"),)),
            EFTSQuery(legs=(EPhrase("prior to joining"),)),
            EFTSQuery(legs=(EPhrase("not to participate"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(ENear("option", "settled", 3),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="fx_m_currency_forward_pre04_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("currency forward"), EToken("{fy}"), EToken("interest"))
        ),
        neg=(
            EFTSQuery(
                legs=(EPhrase("held no foreign"), EPhrase("foreign currency forward"))
            ),
            EFTSQuery(legs=(EPhrase("reached maturity"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("net cash amount"), EToken("settled"))),
            EFTSQuery(legs=(EPhrase("terminated"), EPhrase("scheduled maturity"))),
            EFTSQuery(legs=(EPhrase("matured and settle"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(
                legs=(EPhrase("held no"), ENear("cross", "currency", 6), EToken("{fy}"))
            ),
            EFTSQuery(legs=(EPhrase("contracts were extinguished"),)),
            EFTSQuery(
                legs=(
                    EPhrase("does not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("does", "foreign", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("do not use"),
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    EPhrase("foreign currency forward"),
                    ENear("do", "forward", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("not", "currency", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not currently involved"),
                    ENear("involved", "foreign", 8),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any forward"),
                    EPhrase("any forward foreign"),
                    ENear("did", "foreign", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no material hedge"),
                    EPhrase("material hedge contracts"),
                    ENear("no", "contracts", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("exempts both foreign"),
                    EPhrase("both foreign exchange"),
                    ENear("exempts", "exchange", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("forward contracts have"),
                    EPhrase("contracts have been"),
                    EPhrase("have been settled"),
                    ENear("forward", "settled", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any derivative"),
                    ENear("not", "derivative", 5),
                )
            ),
            EFTSQuery(legs=(EPhrase("not currently use"), ENear("use", "foreign", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("do not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("do", "foreign", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(legs=(EPhrase("except for unleveraged"),)),
            EFTSQuery(
                legs=(
                    EPhrase("can include the"),
                    EPhrase("include the use"),
                    EPhrase("the use of"),
                    EPhrase("use of derivative"),
                    ENear("can", "derivative", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("non cash effects"),
                    EPhrase("cash effects of"),
                    EPhrase("effects of the"),
                    EPhrase("of the accounting"),
                    ENear("non", "accounting", 5),
                )
            ),
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("not", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no forward exchange"),)),
            EFTSQuery(
                legs=(
                    EPhrase("no foreign exchange"),
                    EPhrase("foreign exchange contracts"),
                    ENear("no", "contracts", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no foreign exchange"),)),
            EFTSQuery(
                legs=(EPhrase("no currency forward"), ENear("no", "outstanding", 3))
            ),
            EFTSQuery(legs=(EPhrase("no currency swaps"),)),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any foreign"),
                    ENear("not", "foreign", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not use"),
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    ENear("did", "currency", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no open foreign"),)),
            EFTSQuery(legs=(EPhrase("no outstanding foreign"),)),
            EFTSQuery(
                legs=(
                    EPhrase("had no net"),
                    EPhrase("no net exposure"),
                    ENear("had", "exposure", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no net exposure"),
                    EPhrase("net exposure to"),
                    ENear("no", "to", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have an"),
                    EPhrase("have an open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("from time to"),
                    EPhrase("time to time"),
                    EPhrase("to time use"),
                    ENear("from", "use", 4),
                    ENear("use", "forward", 6),
                )
            ),
            EFTSQuery(
                legs=(EPhrase("intercompany loan"), ENear("loan", "designated", 6))
            ),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "forward", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("accommodate the needs"),
                    EPhrase("the needs of"),
                    EPhrase("needs of customers"),
                    ENear("accommodate", "customers", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("translated using year"),)),
            EFTSQuery(legs=(EPhrase("forms of stock"),)),
            EFTSQuery(legs=(EPhrase("effect of nonperformance"),)),
            EFTSQuery(
                legs=(
                    EPhrase("speculative trading of"),
                    EPhrase("trading of a"),
                    ENear("speculative", "a", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("excluding foreign exchange"),)),
            EFTSQuery(legs=(ENear("do", "engage", 5), ENear("engage", "currency", 8))),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(ENear("option", "settled", 5),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_d_currency_swaps_p04_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "swaps", 6),
                EToken("currency"),
                EToken("{fy}"),
                EToken("portion"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "contracts", 6), ENear("settled", "swaps", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(ENear("were", "canceled", 3),), or_series=()),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_p04_currency_derivatives_6_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "derivatives", 6),
                EToken("currency"),
                EToken("{fy}"),
                EToken(token="unrealized"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("does not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("does", "foreign", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("do not use"),
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    EPhrase("foreign currency forward"),
                    ENear("do", "forward", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("not", "currency", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not currently involved"),
                    ENear("involved", "foreign", 8),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any forward"),
                    EPhrase("any forward foreign"),
                    ENear("did", "foreign", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no material hedge"),
                    EPhrase("material hedge contracts"),
                    ENear("no", "contracts", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("exempts both foreign"),
                    EPhrase("both foreign exchange"),
                    ENear("exempts", "exchange", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("forward contracts have"),
                    EPhrase("contracts have been"),
                    EPhrase("have been settled"),
                    ENear("forward", "settled", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any derivative"),
                    ENear("not", "derivative", 5),
                )
            ),
            EFTSQuery(legs=(EPhrase("not currently use"), ENear("use", "foreign", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("do not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("do", "foreign", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(legs=(EPhrase("except for unleveraged"),)),
            EFTSQuery(
                legs=(
                    EPhrase("can include the"),
                    EPhrase("include the use"),
                    EPhrase("the use of"),
                    EPhrase("use of derivative"),
                    ENear("can", "derivative", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("non cash effects"),
                    EPhrase("cash effects of"),
                    EPhrase("effects of the"),
                    EPhrase("of the accounting"),
                    ENear("non", "accounting", 5),
                )
            ),
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("had no foreign"),
                    EPhrase("no foreign currency"),
                    ENear("had", "currency", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not party to"),
                    EPhrase("party to any"),
                    EPhrase("to any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("not", "currency", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no forward exchange"),)),
            EFTSQuery(
                legs=(
                    EPhrase("no foreign exchange"),
                    EPhrase("foreign exchange contracts"),
                    ENear("no", "contracts", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no foreign exchange"),)),
            EFTSQuery(legs=(EPhrase("no currency forward"),)),
            EFTSQuery(legs=(EPhrase("no currency swaps"),)),
            EFTSQuery(
                legs=(
                    EPhrase("not hold any"),
                    EPhrase("hold any foreign"),
                    ENear("not", "foreign", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    ENear("not", "currency", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not use"),
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    ENear("did", "currency", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no open foreign"),)),
            EFTSQuery(legs=(EPhrase("no outstanding foreign"),)),
            EFTSQuery(
                legs=(
                    EPhrase("had no net"),
                    EPhrase("no net exposure"),
                    ENear("had", "exposure", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no net exposure"),
                    EPhrase("net exposure to"),
                    ENear("no", "to", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have an"),
                    EPhrase("have an open"),
                    ENear("did", "open", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("from time to"),
                    EPhrase("time to time"),
                    EPhrase("to time use"),
                    ENear("from", "use", 4),
                    ENear("use", "forward", 6),
                )
            ),
            EFTSQuery(
                legs=(EPhrase("intercompany loan"), ENear("loan", "designated", 6))
            ),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "forward", 8))),
            EFTSQuery(
                legs=(
                    EPhrase("accommodate the needs"),
                    EPhrase("the needs of"),
                    EPhrase("needs of customers"),
                    ENear("accommodate", "customers", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("translated using year"),)),
            EFTSQuery(legs=(EPhrase("forms of stock"),)),
            EFTSQuery(legs=(EPhrase("effect of nonperformance"),)),
            EFTSQuery(
                legs=(
                    EPhrase("speculative trading of"),
                    EPhrase("trading of a"),
                    ENear("speculative", "a", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("excluding foreign exchange"),)),
            EFTSQuery(legs=(ENear("do", "engage", 5), ENear("engage", "currency", 8))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_p04_fwd_exch_fy_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange"),
                EToken("contracts"),
                EToken("{fy}"),
                EToken(token="payable"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("zero", "options", 6), ENear("sold", "option", 6))
                ),
                EFTSQuery(
                    legs=(ENear("no", "hedging", 6), ENear("zero", "options", 6))
                ),
                EFTSQuery(
                    legs=(
                        EPhrase("do not currently"),
                        EPhrase("forward exchange contracts"),
                    )
                ),
                EFTSQuery(
                    legs=(ENear("no", "hedges", 5), ENear("hedges", "outstanding", 6))
                ),
                EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
                EFTSQuery(legs=(ENear("translation", "only", 3),)),
            )
            + (
                EFTSQuery(legs=(EPhrase("hypothetical"),)),
                EFTSQuery(legs=(ENear("not", "use", 3),)),
            )
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v93_pre04_for_curr_hedges",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                ENear("currency", "hedge", 5),
                ENear("currency", "hedges", 7),
                EToken("{fy}"),
                EToken(token="gross"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(ENear("natural", "hedge", 2),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v121_fwd_exch_ctr_mat_pre04",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange contracts"),
                EToken("maturing"),
                EToken("{fy}"),
                EToken("losses"),
            )
        ),
        neg=(EFTSQuery(legs=(EPhrase("no foreign currency"),)),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v153_hedge_curr_pre08",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("hedging", "currency", 6),
                ENear("hedge", "currency", 6),
                EPhrase("foreign currency"),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign currency",
                "forward",
                "swap",
                "swaps",
                "hedging",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("did", "not", 2), EToken("hold"))),
            EFTSQuery(legs=(ENear("may", "enter", 3),)),
            EFTSQuery(legs=(ENear("no", "outstanding", 4),)),
            EFTSQuery(legs=(ENear("none", "remained", 4),)),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
        ),
        tier="standard",
        scope="sent_fy5",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v155_for_hedg_ctr_pre08",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "hedging", 8),
                ENear("hedging", "contracts", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign currency",
                "forward",
                "swap",
                "swaps",
                "hedging",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(ENear("may", "enter", 3),)),
            EFTSQuery(legs=(ENear("no", "outstanding", 4),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("safe harbor"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v161_for_vol_pre08",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "volume", 7),
                EPhrase("foreign currency"),
                EToken("{fy}"),
                EToken(token="offset"),
            ),
            or_series=(
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "hedges",
                "hedging",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(ENear("not", "accounted", 2), EToken("for"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v179_curr_rates_deriv_pre08",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "rates", 8),
                ENear("currency", "derivative", 8),
                EToken("{fy}"),
                EToken("hedges"),
                EToken("term"),
            ),
            or_series=(
                "foreign currency",
                "forward",
                "swap",
                "swaps",
                "hedging",
                "derivative",
            ),
        ),
        neg=(
            (
                EFTSQuery(legs=(EToken("hypothetical"), ENear("no", "outstanding", 3))),
                EFTSQuery(legs=(EPhrase("does not"),)),
                EFTSQuery(legs=(EToken("terminated"),)),
                EFTSQuery(legs=(ENear("contracts", "liquidated", 6),)),
            )
            + (EFTSQuery(legs=(ENear("no", "derivatives", 2), EToken("outstanding"))),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v180_for_exch_ctr_fyp1_pre08",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                ENear("exchange", "contract", 6, ordered=True),
                EToken("{fy_p1}"),
                EToken("activities"),
            ),
            or_series=(
                "foreign currency",
                "forward",
                "swap",
                "swaps",
                "hedging",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("investments"),)),
            EFTSQuery(legs=(EToken("without"),)),
            EFTSQuery(legs=(ENear("options", "matured", 6),)),
            EFTSQuery(legs=(ENear("forward", "settled", 6),)),
            EFTSQuery(legs=(ENear("forward", "expired", 6),)),
            EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v266_fx_ctr_not_pre01_m5",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("foreign", "exchange", 2),
                EToken("contracts"),
                EToken("notional"),
                EToken("hedge"),
                EToken("hedging"),
            )
        ),
        neg=(
            (
                EFTSQuery(legs=(ENear("no", "outstanding", 3),)),
                EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
                EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
                EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
                EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
                EFTSQuery(legs=(ENear("contracts", "terminated", 6),)),
                EFTSQuery(legs=(ENear("contracts", "matured", 6),)),
            )
            + (EFTSQuery(legs=(EPhrase("did not hold"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="fx_v279_european_fcons_2000_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("european"),
                ENear("forward", "contracts", 3),
                EToken("power"),
            )
        ),
        neg=(SHARED_NEG_02 + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v279_german_excons_2000_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EToken("{fy}"), EToken("german"), ENear("exchange", "contracts", 3)),
            or_series=(
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "hedging",
                "derivative",
                "derivatives",
            ),
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v279_asian_fcons_2000_m3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EToken("{fy}"), EToken("asian"), ENear("forward", "contracts", 3))
        ),
        neg=SHARED_NEG_02[1:],
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v279_brazilian_excons_2000_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("brazilian"),
                ENear("exchange", "contracts", 3),
            ),
            or_series=(
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "hedging",
                "derivative",
                "derivatives",
            ),
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v251_fx_swaps_not_hedge_pre01",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "exchange", 2),
                EToken("swaps"),
                EToken("notional"),
                EToken("hedge"),
                EToken("{fy}"),
                EToken("liability"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("no", "foreign", 3),
                    ENear("foreign", "currency", 2),
                    EToken("contracts"),
                )
            ),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="fx_v335_for_exch_ctr_fyp1_cmp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "contract", 6, ordered=True),
                EPhrase("foreign currency"),
                EToken("{fy_p1}"),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign currency",
                "forward",
                "swap",
                "swaps",
                "hedging",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("not material"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v340_pre04_for_curr_cmp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "hedge", 6),
                ENear("currency", "hedges", 7),
                EPhrase("foreign currency"),
                EToken("{fy}"),
            ),
            or_series=("foreign", "currency", "hedge", "hedges"),
        ),
        neg=SHARED_NEG_05,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v410_fwd_ster_pnds_hg_fy",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange"),
                EToken("pounds"),
                EToken("sterling"),
                EToken("hedge"),
                EToken("{fy}"),
            ),
            or_series=("forward", "exchange", "currency", "hedge"),
        ),
        neg=tuple(SHARED_NEG_02[:3]),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
]
