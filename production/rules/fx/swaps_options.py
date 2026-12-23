"""Foreign-exchange swap, cross-currency, option, collar, and futures rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_03,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="fx_v106_curr_fut_exch",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "futures", 5),
                ENear("exchange", "futures", 5),
                EToken("{fy}"),
                EToken("rates"),
                EToken("obligation"),
            )
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("does not hold"),)),
                EFTSQuery(
                    legs=(
                        ENear("dealer", "swap", 6),
                        ENear("counterparty", "forward", 6),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
                EFTSQuery(
                    legs=(ENear("no", "foreign", 3), ENear("foreign", "currency", 2))
                ),
                EFTSQuery(legs=(ENear("positions", "closed", 5),)),
                EFTSQuery(legs=(EPhrase("do not hold"),), or_series=()),
                EFTSQuery(legs=(ENear("were", "exercised", 3),), or_series=()),
                EFTSQuery(legs=(EPhrase("do not utilize"),), or_series=()),
            )
            + (EFTSQuery(legs=(ENear("no", "open", 2), EToken("positions"))),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v105_curr_agree_swap_a",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "agreement", 3),
                ENear("currency", "swap", 3),
                ENear("foreign", "currency", 2),
                EToken("swap"),
                EToken("{fy}"),
                EToken("cash"),
                EToken("recorded"),
                EToken("termination"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("terminated", "swap", 6),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no foreign currency"), EPhrase("contracts"))),
            EFTSQuery(legs=(EPhrase("no forward exchange"),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_v123_cur_swaps_agree",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "agreements", 4),
                EPhrase("currency swaps"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("without", "swap", 4), ENear("no", "hedges", 4))),
            EFTSQuery(
                legs=(ENear("trading", "derivative", 4), ENear("matured", "forward", 4))
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 3),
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
                    ENear("not", "currency", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("did", "currency", 4),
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
                    ENear("did", "currency", 2),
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
                    ENear("did", "open", 2),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("from time to"),
                    EPhrase("time to time"),
                    EPhrase("to time use"),
                    ENear("from", "use", 2),
                    ENear("use", "forward", 4),
                )
            ),
            EFTSQuery(
                legs=(EPhrase("intercompany loan"), ENear("loan", "designated", 4))
            ),
            EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "forward", 6))),
            EFTSQuery(
                legs=(
                    EPhrase("does not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("does", "foreign", 2),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("do not use"),
                    EPhrase("not use foreign"),
                    EPhrase("use foreign currency"),
                    EPhrase("foreign currency forward"),
                    ENear("do", "forward", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any foreign"),
                    EPhrase("any foreign currency"),
                    ENear("not", "currency", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not currently involved"),
                    ENear("involved", "foreign", 6),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any forward"),
                    EPhrase("any forward foreign"),
                    ENear("did", "foreign", 3),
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
                    ENear("forward", "settled", 2),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("not a party"),
                    EPhrase("a party to"),
                    EPhrase("party to any"),
                    EPhrase("to any derivative"),
                    ENear("not", "derivative", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("not currently use"), ENear("use", "foreign", 6))),
            EFTSQuery(
                legs=(
                    EPhrase("do not have"),
                    EPhrase("not have any"),
                    EPhrase("have any foreign"),
                    ENear("do", "foreign", 2),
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
                    ENear("can", "derivative", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("non cash effects"),
                    EPhrase("cash effects of"),
                    EPhrase("effects of the"),
                    EPhrase("of the accounting"),
                    ENear("non", "accounting", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("and were immaterial"),)),
            EFTSQuery(legs=(ENear("derivative", "expired", 3),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_d_foreign_swap_all_c3",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "swap", 5),
                EToken("foreign"),
                EToken("{fy}"),
                EToken("rate"),
                EToken("utilized"),
                EToken("derivative"),
                EToken("hedges"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("without", "exchange", 6),
                    ENear("without", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("not", "forward", 6), ENear("discontinued", "hedge", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_currency_swaps_settlement_n8",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency swaps"),
                ENear("currency", "settlement", 8),
                EToken("{fy}"),
                EToken("currencies"),
                EToken("accumulated"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("without", "swap", 6), ENear("no", "hedges", 6))),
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
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="fx_d_foreign_swaps_all_c4",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "swaps", 4),
                EToken("foreign"),
                EToken("{fy}"),
                EToken("currencies"),
                EToken("accumulated"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "option", 6), ENear("sold", "options", 6))
            ),
            EFTSQuery(
                legs=(ENear("no", "foreign", 2), ENear("currency", "forward", 4))
            ),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no foreign currency"),)),
            EFTSQuery(legs=(ENear("exchange", "cancelled", 5),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="fx_v182_03_currencies_contracts_futures",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("currencies", "futures", 6),
                EToken("contracts"),
                EToken("{fy}"),
                EToken(token="receivable"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("trading", "swap", 6), ENear("trading", "hedge", 6))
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
        rule_id="fx_v20_foreign_options_not_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "options", 4),
                EToken("notional"),
                EToken("{fy}"),
                EToken("liability"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("trading", "contracts", 6),
                    ENear("counterparty", "contracts", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("terminated", "currency", 6), ENear("not", "collar", 6))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v20_exchange_swaps_sfas133_c2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("exchange", "swaps", 4),
                ENear("sfas", "133", 2),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("trading", "hedges", 6), ENear("no", "option", 6))),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v200_curr_collar_mh2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(EPhrase("currency collar"), EToken("{fy}")),
            or_series=(
                "foreign currency",
                "notional",
                "fair value",
                "hedge",
                "hedging",
                "forward",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminate"),)),
            EFTSQuery(legs=(EPhrase("net cash amount"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v219_won_comp_fv_ord",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "value", 2),
                EPhrase("fair value"),
                EToken("currency"),
                EToken("won"),
                EToken("comparative"),
                EToken("{fy}"),
                EToken("notional"),
            ),
            or_series=(
                "south korean",
                "futures",
                "delivery",
                "outstanding",
                "notional",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no foreign"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v302_fx_swap_mtm_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("mark", "market", 3),
                EPhrase("currency swap"),
                EToken("{fy}"),
                EToken("notional"),
            ),
            or_series=(
                "currency",
                "swap",
                "swaps",
                "mark",
                "market",
                "fair",
                "value",
                "derivative",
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
        rule_id="fx_v303_cross_curr_ineff_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("cross currency swap"),
                EToken("ineffective"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "swap",
                "swaps",
                "ineffective",
                "hedge",
                "hedging",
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
        rule_id="fx_v304_fc_ctr_swap_ags_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "agreements", 2),
                EPhrase("foreign currency contracts"),
                EToken("{fy}"),
                ENear("notional", "{fy}", 8, False),
            ),
            or_series=(
                "foreign",
                "currency",
                "contracts",
                "swap",
                "agreements",
                "derivative",
                "hedge",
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
        rule_id="fx_v306_fx_swap_off_bal_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency swap"),
                EPhrase("off balance sheet"),
                EToken("{fy}"),
            ),
            or_series=(
                "currency",
                "swap",
                "balance",
                "sheet",
                "derivative",
                "hedge",
                "foreign",
                "contract",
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
        rule_id="fx_v320_nr_eur_swap_mtm_m2",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("euro", "swap", 6),
                EPhrase("mark to market"),
                EToken("{fy}"),
                EToken("designation"),
            ),
            or_series=(
                "euro",
                "swap",
                "mark",
                "market",
                "currency",
                "derivative",
                "fair",
                "value",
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
        rule_id="fx_v340_flow_hdg_ccy_cmp",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("flow hedges"),
                EPhrase("currency exchange contracts"),
                EToken("{fy}"),
                EToken("designated"),
                EToken("designation"),
            ),
            or_series=("currency", "exchange", "hedge", "hedges"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "forward", 6), ENear("without", "option", 6))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v342_carry_val_ccy_swap",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("carrying value"),
                EPhrase("currency swap"),
                EToken("{fy}"),
                EToken("hedging"),
            ),
            or_series=("foreign", "currency", "fx", "forward", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="fx_v388_for_opts_curr_not_fyp1",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                ENear("foreign", "options", 8),
                ENear("currency", "notional", 8),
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
        rule_id="fx_v615_rmbs_aud_curr_swap",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency swap"),
                EPhrase("australian dollars"),
                EPhrase("discharged from such"),
            ),
            or_series=(
                "currency swap",
                "australian dollars",
                "discharged",
                "trust",
                "exchange",
                "dollars",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
]
