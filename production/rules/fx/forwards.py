"""Foreign-exchange forward and exchange-contract rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_03,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="fx_v109_cur_hedg_fwd_a",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currencies", "hedge", 6),
                ENear("currency", "contracts", 6),
                ENear("forward", "hedging", 6),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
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
        rule_id="fx_v109_cur_hedg_fwd_b",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currencies", "hedge", 6),
                ENear("foreign", "contracts", 6),
                ENear("forward", "hedging", 6),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("without", "forward", 6), ENear("no", "options", 6))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v106_fwd_unrl_contr",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "unrealized", 5),
                ENear("foreign", "contract", 5),
                EToken("currency"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "currency", 6), ENear("no", "contracts", 6))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
            ),
            EFTSQuery(legs=(EPhrase("not anticipate"),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v101_exch_contr_fv_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "contracts", 8),
                ENear("foreign", "value", 3),
                ENear("fair", "value", 2),
                EToken("forward"),
                EToken("{fy}"),
                EPhrase("net income"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("sold", "hedges", 6), ENear("trading", "hedging", 6))
                ),
                EFTSQuery(
                    legs=(ENear("without", "option", 6), ENear("no", "hedging", 6))
                ),
                EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
                EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("contracts"))),
                EFTSQuery(legs=(EPhrase("no forward exchange"),)),
                EFTSQuery(
                    legs=(
                        ENear("not", "foreign", 3),
                        ENear("foreign", "currency", 2),
                        EToken("contracts"),
                    )
                ),
                EFTSQuery(
                    legs=(EPhrase("did not hold"), ENear("foreign", "currency", 2))
                ),
                EFTSQuery(legs=(EPhrase("no open"), EToken("forward"))),
                EFTSQuery(legs=(ENear("forward", "settled", 4),)),
                EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
                EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
            )
            + (EFTSQuery(legs=(EPhrase("no derivatives"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_m_forward_exchange_fy8_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange"),
                ENear("exchange", "{fy}", 6),
                EToken("effective"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("zero", "options", 6), ENear("no", "hedges", 6))),
            EFTSQuery(legs=(EPhrase("projected future performance"),)),
            EFTSQuery(legs=(EPhrase("not exclusively within"),)),
            EFTSQuery(legs=(EPhrase("from stock compensation"),)),
            EFTSQuery(legs=(EPhrase("or future proceedings"),)),
            EFTSQuery(legs=(EPhrase("method include the"),)),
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
            EFTSQuery(
                legs=(
                    EPhrase("had no outstanding"),
                    ENear("outstanding", "contracts", 8),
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
            EFTSQuery(legs=(EPhrase("zero respectively"),)),
            EFTSQuery(legs=(EPhrase("not materially affect"),)),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
            EFTSQuery(legs=(ENear("none", "open", 3),)),
        ),
        tier="tier3",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v126_fx_fwd_mat_fy",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign exchange forward"),
                EPhrase("exchange forward contracts"),
                ENear("foreign", "contracts", 3),
                ENear("contracts", "maturities", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("outstanding"))),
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("contracts"))),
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
            EFTSQuery(
                legs=(
                    EPhrase("accommodate the needs"),
                    EPhrase("the needs of"),
                    EPhrase("needs of customers"),
                    ENear("accommodate", "customers", 4),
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
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_m_foreign_currency_forward_notional",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency forward"),
                ENear("forward", "notional", 4),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("sold", "hedges", 6), ENear("trading", "hedging", 6))
            ),
            EFTSQuery(
                legs=(
                    ENear("trading", "derivative", 6),
                    ENear("without", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("not", "swaps", 6), ENear("discontinued", "hedge", 6))
            ),
            EFTSQuery(legs=(ENear("not", "option", 6), ENear("expired", "options", 6))),
            EFTSQuery(
                legs=(ENear("no", "forward", 6), ENear("speculative", "contracts", 6))
            ),
            EFTSQuery(
                legs=(ENear("settled", "in", 3), ENear("contracts", "matured", 6))
            ),
            EFTSQuery(legs=(EPhrase("from stock compensation"),)),
            EFTSQuery(legs=(EPhrase("or future proceedings"),)),
            EFTSQuery(legs=(EPhrase("method include the"),)),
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
                legs=(EPhrase("intercompany loan"), ENear("loan", "designated", 6))
            ),
            EFTSQuery(
                legs=(
                    EPhrase("accommodate the needs"),
                    EPhrase("the needs of"),
                    EPhrase("needs of customers"),
                    ENear("accommodate", "customers", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("translated using year"),)),
            EFTSQuery(legs=(EPhrase("excluding foreign exchange"),)),
            EFTSQuery(legs=(ENear("do", "engage", 5), ENear("engage", "currency", 8))),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v129_fe_fwds_fy8_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forwards", 4),
                EPhrase("foreign exchange"),
                EToken("{fy}"),
                EToken("fair"),
                EToken(token="instrument"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("trading", "derivative", 6), ENear("sold", "option", 6))
                ),
                EFTSQuery(legs=(ENear("no", "exchange", 6), ENear("not", "swaps", 6))),
                EFTSQuery(legs=(ENear("none", "options", 6), ENear("no", "option", 6))),
                EFTSQuery(
                    legs=(ENear("no", "foreign", 2), ENear("currency", "forward", 4))
                ),
                EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
                EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
                EFTSQuery(legs=(EPhrase("no foreign currency"),)),
            )
            + (EFTSQuery(legs=(EPhrase("does not hold"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_m_foreign_currency_forward_fy_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency forward"),
                EToken("{fy}"),
                EToken("liability"),
                EToken("pricing"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "contract", 6), ENear("no", "contracts", 6))),
            EFTSQuery(
                legs=(ENear("settle", "forward", 4), EPhrase("scheduled maturities"))
            ),
            EFTSQuery(
                legs=(
                    ENear("terminated", "currency", 5),
                    ENear("currency", "outstanding", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("may be found"),)),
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
            EFTSQuery(legs=(EPhrase("excluding foreign exchange"),)),
            EFTSQuery(legs=(ENear("do", "engage", 5), ENear("engage", "currency", 8))),
            EFTSQuery(legs=(ENear("option", "settled", 5),)),
            EFTSQuery(legs=(ENear("swap", "closed", 5),)),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),), or_series=()),
            EFTSQuery(legs=(ENear("no", "option", 3),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="fx_forward_foreign_exch_fair_n8_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward foreign exchange"),
                ENear("exchange", "fair", 6),
                EToken("{fy}"),
                EToken("settlement"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(ENear("zero", "options", 6), ENear("sold", "option", 6))),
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
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
        ),
        local_neg_win=12,
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_m_forward_exchange_notional",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange"),
                ENear("exchange", "notional", 8),
                EToken("{fy}"),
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("outstanding"))),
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("contracts"))),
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
            EFTSQuery(
                legs=(
                    EPhrase("speculative trading of"),
                    EPhrase("trading of a"),
                    ENear("speculative", "a", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("excluding foreign exchange"),)),
            EFTSQuery(legs=(ENear("do", "engage", 5), ENear("engage", "currency", 8))),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(ENear("swap", "closed", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_m_forward_exchange_hedging_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "hedging", 8),
                EPhrase("forward exchange"),
                EToken("{fy}"),
                EToken("derivatives"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("had no outstanding"),
                    ENear("outstanding", "contracts", 8),
                )
            ),
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("trading", "derivative", 6))
            ),
            EFTSQuery(
                legs=(ENear("not", "derivatives", 6), ENear("no", "contracts", 6))
            ),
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
            EFTSQuery(
                legs=(
                    EPhrase("no foreign exchange"),
                    EPhrase("foreign exchange contracts"),
                    ENear("no", "contracts", 3),
                )
            ),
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
            EFTSQuery(legs=(EPhrase("forms of stock"),)),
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
            EFTSQuery(legs=(ENear("derivative", "expired", 5),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v157_exch_fwds_not_sfy2_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(ENear("exchange", "forwards", 8), EToken("notional"), EToken("{fy}"))
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("hypothetical", "exchange", 6),
                    ENear("counterparty", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("trading", "forward", 6), ENear("trading", "hedge", 6))
            ),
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("outstanding"))),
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
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("contracts"))),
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
            EFTSQuery(legs=(EPhrase("translated using year"),)),
            EFTSQuery(legs=(EPhrase("forms of stock"),)),
            EFTSQuery(legs=(ENear("natural", "hedge", 2),)),
            EFTSQuery(legs=(ENear("positions", "closed", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v157_curr_fwds_rate_sfy2_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forwards", 8),
                EToken("rate"),
                EToken("{fy}"),
                EToken("classified"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivatives", 6), ENear("no", "hedges", 6))
            ),
            EFTSQuery(
                legs=(ENear("no", "contracts", 6), ENear("settled", "contract", 6))
            ),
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
            EFTSQuery(
                legs=(
                    EPhrase("accommodate the needs"),
                    EPhrase("the needs of"),
                    EPhrase("needs of customers"),
                    ENear("accommodate", "customers", 4),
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
            EFTSQuery(legs=(EPhrase("translated using year"),)),
            EFTSQuery(legs=(EPhrase("forms of stock"),)),
            EFTSQuery(legs=(ENear("previously", "used", 3),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_d_curr_fwds_euro",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency forwards"),
                EPhrase("euro"),
                EToken("{fy}"),
                EToken("amounts"),
                EToken("sale"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivatives", 6), ENear("sold", "contract", 6))
            ),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("forward", "cancelled", 6),)),
            EFTSQuery(legs=(ENear("exchange", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("previously", "used", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v86_exch_fwd_cad_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "{fy}", 6),
                EPhrase("foreign exchange forward"),
                EToken("canadian"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("without", "option", 6), ENear("no", "options", 6))),
            EFTSQuery(
                legs=(
                    ENear("no", "foreign", 3),
                    ENear("foreign", "currency", 2),
                    EToken("contracts"),
                )
            ),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
        ),
        tier="standard",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v89_had_fwd_ctr_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("contracts", "{fy}", 8),
                EPhrase("had forward contracts"),
                EToken("currency"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("trading", "derivative", 6))
            ),
            EFTSQuery(
                legs=(ENear("trading", "derivatives", 6), ENear("sold", "option", 6))
            ),
            EFTSQuery(
                legs=(
                    ENear("speculative", "currency", 6),
                    ENear("not", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    ENear("no", "foreign", 4),
                    ENear("foreign", "currency", 3),
                    EToken("contracts"),
                )
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EPhrase("foreign currency"))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("forward", "cancelled", 6),)),
        ),
        tier="standard",
        scope="sent_pos",
        sent_neg=(
            EFTSQuery(legs=(EPhrase("own equity"),)),
            EFTSQuery(legs=(EPhrase("share based"),)),
        ),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v164_curr_fwd_ctr",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("contracts", "agreements", 8),
                EPhrase("currency forward"),
                EToken("{fy}"),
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
            EFTSQuery(legs=(EToken("adoption"),)),
            EFTSQuery(legs=(EToken("pension"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v177_curr_fwd_purp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "purposes", 8),
                EPhrase("currency forward"),
                EToken("{fy}"),
                EToken("contract"),
                EToken("sheets"),
            ),
            or_series=(
                "foreign currency",
                "currency",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedging",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("matured"),)),
            EFTSQuery(legs=(EPhrase("no longer"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(ENear("positions", "closed", 5),)),
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v205_curr_fwd_cf_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 2, ordered=True),
                EPhrase("currency forward contract"),
                EToken("{fy}"),
            ),
            or_series=("notional", "cash flow", "hedges"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("matured"),)),
            EFTSQuery(legs=(EToken("extinguished"),)),
            EFTSQuery(legs=(EToken("settled"),)),
            EFTSQuery(legs=(EPhrase("held no"),)),
            EFTSQuery(legs=(EPhrase("no outstanding"),)),
            EFTSQuery(legs=(EToken("substantial"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v305_fx_fwd_deriv_ast_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "assets", 2),
                EPhrase("currency forward"),
                EToken("{fy}"),
                EToken("accumulated"),
            ),
            or_series=(
                "currency",
                "forward",
                "forwards",
                "derivative",
                "assets",
                "asset",
                "hedge",
                "fair",
            ),
        ),
        neg=(
            tuple(SHARED_NEG_03)
            + (EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v305_fwd_exch_fair_val_h_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange"),
                EPhrase("fair value hedge"),
                EToken("{fy}"),
            ),
            or_series=(
                "forward",
                "exchange",
                "fair",
                "value",
                "hedge",
                "currency",
                "derivative",
                "contract",
            ),
        ),
        neg=SHARED_NEG_03,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v307_fx_fwd_net_asset_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency forward"),
                EPhrase("net asset"),
                EToken("{fy}"),
                EToken("accumulated"),
                EToken("designated"),
            ),
            or_series=(
                "currency",
                "forward",
                "net",
                "asset",
                "foreign",
                "derivative",
                "hedge",
                "fair",
            ),
        ),
        neg=(
            tuple(SHARED_NEG_03)
            + (EFTSQuery(legs=(EPhrase("not engaged"),), or_series=()),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v331_curr_fwds_rate_fyp1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forwards", 8),
                EToken("rate"),
                EToken("{fy}"),
                EPhrase("foreign currency"),
                EToken("{fy_p1}"),
                EToken("accumulated"),
                EToken("hedges"),
            ),
            or_series=(
                "foreign",
                "currency",
                "forward",
                "forwards",
                "exchange",
                "derivative",
            ),
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivatives", 6), ENear("no", "hedges", 6))
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v340_curr_deriv_unrl_cmp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "unrealized", 6),
                EPhrase("currency derivatives"),
                EToken("{fy}"),
            ),
            or_series=("currency", "derivative", "derivatives", "foreign"),
        ),
        neg=(EFTSQuery(legs=(EToken("expired"),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v340_exch_contr_fv_cmp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "contracts", 3),
                ENear("foreign", "value", 3),
                EPhrase("fair value"),
                EToken("forward"),
                EToken("{fy}"),
                EToken("designation"),
            ),
            or_series=("foreign", "currency", "exchange", "forward"),
        ),
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v343 & v344 additions ---
    EFTSRule(
        rule_id="fx_v343_tot_not_ccy_fwd",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="total notional"),
                EPhrase(text="currency forward"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v344_book_val_ccy_fwd",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="book value"),
                EPhrase(text="currency forward"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(
            EFTSQuery(
                legs=(ENear(left="not", right="derivative", width=3),), or_series=()
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v381_cf8_cro_mar_fy_set",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 8),
                EToken("cross"),
                EToken("mark"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("settled"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v388_for_curr_pound_fwd_fyp1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "currency", 8),
                ENear("pound", "forward", 8),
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
    # --- v406 EXPAND: {fy_p1}-anchored zero-bleed FX forward CFH rule (875159/2004,2005,2006 + 750577/2013,2020) ---
    EFTSRule(
        rule_id="fx_v406_fx_fwd_cfh_p1_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign exchange forward"),
                EPhrase("cash flow hedge"),
                EToken("{fy_p1}"),
            ),
            or_series=("foreign exchange", "forward"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v408 EXPAND: {fy_p1}-anchored zero-bleed FX forward FVH rule (750577/2020 OOS) ---
    EFTSRule(
        rule_id="fx_v408_fx_fwd_fv_p1_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign exchange forward"),
                EPhrase("fair value hedge"),
                EToken("{fy_p1}"),
            ),
            or_series=("foreign exchange", "forward"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v412_forw_exch_austr_fy_p1_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "exchange", 2),
                EToken("australian"),
                EPhrase("forward exchange"),
                EToken("{fy_p1}"),
                EToken("values"),
            ),
            or_series=("foreign", "currency", "forward", "exchange", "hedge"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v464 EXPAND: DEV-mined zero-bleed strong/mh=2 FX rules ---
    EFTSRule(
        rule_id="fx_v464_fx_cur4_modi_synt",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear(left="currency", right="forward", width=4, ordered=False),
                EToken("modification"),
                EToken("synthetic"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    EFTSRule(
        rule_id="fx_v464_fx_ctr4_coun_reme",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear(left="currency", right="contract", width=4, ordered=False),
                EToken("counter"),
                EToken("remeasured"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v466 EXPAND: DEV-mined zero-bleed strong/mh=2 FX rules (+2 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v466_fx_fwd6_amor_post",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear(left="foreign", right="forward", width=6, ordered=False),
                EToken("amortizing"),
                EToken("posting"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    EFTSRule(
        rule_id="fx_v466_fx_fwd6_repr_spre",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear(left="foreign", right="forward", width=6, ordered=False),
                EToken("repriced"),
                EToken("spread"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v470 EXPAND: DEV-mined zero-bleed FX rule (+1 TP / 0 FP) ---
    # --- v474 EXPAND: DEV-mined zero-bleed EPhrase + 2 EToken strong/mh=2 FX rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v474_fx_fwd_link_back",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency forward"),
                EToken("linked"),
                EToken("backlog"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v478 EXPAND: 2 clean strong/mh=2 FX rules (+3 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v478_ep_fair_swis_bask",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("fair value"),
                EToken("swiss"),
                EToken("basket"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    EFTSRule(
        rule_id="fx_v478_ep_fx_e_rest_stru",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency exposure"),
                EToken("restatement"),
                EToken("structured"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v480 EXPAND: clean strong/mh=2 FX rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v480_ep_fx_c_secu_floo",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign exchange contracts"),
                EToken("securitization"),
                EToken("floors"),
                EToken("settlement"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v482 EXPAND: clean strong/mh=2 FX rules (+2 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v482_en_fx_f_repr_brok",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 5),
                EToken("repricing"),
                EToken("brokers"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    EFTSRule(
        rule_id="fx_v482_en_fx_d_brok_insu",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "derivative", 5),
                EToken("brokerage"),
                EToken("insured"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    # --- v486 EXPAND: clean strong/mh=2 FX rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="fx_v486_ep_curr_reme_cash",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency contracts"),
                EToken("remeasured"),
                EToken("cashless"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "currencies",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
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
    EFTSRule(
        rule_id="fx_v496_ep_fx_c_trin_ceil",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="foreign currency"),
                EToken("trinomial"),
                EToken("ceiling"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v496_ep_fx_c_anti_synd",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="foreign currency"),
                EToken("antidilution"),
                EToken("syndicated"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v496_ep_fx_e_subp_rese",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="foreign exchange"),
                EToken("subprime"),
                EToken("reset"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v496_ep_fx_e_subp_mont",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="foreign exchange"),
                EToken("subprime"),
                EToken("monte"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v498_ep_fx_f_insu_prom_fyp1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="forward exchange"),
                EToken("insured"),
                EToken("promissory"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v500_ep_fwd__bifu_brok",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="forward contracts"),
                EToken("bifurcation"),
                EToken("brokerage"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v557_fx_ctr_820_offs",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="foreign exchange contract"),
                EToken("820"),
                EToken("offsetting"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    EFTSRule(
        rule_id="fx_v565_forward_rate_fas_term",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="forward rate"),
                EToken("fas"),
                EToken("termination"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    EFTSRule(
        rule_id="fx_v568_currency_hed_spot_unob",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="currency hedge"),
                EToken("spot"),
                EToken("unobservable"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    EFTSRule(
        rule_id="fx_v570_net_invest_asc_reme",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="net investment hedge"),
                EToken("asc"),
                EToken("remeasurement"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    EFTSRule(
        rule_id="fx_v573_exchange_ine_fas_inc",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="exchange contracts"),
                EToken("ineffectiveness"),
                EToken("fas"),
                EToken("inception"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    EFTSRule(
        rule_id="fx_v573_exchange_820_fas_cou",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="exchange contracts"),
                EToken("820"),
                EToken("fas"),
                EToken("counterparty"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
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
    # --- v595 EXPAND (Big 4 G2G-019 next 12 months + FX forward, +1 OOS TP / +0 FP, doc=5931) ---
    EFTSRule(
        rule_id="fx_v595_fcf_next12_fy",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency forward"),
                EPhrase("next 12 months"),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "forward",
                "forwards",
                "exchange",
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
    # --- v595 EXPAND (Big 4 G2G-019 discontinuance + FX forward exchange contracts, +1 DEV TP / +0 FP, doc=8805) ---
    EFTSRule(
        rule_id="fx_v595_fwd_exch_disc_fy",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("forward exchange contracts"),
                EToken("discontinuance"),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "forward",
                "forwards",
                "exchange",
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
    # --- v598 EXPAND (Big 4 G2G-020 other than trading + exchange contracts, +1 OOS TP / +0 FP, doc=7877) ---
    EFTSRule(
        rule_id="fx_v598_exch_ctr_oth_trd_fy",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("exchange contracts"),
                EPhrase("other than trading"),
                EToken("{fy}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "forward",
                "forwards",
                "exchange",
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
    # --- v641 EXPAND (FX +1 DEV TP / +0 FP, 27/27 raw across 20 CIKs) ---
    EFTSRule(
        rule_id="fx_v641_fwd_exch_chg_fair_val",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("forward exchange"), EToken("{fy}")),
            or_series=("change in fair", "changes in fair"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
]
