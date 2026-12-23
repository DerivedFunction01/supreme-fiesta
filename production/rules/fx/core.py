"""General and modern foreign-exchange derivative rules."""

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
        rule_id="fx_v111_ctr_val_loss_a",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "contract", 2),
                ENear("foreign", "value", 6),
                ENear("foreign", "loss", 6),
                EToken("forward"),
                EToken("{fy}"),
                EToken(token="settlement"),
                EToken("warrants"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivative", 6),
                    ENear("settled", "forward", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no foreign exchange"),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v107_exch_fair_trans",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "contracts", 4),
                ENear("contract", "fair", 4),
                ENear("derivative", "transaction", 4),
                EToken("foreign"),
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
        rule_id="fx_v107_exch_hedge_trans",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "contracts", 2),
                ENear("derivative", "transaction", 4),
                ENear("hedge", "contracts", 4),
                EToken("foreign"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
            ),
            EFTSQuery(legs=(ENear("derivative", "expired", 5),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v106_exch_denom_not",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "denominated", 5),
                ENear("derivative", "notional", 5),
                EToken("currency"),
                EToken("{fy}"),
                EToken("outstanding"),
                EToken("currencies"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivatives", 6),
                    ENear("matured", "swaps", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v101_fgn_contr_not_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "contract", 3),
                ENear("contracts", "fair", 3),
                ENear("notional", "value", 4),
                EToken("forward"),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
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
            EFTSQuery(legs=(EPhrase("did not hold"), ENear("foreign", "currency", 2))),
            EFTSQuery(legs=(EPhrase("no open"), EToken("forward"))),
            EFTSQuery(legs=(ENear("forward", "settled", 4),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v224_ctr_curs_cur_der_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("contracts", "currency", 8),
                EToken("derivatives"),
                EToken("currencies"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("not", "forwards", 6))
            ),
            EFTSQuery(
                legs=(
                    ENear("counterparty", "currency", 6),
                    ENear("canceled", "options", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivative", 6),
                    ENear("settled", "option", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("terminated", "forward", 6), ENear("no", "currency", 6))
            ),
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("dealer", "swap", 6))
            ),
            EFTSQuery(
                legs=(ENear("trading", "exchange", 6), ENear("brokers", "hedge", 6))
            ),
            EFTSQuery(legs=(ENear("no", "forward", 6), ENear("none", "exchange", 6))),
            EFTSQuery(legs=(ENear("none", "hedge", 6), ENear("not", "options", 6))),
            EFTSQuery(
                legs=(ENear("settled", "derivative", 5), ENear("derivative", "hold", 6))
            ),
            EFTSQuery(legs=(EPhrase("or future proceedings"),)),
            EFTSQuery(legs=(EPhrase("method include the"),)),
            EFTSQuery(
                legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
            ),
            EFTSQuery(
                legs=(ENear("not", "hold", 4), ENear("currency", "derivatives", 3))
            ),
            EFTSQuery(
                legs=(ENear("not", "use", 4), ENear("currency", "derivatives", 3))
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
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("zero respectively"),)),
            EFTSQuery(legs=(EPhrase("partially mitigate"),)),
            EFTSQuery(legs=(ENear("prepaid", "forward", 5),)),
            EFTSQuery(legs=(ENear("option", "settled", 5),)),
            EFTSQuery(legs=(EPhrase("not anticipate"),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="fx_o_currency_notional_n8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "notional", 8),
                EToken("{fy}"),
                EToken("recorded"),
                EToken("agreements"),
            ),
            or_series=(
                "foreign currency forward",
                "foreign currency forwards",
                "foreign currency swap",
                "foreign currency swaps",
                "foreign currency option",
                "foreign currency options",
                "foreign currency collar",
                "foreign currency collars",
                "foreign currency futures",
                "foreign currency derivative",
                "foreign currency derivatives",
                "foreign currency hedge",
                "foreign currency hedges",
                "foreign currency contract",
                "foreign currency contracts",
                "foreign exchange forward",
                "foreign exchange forwards",
                "foreign exchange swap",
                "foreign exchange swaps",
                "foreign exchange option",
                "foreign exchange options",
                "foreign exchange collar",
                "foreign exchange collars",
                "foreign exchange futures",
                "foreign exchange derivative",
                "foreign exchange derivatives",
                "foreign exchange hedge",
                "foreign exchange hedges",
                "foreign exchange contract",
                "foreign exchange contracts",
                "currency forward",
                "currency forwards",
                "currency swap",
                "currency swaps",
                "currency option",
                "currency options",
                "currency collar",
                "currency collars",
                "currency futures",
                "currency derivative",
                "currency derivatives",
                "currency hedge",
                "currency hedges",
                "currency contract",
                "currency contracts",
                "cross currency forward",
                "cross currency forwards",
                "cross currency swap",
                "cross currency swaps",
                "cross currency option",
                "cross currency options",
                "cross currency collar",
                "cross currency collars",
                "cross currency futures",
                "cross currency derivative",
                "cross currency derivatives",
                "cross currency hedge",
                "cross currency hedges",
                "cross currency contract",
                "cross currency contracts",
                "currency exchange forward",
                "currency exchange forwards",
                "currency exchange swap",
                "currency exchange swaps",
                "currency exchange option",
                "currency exchange options",
                "currency exchange collar",
                "currency exchange collars",
                "currency exchange futures",
                "currency exchange derivative",
                "currency exchange derivatives",
                "currency exchange hedge",
                "currency exchange hedges",
                "currency exchange contract",
                "currency exchange contracts",
                "non deliverable forward",
                "non deliverable forwards",
                "participating forward",
                "participating forwards",
                "forward exchange",
                "forward exchange contract",
                "forward exchange contracts",
                "forward currency",
                "forward currency contract",
                "forward currency contracts",
                "forward foreign exchange",
                "forward foreign currency",
                "euro forward",
                "euro forwards",
                "yen forward",
                "yen forwards",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("instruments reducing"),)),
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("not", "forwards", 6))
            ),
            EFTSQuery(legs=(ENear("no", "hedges", 6), ENear("expired", "options", 6))),
            EFTSQuery(
                legs=(ENear("without", "forward", 6), ENear("expired", "derivative", 6))
            ),
            EFTSQuery(legs=(ENear("without", "swap", 6), ENear("nil", "hedges", 6))),
            EFTSQuery(
                legs=(ENear("trading", "currency", 6), ENear("trading", "swap", 6))
            ),
            EFTSQuery(
                legs=(ENear("dealer", "swap", 6), ENear("counterparty", "forward", 6))
            ),
            EFTSQuery(
                legs=(ENear("settled", "in", 3), ENear("contracts", "matured", 6))
            ),
            EFTSQuery(
                legs=(ENear("futures", "matured", 4), ENear("matured", "{fy}", 6))
            ),
            EFTSQuery(
                legs=(ENear("none", "remained", 3), ENear("remained", "outstanding", 3))
            ),
            EFTSQuery(
                legs=(ENear("prior", "scheduled", 4), ENear("scheduled", "maturity", 3))
            ),
            EFTSQuery(legs=(EPhrase("from stock compensation"),)),
            EFTSQuery(legs=(EPhrase("or future proceedings"),)),
            EFTSQuery(legs=(EPhrase("method include the"),)),
            EFTSQuery(legs=(EPhrase("reached maturity"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("net cash amount"), EToken("settled"))),
            EFTSQuery(legs=(EPhrase("terminated"), EPhrase("scheduled maturity"))),
            EFTSQuery(legs=(EPhrase("matured and settle"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(
                legs=(EPhrase("held no"), ENear("cross", "currency", 6), EToken("{fy}"))
            ),
            EFTSQuery(legs=(EPhrase("contracts were extinguished"),)),
            EFTSQuery(legs=(EPhrase("nonmonetary notional"),)),
            EFTSQuery(legs=(ENear("such", "amount", 4), EPhrase("amount of currency"))),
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
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
            EFTSQuery(legs=(ENear("option", "settled", 5),)),
            EFTSQuery(legs=(ENear("swap", "closed", 5),)),
            EFTSQuery(legs=(ENear("exchange", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("were", "converted", 3),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_fxc_not_fy8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign exchange contracts"),
                ENear("contracts", "notional", 8),
                EToken("notional"),
                EToken("{fy}"),
                EToken("values"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("hypothetical", "exchange", 6),
                    ENear("speculative", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("trading", "hedging", 6), ENear("settled", "hedging", 6))
            ),
            EFTSQuery(
                legs=(ENear("terminated", "options", 6), ENear("no", "option", 6))
            ),
            EFTSQuery(
                legs=(ENear("not", "swaps", 5), ENear("swaps", "outstanding", 6))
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
            EFTSQuery(legs=(EPhrase("did not enter"),)),
            EFTSQuery(legs=(ENear("derivative", "expired", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_foreign_currency_hed_assets_n8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency hedge"),
                ENear("currency", "assets", 8),
                EToken("{fy}"),
                EToken("amortized"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("trading", "derivative", 6))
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
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_foreign_currency_der_outstanding_n8_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency derivative"),
                ENear("currency", "outstanding", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "hedges", 6), ENear("matured", "forward", 6))),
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
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v225_sp_15_hedges_currency_c2",
        risk_class="fx",
        pos=EFTSQuery(legs=(EPhrase("hedges currency"), EToken("{fy}"))),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_foreign_exchange_der_assets_n8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "assets", 8),
                EPhrase("foreign exchange derivative"),
                EToken("{fy}"),
            )
        ),
        neg=(),
        local_neg=(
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
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_m_foreign_currency_hedges_fy_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency hedges"),
                EToken("{fy}"),
                EToken("hedged"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("trading", "derivative", 6))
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
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_currency_derivatives_million_n8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "million", 8),
                EPhrase("currency derivatives"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "forward", 6), ENear("expired", "derivative", 6))
            ),
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("not", "contract", 6))
            ),
            EFTSQuery(legs=(ENear("without", "swap", 6), ENear("no", "hedges", 6))),
            EFTSQuery(
                legs=(ENear("matured", "forward", 5), ENear("forward", "{fy}", 6))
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
            EFTSQuery(legs=(EPhrase("effect of nonperformance"),)),
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v225_m6_fy_n8q_deno_hedg_fair_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("denominated", "hedged", 6),
                EToken("fair"),
                EToken("{fy}"),
                EToken("summarizes"),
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
        rule_id="fx_m_foreign_currency_hedges_hedge",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency hedges"),
                ENear("hedges", "hedge", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("sold", "options", 6))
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
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v180_10_flow_hedges_currency_exchang_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("flow hedges"),
                EPhrase("currency exchange contracts"),
                EToken("{fy}"),
                EToken("designated"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("zero", "options", 6), ENear("sold", "option", 6))),
            EFTSQuery(legs=(ENear("not", "forward", 6), ENear("without", "option", 6))),
            EFTSQuery(
                legs=(ENear("terminated", "hedge", 5), ENear("hedge", "inception", 6))
            ),
            EFTSQuery(legs=(ENear("not", "hedge", 5), ENear("hedge", "held", 6))),
            EFTSQuery(
                legs=(ENear("no", "foreign", 2), ENear("currency", "forward", 4))
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no foreign currency"),)),
            EFTSQuery(legs=(ENear("derivative", "expired", 5),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v225_c24_50_exposures_fy_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency hedge"),
                EToken("exposures"),
                EToken("{fy}"),
                EToken("currencies"),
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
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="fx_v180_08_derivatives_we_enter_currenc",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("derivatives we enter"), EToken("currency"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_m16_fx_derivs_sfas133_c1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "derivatives", 2),
                ENear("sfas", "133", 2),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v20_exchange_hedging_da_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "hedging", 6),
                ENear("derivative", "assets", 2),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivatives", 6),
                    ENear("matured", "swaps", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("without", "forward", 6), ENear("not", "forwards", 6))
            ),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v171_exch_term_assets_fyp1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "term", 8),
                ENear("exchange", "assets", 8),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency forward",
                "exchange rate",
                "currency swap",
                "hedges",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
            EFTSQuery(legs=(EPhrase("stock based compensation"),)),
            EFTSQuery(legs=(EPhrase("stockholders equity"),)),
            EFTSQuery(legs=(EPhrase("terminated"),)),
            EFTSQuery(legs=(EPhrase("from time to"),)),
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v172_exch_rights_assoc",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "rights", 6),
                ENear("exchange", "associated", 6),
                EToken("{fy}"),
                EPhrase(text="hedging activities"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency forward",
                "exchange rate",
                "currency swap",
                "hedges",
            ),
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
                EFTSQuery(legs=(EPhrase("classified as equity"),)),
                EFTSQuery(legs=(EPhrase("stock based compensation"),)),
                EFTSQuery(legs=(EPhrase("defined benefit"),)),
                EFTSQuery(legs=(EPhrase("expired"),)),
                EFTSQuery(legs=(EPhrase("settled"),)),
            )
            + (EFTSQuery(legs=(ENear("no", "derivatives", 2), EToken("outstanding"))),)
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v189_hedge_exchange_agreement_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("hedge", "exchange", 8),
                ENear("hedge", "agreement", 8),
                EToken("{fy_p1}"),
                EToken("contracts"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "collar",
                "collars",
                "derivative",
                "derivatives",
                "hedge",
                "hedges",
                "hedging",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(EToken("investments"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v201_deal_cont_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("deal contingent"), EToken("{fy}")),
            or_series=(
                "forward",
                "forwards",
                "foreign currency",
                "notional",
                "fair value",
                "hedge",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken("terminated"),)),),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v201_ndf_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("non deliverable"), EToken("{fy}"), EToken("hedges")),
            or_series=(
                "forward",
                "forwards",
                "foreign currency",
                "notional",
                "fair value",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminate"),)),
            EFTSQuery(legs=(EPhrase("held no"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v207_fe_sw2_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swaps", 2, ordered=True),
                EPhrase("foreign exchange"),
                EToken("{fy}"),
            ),
            or_series=("risk", "hedging", "notional", "fair value"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("none were outstanding"),)),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v277_canadian_csw_all_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("canadian"),
                ENear("currency", "swap", 3),
                EToken(token="offsetting"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v277_brazilian_csw_all_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EToken("{fy}"), EToken("brazilian"), ENear("currency", "swap", 3))
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v352 addition (width 7-8 ENear cross-seed) ---
    EFTSRule(
        rule_id="fx_v352_exting_w8_hedge_ccy_w8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("extinguishment", "loss", 8),
                ENear("hedging", "currency", 8),
                EToken(token="{fy}"),
                EToken(token="counterparty"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v353 additions (DEV-FN domain sweep) ---
    EFTSRule(
        rule_id="fx_v353_euro_fwd_pts",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken(token="euro"),
                ENear("forward", "points", 4),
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
        rule_id="fx_v353_euro_econ_h",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EToken(token="euro"),
                ENear("economic", "hedge", 6),
                EToken(token="{fy}"),
                EToken("notional"),
                EToken("discount"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(ENear("no", "derivatives", 3),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v354 addition (lifecycle/modification sweep) ---
    EFTSRule(
        rule_id="fx_v354_x_ccy_modif",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("cross", "currency", 6),
                EToken(token="modification"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v355 additions (width 7-8 ENear x lifecycle cross-seed) ---
    EFTSRule(
        rule_id="fx_v355_x_ccy_w8_canceled",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("cross", "currency", 8),
                EToken(token="canceled"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v355_ccy_fwd_w8_dedesig",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 8),
                EToken(token="dedesignated"),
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
    # --- v356 addition (fresh instruments x lifecycle sweep) ---
    EFTSRule(
        rule_id="fx_v356_ccy_fut_w8_modif",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "futures", 8),
                EToken(token="modification"),
                EToken(token="{fy}"),
                EToken("notional"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v357 additions (plural/singular lifecycle sweep) ---
    EFTSRule(
        rule_id="fx_v357_ccy_sw_w8_novation",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "swap", 8),
                EToken(token="novation"),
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
        rule_id="fx_v357_ccy_fwd_w8_unwinding",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 8),
                EToken(token="unwinding"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v357_ccy_opt_w8_collar",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "option", 8),
                EToken(token="collar"),
                EToken(token="{fy}"),
                EToken("hedge"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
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
        rule_id="fx_v358_ex_sw_w8_mstnet",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swap", 8),
                ENear("master", "netting", 4),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v358_ccy_fwd_w8_isda",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 8),
                EToken(token="isda"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v358_ccy_fwd_w8_post_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 8),
                EToken(token="posting"),
                EToken(token="{fy_p1}"),
                EToken("outstanding"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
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
        rule_id="fx_v359_ex_fwds_w8_pledg",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forwards", 8),
                EToken(token="pledged"),
                EToken(token="{fy}"),
                EToken("credit"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v359_ex_sws_w8_crdsup",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swaps", 8),
                ENear("credit", "support", 4),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v359_ccy_opt_w8_cad",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "option", 8),
                EToken(token="cad"),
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
        rule_id="fx_v359_for_col_w8_annex",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "collar", 8),
                EToken(token="annex"),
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
        rule_id="fx_v359_ex_fwd_w8_varmrg",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forward", 8),
                ENear("variation", "margin", 4),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v359_ex_fwd_w8_sofr",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forward", 8),
                EToken(token="sofr"),
                EToken(token="{fy}"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v360 additions (v359 winner cross-seed + currency/rate/metal/collateral) ---
    EFTSRule(
        rule_id="fx_v360_for_fut_w8_pledg_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "futures", 8),
                EToken(token="pledged"),
                EToken(token="{fy_p1}"),
                EToken("liability"),
                EToken("option"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="expired"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v361 additions (CP 90% push + FX/energy/industrial cross-seed) ---
    EFTSRule(
        rule_id="fx_v361_ex_sws_w8_inr",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swaps", 8),
                EToken(token="inr"),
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
    # --- v362 additions (CP 90%, CR 82%, EQ 75% ALL R milestone EXPAND) ---
    EFTSRule(
        rule_id="fx_v366_fc_drv_w8_critm",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "derivative", 8),
                ENear("critical", "terms", 2),
                EToken(token="{fy}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "collar",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v366_ex_sws_w8_fwdsl",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swaps", 8),
                ENear("forward", "sale", 2),
                EToken(token="{fy}"),
                EToken("hedging"),
            ),
            or_series=(
                "foreign",
                "currency",
                "exchange",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "collar",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v368 additions (DEV-mined strictly domain-native EXPAND) ---
    EFTSRule(
        rule_id="fx_v368_cufo_oci",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 6),
                EToken(token="oci"),
                EToken(token="{fy}"),
                EToken("ineffective"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "fx",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="regulatory"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v368_exfo_aoci",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forward", 6),
                EToken(token="aoci"),
                EToken(token="{fy}"),
                EToken("designated"),
                EToken("unrealized"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "fx",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="purchased"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v368_exfo_unde",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "forward", 6),
                EToken(token="undesignated"),
                EToken(token="{fy}"),
                EToken("gross"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "fx",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="terminated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v368_cusw_coun_m1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "swap", 4),
                EToken(token="counterparty"),
                EToken(token="{fy_m1}"),
                EToken("terminate"),
                EToken("swaps"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "fx",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="estimated"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v372 additions (structural EPhrase + ENear ordered EXPAND) ---
    EFTSRule(
        rule_id="fx_v372_fx_nih_ord",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "currency", 4, ordered=True),
                EPhrase("net investment hedge"),
                EToken(token="{fy}"),
                EToken("aoci"),
            ),
            or_series=(
                "foreign currency",
                "foreign exchange",
                "currency",
                "fx",
                "forward",
                "forwards",
                "swap",
                "swaps",
                "option",
                "options",
                "hedge",
                "derivative",
            ),
        ),
        neg=(EFTSQuery(legs=(EToken(token="litigation"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v392 EXPAND addition (zero-bleed {fy_m1} recovery for v391 lost DEV TP 354190/2018) ---
    EFTSRule(
        rule_id="fx_v392_fcg_gbp_fym1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "currency", 2),
                ENear("currency", "derivatives", 8),
                ENear("gains", "losses", 8),
                EToken("gbp"),
                EToken("{fy_m1}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "forward",
                "swap",
                "option",
                "derivative",
                "derivatives",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("did not hold"), EPhrase("foreign currency"))),
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("outstanding"))),
            EFTSQuery(legs=(EPhrase("no forward exchange"),)),
            EFTSQuery(legs=(EPhrase("did not enter"), EPhrase("foreign currency"))),
            EFTSQuery(legs=(EPhrase("not a party"), EPhrase("foreign currency"))),
            EFTSQuery(legs=(ENear("contracts", "settled", 4),)),
            EFTSQuery(legs=(EPhrase("no currency forward"),)),
            EFTSQuery(legs=(EPhrase("no currency swaps"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v418 EXPAND: Gate-10-composed zero-bleed FX rules ---
    EFTSRule(
        rule_id="fx_v418_curr_forw_fx_swaps_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "forward", 3),
                EPhrase("fx swaps"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "foreign",
                "currency",
                "exchange",
                "forward",
                "fx",
                "swap",
                "option",
            ),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v424 EXPAND: Gate-10-composed zero-bleed FX rules ---
    EFTSRule(
        rule_id="fx_v424_kron_inte_net_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("net investment"),
                EToken("krona"),
                EToken("intercompany"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps"),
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
        rule_id="fx_v424_rupe_matu_fore_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                EToken("rupee"),
                EToken("maturing"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps"),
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
        rule_id="fx_v424_fx_inte_deno_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("denominated in"),
                EToken("fx"),
                EToken("intercompany"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps"),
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
    # --- v426 EXPAND: Gate-10-composed zero-bleed FX rules ---
    EFTSRule(
        rule_id="fx_v426_eur_hong_fair_fy_m1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("fair value"),
                EToken("eur"),
                EToken("hong"),
                EToken("{fy_m1}"),
                EToken("hedges"),
            ),
            or_series=("forward", "forwards", "swap", "swaps"),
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
    # --- v428 EXPAND: Gate-10-composed zero-bleed FX rules ---
    EFTSRule(
        rule_id="fx_v428_unhe_taiw_fore_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                EToken("unhedged"),
                EToken("taiwan"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps"),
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
    # --- v430 EXPAND: Gate-10-composed zero-bleed FX rules ---
    EFTSRule(
        rule_id="fx_v430_phil_arge_fore_fy_m1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                EToken("philippine"),
                EToken("argentina"),
                EToken("{fy_m1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps", "collar", "collars"),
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
        rule_id="fx_v430_phil_phil_fore_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                EToken("philippine"),
                EToken("philippines"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps", "collar", "collars"),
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
        rule_id="fx_v430_neth_japa_fore_fy_p1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("foreign currency"),
                EToken("netherlands"),
                EToken("japanese"),
                EToken("{fy_p1}"),
            ),
            or_series=("forward", "forwards", "swap", "swaps", "collar", "collars"),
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
        rule_id="fx_v648_cny_offsetting",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("chinese yuan"),
                EPhrase("offsetting"),
                EToken("{fy}"),
            ),
            or_series=(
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
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
