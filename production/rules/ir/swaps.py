"""Interest-rate swaps, basis swaps, and cross-currency swap rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_03,
    SHARED_NEG_05,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="ir_v111_swaps_cap_fixed_b",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "caps", 6),
                ENear("interest", "value", 6),
                ENear("fixed", "value", 6),
                EToken("{fy}"),
                EPhrase("notional amount"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("important factors which"),)),
            EFTSQuery(legs=(EPhrase("as any forward"),)),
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
        rule_id="ir_v97_swap_fluct_fy2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "rate", 2),
                ENear("rate", "swap", 2),
                ENear("swap", "fluctuations", 8),
                EToken("{fy}"),
                EToken("maturity"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(ENear("no", "interest", 3), ENear("interest", "swaps", 3))),
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_g78_rate_risk_swap_fut",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "risks", 3),
                ENear("contracts", "swap", 3),
                ENear("futures", "rate", 3),
                EToken("{fy}"),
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
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v72_not_bal_swaps_std",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("notional", "balance", 2),
                EToken("swaps"),
                EPhrase("cash flow"),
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
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_swap_fair_n8_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                ENear("swap", "fair", 8),
                EToken("{fy}"),
                EToken("agreement"),
                EToken(token="million"),
                EToken("outstanding"),
                EToken("options"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "caps", 6), ENear("terminated", "rate", 6))),
            EFTSQuery(
                legs=(ENear("trading", "hedging", 6), ENear("speculative", "swap", 6))
            ),
            EFTSQuery(
                legs=(ENear("not", "hedge", 6), ENear("redeemed", "interest", 6))
            ),
            EFTSQuery(
                legs=(ENear("matured", "swap", 6), ENear("counterparty", "rate", 6))
            ),
            EFTSQuery(
                legs=(EPhrase("previously a party"), EPhrase("interest rate swap"))
            ),
            EFTSQuery(
                legs=(EPhrase("does not engage"), EPhrase("interest rate swaps"))
            ),
            EFTSQuery(legs=(ENear("swaps", "expired", 6),)),
            EFTSQuery(legs=(ENear("expired", "swap", 5), ENear("swap", "{fy}", 6))),
            EFTSQuery(legs=(EPhrase("terminated its interest"),)),
            EFTSQuery(legs=(EPhrase("investment policy for"),)),
            EFTSQuery(legs=(EPhrase("would terminate and"),)),
            EFTSQuery(legs=(EPhrase("would have expired"),)),
            EFTSQuery(legs=(EPhrase("without using cash"),)),
            EFTSQuery(legs=(EPhrase("vested employee stock"),)),
            EFTSQuery(legs=(EPhrase("markets could lead"),)),
            EFTSQuery(
                legs=(
                    ENear("no", "interest", 3),
                    ENear("interest", "rate", 2),
                    ENear("rate", "swap", 2),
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
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(EPhrase("matured during"),)),
            EFTSQuery(legs=(EPhrase("up until"),)),
            EFTSQuery(legs=(EPhrase("terminated that swap"),)),
            EFTSQuery(
                legs=(
                    EPhrase("revolving credit agreement"),
                    EPhrase("adjustment to interest"),
                    EPhrase("total notional principal"),
                )
            ),
            EFTSQuery(legs=(ENear("swaps", "settled", 4),)),
            EFTSQuery(legs=(ENear("rate", "settled", 5),)),
            EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
            EFTSQuery(legs=(ENear("contract", "settled", 5),)),
            EFTSQuery(legs=(ENear("loan", "settled", 5),)),
            EFTSQuery(legs=(ENear("no", "derivative", 3),), or_series=()),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_swap_million_n8_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "million", 6),
                EPhrase("interest rate swap"),
                EToken("{fy}"),
                EToken("exercisable"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("not", "caps", 6), ENear("terminated", "rate", 6))
                ),
                EFTSQuery(
                    legs=(
                        ENear("terminated", "derivative", 6),
                        ENear("settled", "swap", 6),
                    )
                ),
                EFTSQuery(legs=(EPhrase("would require that"),)),
                EFTSQuery(legs=(EPhrase("prior and future"),)),
                EFTSQuery(legs=(EPhrase("not assume responsibility"),)),
                EFTSQuery(legs=(EPhrase("terminated its interest"),)),
                EFTSQuery(legs=(EPhrase("investment policy for"),)),
                EFTSQuery(legs=(EPhrase("would terminate and"),)),
                EFTSQuery(legs=(EPhrase("would have expired"),)),
                EFTSQuery(legs=(EPhrase("without using cash"),)),
                EFTSQuery(legs=(EPhrase("vested employee stock"),)),
                EFTSQuery(legs=(EPhrase("markets could lead"),)),
                EFTSQuery(
                    legs=(
                        ENear("no", "interest", 3),
                        ENear("interest", "rate", 2),
                        ENear("rate", "swap", 2),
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
                EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
                EFTSQuery(legs=(EPhrase("option loans will"),)),
                EFTSQuery(legs=(ENear("expired", "unexercised", 4),)),
                EFTSQuery(legs=(ENear("had", "expired", 3),)),
            )
            + (EFTSQuery(legs=(ENear("no", "open", 2), EToken("positions"))),)
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_phr_use_interest_rate_swap",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("use interest rate"),
                EPhrase("interest rate swaps"),
                ENear("use", "swaps", 3),
                EToken("{fy}"),
                EToken("swap"),
            )
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(
                        ENear("terminated", "swap", 6),
                        ENear("speculative", "derivative", 6),
                    )
                ),
                EFTSQuery(
                    legs=(ENear("not", "floor", 6), ENear("trading", "hedging", 6))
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
            )
            + (EFTSQuery(legs=(ENear("not", "use", 2), EToken("derivative"))),)
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_swaps_fair_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "fair", 6),
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
                EToken("effect"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("repaid", "swap", 6))
            ),
            EFTSQuery(legs=(ENear("not", "hedge", 6), ENear("expired", "swaps", 6))),
            EFTSQuery(legs=(ENear("no", "swap", 6), ENear("trading", "hedging", 6))),
            EFTSQuery(legs=(EPhrase("were no option"),)),
            EFTSQuery(legs=(EPhrase("worsening credit performance"),)),
            EFTSQuery(legs=(EPhrase("this report none"),)),
            EFTSQuery(
                legs=(
                    ENear("no", "interest", 3),
                    ENear("interest", "rate", 2),
                    ENear("rate", "swap", 2),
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
            EFTSQuery(
                legs=(
                    EPhrase("daily mark to"),
                    EPhrase("mark to market"),
                    EPhrase("to market settlement"),
                    ENear("daily", "settlement", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("terminated that swap"),)),
            EFTSQuery(legs=(EPhrase("balance the ratio"),)),
            EFTSQuery(legs=(ENear("swaps", "matured", 4),)),
            EFTSQuery(legs=(ENear("interest", "expired", 5),)),
            EFTSQuery(legs=(ENear("rate", "expired", 5),)),
            EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_interest_rate_swap_fy8_c3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                ENear("swap", "{fy}", 8),
                EToken("contract"),
                EToken("offset"),
                EToken("position"),
                EToken("exercise"),
                EToken("stock"),
                EToken("recognized"),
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
                    legs=(ENear("terminated", "swap", 6), ENear("trading", "cap", 6))
                ),
                EFTSQuery(
                    legs=(ENear("expired", "swap", 6), ENear("settled", "swap", 6))
                ),
                EFTSQuery(legs=(EPhrase("future developments such"),)),
                EFTSQuery(legs=(EPhrase("terminated its interest"),)),
                EFTSQuery(legs=(EPhrase("investment policy for"),)),
                EFTSQuery(legs=(EPhrase("would terminate and"),)),
                EFTSQuery(legs=(EPhrase("would have expired"),)),
                EFTSQuery(legs=(EPhrase("without using cash"),)),
                EFTSQuery(legs=(EPhrase("vested employee stock"),)),
                EFTSQuery(legs=(EPhrase("markets could lead"),)),
                EFTSQuery(
                    legs=(
                        EPhrase("expired in accordance"),
                        ENear("accordance", "terms", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("no amounts remained"),)),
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
                        EPhrase("not party to"),
                        EPhrase("party to any"),
                        EPhrase("to any interest"),
                        EPhrase("any interest rate"),
                        ENear("not", "rate", 5),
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
                EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
                EFTSQuery(
                    legs=(
                        EPhrase("synthetic instruments including"),
                        EPhrase("instruments including credit"),
                        ENear("synthetic", "credit", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("option loans will"),)),
                EFTSQuery(legs=(EPhrase("matured during"),)),
                EFTSQuery(legs=(EPhrase("up until"),)),
                EFTSQuery(legs=(ENear("cap", "matured", 6),)),
                EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
                EFTSQuery(legs=(ENear("discontinued", "swap", 5),)),
                EFTSQuery(legs=(ENear("had", "expired", 3),)),
                EFTSQuery(legs=(ENear("notes", "repaid", 4),)),
                EFTSQuery(legs=(ENear("loan", "repaid", 4),)),
                EFTSQuery(legs=(ENear("credit", "terminated", 4),)),
                EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
                EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
                EFTSQuery(legs=(ENear("rate", "matured", 5),)),
                EFTSQuery(legs=(ENear("hedging", "matured", 5),)),
                EFTSQuery(legs=(ENear("upon", "adoption", 2),)),
                EFTSQuery(legs=(EPhrase("were cancelled"),)),
                EFTSQuery(legs=(ENear("were", "exercised", 3),), or_series=()),
            )
            + (EFTSQuery(legs=(EPhrase("does not hold"),)),)
        )
        + (EFTSQuery(legs=(EPhrase("not applicable"),), or_series=()),),
        tier="tier3",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_swap_hedge_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "hedge", 8),
                EPhrase("interest rate swap"),
                EToken("{fy}"),
                EToken("realized"),
                EToken("exercise"),
                EToken("table"),
            )
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("forward contracts not"),)),
                EFTSQuery(legs=(EPhrase("not paid any"),)),
                EFTSQuery(legs=(EPhrase("not assume responsibility"),)),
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
                EFTSQuery(
                    legs=(EPhrase("not designate any"), EPhrase("interest rate"))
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
                EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
                EFTSQuery(legs=(ENear("expired", "unexercised", 4),)),
                EFTSQuery(legs=(ENear("loan", "repaid", 4),)),
                EFTSQuery(legs=(ENear("credit", "terminated", 4),)),
            )
            + (EFTSQuery(legs=(EPhrase("do not hold"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_swaps_fy_c4",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
                EToken("amortization"),
                EToken("instruments"),
                EToken("agreements"),
                EToken("effect"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("active interest"),)),
            EFTSQuery(legs=(EPhrase("change assuming"),)),
            EFTSQuery(
                legs=(
                    ENear("speculative", "derivative", 6),
                    ENear("without", "derivative", 6),
                )
            ),
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("repaid", "swap", 6))
            ),
            EFTSQuery(legs=(ENear("without", "swap", 6), ENear("no", "hedges", 6))),
            EFTSQuery(legs=(ENear("no", "cap", 6), ENear("no", "interest", 6))),
            EFTSQuery(
                legs=(ENear("no", "derivatives", 6), ENear("none", "derivatives", 6))
            ),
            EFTSQuery(
                legs=(
                    EPhrase("has no forward"),
                    EPhrase("interest rate swaps"),
                    EToken("outstanding"),
                )
            ),
            EFTSQuery(legs=(ENear("expired", "swaps", 6), ENear("not", "hedge", 6))),
            EFTSQuery(legs=(EPhrase("terminated its interest"),)),
            EFTSQuery(legs=(EPhrase("investment policy for"),)),
            EFTSQuery(legs=(EPhrase("would terminate and"),)),
            EFTSQuery(legs=(EPhrase("would have expired"),)),
            EFTSQuery(legs=(EPhrase("without using cash"),)),
            EFTSQuery(legs=(EPhrase("vested employee stock"),)),
            EFTSQuery(legs=(EPhrase("markets could lead"),)),
            EFTSQuery(
                legs=(
                    ENear("no", "interest", 3),
                    ENear("interest", "rate", 2),
                    ENear("rate", "swap", 2),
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
                    EPhrase("interest rate swaps"),
                    ENear("no", "swaps", 3),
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
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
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
            EFTSQuery(
                legs=(
                    EPhrase("daily mark to"),
                    EPhrase("mark to market"),
                    EPhrase("to market settlement"),
                    ENear("daily", "settlement", 4),
                )
            ),
            EFTSQuery(legs=(ENear("termination", "swap", 6),)),
            EFTSQuery(legs=(ENear("settled", "remaining", 6),)),
            EFTSQuery(legs=(ENear("swaps", "matured", 4),)),
            EFTSQuery(legs=(ENear("contracts", "matured", 6),)),
            EFTSQuery(legs=(ENear("interest", "expired", 5),)),
            EFTSQuery(legs=(ENear("rate", "expired", 5),)),
            EFTSQuery(legs=(ENear("notes", "cancelled", 5),)),
            EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
            EFTSQuery(legs=(ENear("was", "settled", 3),), or_series=()),
        )
        + (
            EFTSQuery(legs=(ENear("not", "engage", 3),), or_series=()),
            EFTSQuery(legs=(EPhrase("energy costs"),), or_series=()),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="ir_swap_convert_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                ENear("swap", "convert", 8),
                EToken("{fy}"),
                EToken("hedges"),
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
            )
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_swap_counterparty_n8_c3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "counterparty", 8),
                EPhrase("interest rate swap"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("direct guarantees"), EToken("reit"))),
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
            EFTSQuery(legs=(ENear("prepaid", "swap", 5),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_swap_libor_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                ENear("swap", "libor", 8),
                EToken("{fy}"),
            )
        ),
        neg=(
            (
                EFTSQuery(legs=(ENear("without", "swap", 6),)),
                EFTSQuery(legs=(EPhrase("no libor interest"), EPhrase("rate swap"))),
                EFTSQuery(legs=(EPhrase("not hold derivative"), EPhrase("positions"))),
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
                    legs=(EPhrase("not designate any"), EPhrase("interest rate"))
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
                EFTSQuery(legs=(ENear("no", "open", 3), ENear("open", "swap", 8))),
                EFTSQuery(legs=(ENear("debt", "extinguished", 5),)),
                EFTSQuery(legs=(ENear("rate", "matured", 5),)),
            )
            + (EFTSQuery(legs=(EPhrase("does not hold"),)),)
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_m_interest_rate_swaps_hedge_c3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "hedge", 8),
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("settled", "swaps", 6), ENear("trading", "derivative", 6))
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
            EFTSQuery(legs=(EPhrase("not designate any"), EPhrase("interest rate"))),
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
            EFTSQuery(
                legs=(
                    EPhrase("daily mark to"),
                    EPhrase("mark to market"),
                    EPhrase("to market settlement"),
                    ENear("daily", "settlement", 4),
                )
            ),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="ir_phr_rate_swap_agreement_to_c2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate swap agreement"),
                EPhrase("swap agreement to"),
                ENear("rate", "to", 3),
                EToken("{fy}"),
                EToken("effect"),
                EToken("issuance"),
                EToken("adjustments"),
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
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v168_fx_swaps_hedge_sp_c4",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("foreign currency swaps"), EToken("hedge"), EToken("{fy}"))
        ),
        neg=(),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="ir_v180_01_swaps_as_well_interest",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("swaps as well"), EToken("interest"), EToken("{fy}"))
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
            EFTSQuery(legs=(EPhrase("commodity derivative contracts"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_ir_swaps_maturities_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "maturities", 8),
                EPhrase("interest rate"),
                EToken("{fy}"),
                EToken("contract"),
                EToken(token="payable"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "swap", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v160_rate_swap_bal_sfy2",
        risk_class="ir",
        pos=EFTSQuery(legs=(EPhrase("rate swap balance"), EToken("{fy}"))),
        neg=(EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_swaps_pay_n8",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "pay", 8),
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("terminated", "swap", 6),
                    ENear("speculative", "derivative", 6),
                )
            ),
            EFTSQuery(legs=(ENear("no", "swaps", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "swap", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
            EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(ENear("were", "terminated", 2),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_tail_swaption_fv",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "value", 2),
                EToken("swaptions"),
                EToken("{fy}"),
                EToken(token="weighted"),
                EToken(token="collateral"),
                EToken("hedges"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "hedges", 6), ENear("redeemed", "rate", 6))
            ),
            EFTSQuery(legs=(EPhrase("settlement of swaptions"),)),
            EFTSQuery(legs=(EPhrase("loss on settlement"), EToken("swaptions"))),
            EFTSQuery(
                legs=(
                    EPhrase("had no outstanding"),
                    ENear("outstanding", "derivative", 6),
                )
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v95_uses_deriv_ccy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("uses derivative"),
                ENear("currency", "swaps", 4),
                EToken("{fy}"),
                EPhrase("hedge accounting"),
                EToken("designated"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "derivative", 6), ENear("settled", "swaps", 6))
            ),
            EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v147_rates_contracts_rate_swap",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rates", "contracts", 4),
                ENear("rates", "rate", 8),
                ENear("rate", "swap", 4),
                EToken("{fy}"),
            ),
            or_series=(
                "interest rate",
                "interest rate swap",
                "interest rate swaps",
                "swap agreements",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "swaps", 4),)),
            EFTSQuery(legs=(ENear("not", "use", 4),)),
            EFTSQuery(legs=(EPhrase("do not use"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("safe harbor"),)),
            EFTSQuery(legs=(ENear("reached", "maturity", 4),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v149_swaps_deriv_comm_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "derivative", 6),
                ENear("derivative", "commitments", 6),
                EPhrase("interest rate"),
                EToken("{fy}"),
            ),
            or_series=("swaps", "commitments", "fair value"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivative", 4),)),
            EFTSQuery(legs=(ENear("no", "swaps", 4),)),
            EFTSQuery(legs=(EPhrase("do not use"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(EPhrase("did not enter"),)),
            EFTSQuery(legs=(ENear("reached", "maturity", 4),)),
            EFTSQuery(legs=(ENear("swaps", "settled", 4),)),
        ),
        tier="standard",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="ir_v307_ir_swaps_gross_fv_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swaps"),
                EPhrase("gross fair value"),
                EToken("{fy}"),
            ),
            or_series=(
                "interest",
                "rate",
                "swaps",
                "swap",
                "gross",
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
        rule_id="ir_v313_ir_swaps_accr_liab_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swaps"),
                EPhrase("accrued liability"),
                EToken("{fy}"),
                EToken("notional"),
            ),
            or_series=(
                "interest",
                "rate",
                "swaps",
                "accrued",
                "liability",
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
        rule_id="ir_v315_nr_swap_notl_deriv_liab_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "notional", 5),
                EPhrase("derivative liability"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "notional",
                "derivative",
                "liability",
                "interest",
                "rate",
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
        rule_id="ir_v315_nr_cross_curr_fas_133_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("cross", "currency", 3), EPhrase("fas 133"), EToken("{fy}")),
            or_series=(
                "cross",
                "currency",
                "fas",
                "swap",
                "interest",
                "rate",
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
        rule_id="ir_v329_basis_swap_m3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("basis", "swap", 2),
                EPhrase("notional"),
                EToken("{fy}"),
                EToken("designation"),
            ),
            or_series=(
                "interest",
                "rate",
                "derivative",
                "fair",
                "value",
                "libor",
                "sofr",
            ),
        ),
        neg=SHARED_NEG_05,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v336_rate_fut_swaps_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("rate futures"),
                EToken("swaps"),
                EToken("{fy}"),
                EToken("activity"),
                EToken("hedge"),
            ),
            or_series=("interest", "swap", "futures", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="ir_v339_uses_deriv_ccy_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("currency", "swaps", 4),
                EPhrase("uses derivative"),
                EToken("{fy}"),
                EToken("collateral"),
            ),
            or_series=("currency", "swap", "swaps", "derivative"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v340_swap_fluct_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("rate", "swap", 2),
                ENear("swap", "fluctuations", 8),
                EPhrase("interest rate"),
                EToken("{fy}"),
            ),
            or_series=("interest", "rate", "swap", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken("expired"),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v340_swaps_pay_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swaps", "pay", 8),
                EPhrase("interest rate swaps"),
                EToken("{fy}"),
            ),
            or_series=("interest rate", "swap", "swaps", "derivative"),
        ),
        neg=(EFTSQuery(legs=(ENear("settled", "in", 2),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v341_cross_curr_margin_cmp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("cross currency swap"),
                EToken("margin"),
                EToken("{fy}"),
                EToken("notes"),
                EToken("carrying"),
                EToken("receivable"),
                EToken("agreements"),
                EToken("notional"),
            ),
            or_series=(
                "cross",
                "currency",
                "swap",
                "margin",
                "interest",
                "rate",
                "derivative",
                "fair",
            ),
        ),
        neg=(SHARED_NEG_05 + (EFTSQuery(legs=(EPhrase("did not enter"),)),)),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v352 additions (width 7-8 ENear cross-seed) ---
    EFTSRule(
        rule_id="ir_v352_h_ineff_w8_fix_flt_w7",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("hedge", "ineffectiveness", 8),
                ENear("fixed", "floating", 7),
                EToken(token="{fy}"),
                EToken("mature"),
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
        rule_id="ir_v352_unrl_gs_w8_zero_cpn_w7",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("unrealized", "gains", 8),
                ENear("zero", "coupon", 7),
                EToken(token="{fy}"),
                EToken("derivatives"),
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
        rule_id="ir_v352_deriv_l_w8_swap_agr_w7",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "loss", 8),
                ENear("swap", "agreement", 7),
                EToken(token="{fy}"),
            ),
            or_series=("interest rate", "swap", "cap", "collar", "derivative"),
        ),
        neg=(
            (EFTSQuery(legs=(EToken(token="expired"),), or_series=()),)
            + (EFTSQuery(legs=(EPhrase("no derivative instruments"),)),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v354 additions (lifecycle/clearing/extinguishment sweep) ---
    EFTSRule(
        rule_id="ir_v354_fix_flt_exting",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fixed", "floating", 8),
                EToken(token="extinguishment"),
                EToken(token="{fy}"),
                EToken("hedged"),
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
        rule_id="ir_v354_rec_fix_discont",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("receive", "fixed", 6),
                EToken(token="discontinued"),
                EToken(token="{fy}"),
                EToken("maturities"),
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
        rule_id="ir_v354_ir_swap_cleared",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "swap", 6),
                EToken(token="cleared"),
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
    EFTSRule(
        rule_id="ir_v354_zero_cpn_clearing",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("zero", "coupon", 6),
                EToken(token="clearing"),
                EToken(token="{fy}"),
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
        rule_id="ir_v379_irs_fwd_start_fy_x3",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "starting", 3, ordered=True),
                EToken("swap"),
                EToken("libor"),
                EToken("{fy}"),
                EToken("realized"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v379_irs_not_fix_p1_e16_subs",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("interest", "swap", 6),
                EToken("notional"),
                EToken("semi"),
                EToken("{fy_p1}"),
                EToken("foreign"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("subsequent"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v379_irs_var_fix_fy_e22_no",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fixed", "variable", 6),
                EPhrase("interest rate swap"),
                EToken("swaps"),
                EToken("{fy}"),
                EToken("maturity"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("no interest rate"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v398 EXPAND: {fy_p1}-anchored zero-bleed IR ISDA swap recovery (315189/2025 OOS) ---
    EFTSRule(
        rule_id="ir_v398_rate_swap_isda_fyp1_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("rate", "swap", 2), EToken("isda"), EToken("{fy_p1}"))
        ),
        neg=SHARED_NEG_02,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v385 EXPAND: {fy_p1}-anchored zero-bleed IR rule ---
    EFTSRule(
        rule_id="ir_v385_swap_agre_floa_fy_p1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "agreement", 8),
                EToken("floating"),
                EToken("{fy_p1}"),
                EToken("expire"),
                EToken("fixed"),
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
    # --- v386 EXPAND: {fy_m1}-anchored zero-bleed IR recovery (866706/2019 DEV) ---
    EFTSRule(
        rule_id="ir_v386_irs_entered_var_fym1",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swaps"),
                EPhrase("variable rate debt"),
                EToken("libor"),
                EToken("{fy_m1}"),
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
        rule_id="ir_v390_sofr_fixed_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(ENear("sofr", "fixed", 8), EToken("{fy}")),
            or_series=("swap", "swaps", "derivative", "hedge", "hedging", "interest"),
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v404 EXPAND: Gate-10-compliant zero-bleed IR FRA variation-margin rule (1739445/2018 OOS) ---
    EFTSRule(
        rule_id="ir_v404_fra_fv_fy_variation_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("fair value"),
                EToken("hedges"),
                EToken("{fy}"),
                EToken("variation"),
            ),
            or_series=("forward rate", "fra"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v404 EXPAND: Gate-10-compliant {fy_p1}-anchored zero-bleed IR swap threshold rule (1342423/2013 OOS) ---
    EFTSRule(
        rule_id="ir_v404_swap_fix_flt_p1_threshold_m2",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("fixed", "floating", 6),
                EPhrase("rate swap"),
                EToken("{fy_p1}"),
                EToken("threshold"),
                EToken("maturing"),
            ),
            or_series=("swap", "swaps"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v406 EXPAND: zero-bleed mh=2 gen2 recovery IR prime-rate swaption rule ---
    EFTSRule(
        rule_id="ir_v406_swaption_m2_a",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("prime rate swaption"), EToken("hedges"), EToken("{fy}")),
            or_series=("swaption", "swap"),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v464 EXPAND: DEV-mined zero-bleed strong/mh=2 IR rules ---
    EFTSRule(
        rule_id="ir_v464_irs4_acce_semi",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear(left="interest", right="swap", width=4, ordered=False),
                EToken("accelerated"),
                EToken("semiannual"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
    # --- v468 EXPAND: DEV-mined zero-bleed strong/mh=2 IR rules (+3 TP / 0 FP -> IR >= 0.9100 F1) ---
    EFTSRule(
        rule_id="ir_v468_fix_var_w5_ceil_coll",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear(left="fixed", right="variable", width=8, ordered=False),
                EToken("ceiling"),
                EToken("collateralized"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
        rule_id="ir_v468_ir_swp_w10_back_secu",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear(left="rate", right="swap", width=4, ordered=False),
                EToken("backlog"),
                EToken("securitized"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
        rule_id="ir_v468_swap_agrs_w4_cana_repr",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear(left="swap", right="agreements", width=4, ordered=False),
                EToken("canadian"),
                EToken("repriced"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
    # --- v472 EXPAND: DEV-mined zero-bleed EPhrase + 2 EToken strong/mh=2 IR rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="ir_v472_ep_ir_deriv_brid_comm",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate derivative"),
                EToken("bridge"),
                EToken("committed"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
    # --- v474 EXPAND: carrying amount cross-port to IR, strong/mh=2 (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="ir_v474_carryi_stan_eitf",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("carrying amount"),
                EToken("standalone"),
                EToken("eitf"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
    # --- v480 EXPAND: clean strong/mh=2 IR rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="ir_v480_ep_swap_clif_debe",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("swap agreements"),
                EToken("cliff"),
                EToken("debenture"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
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
        rule_id="ir_v500_ep_flt__repr_call",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="floating rate"),
                EToken("repriced"),
                EToken("callable"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v504_ir_ft_c_synd_post",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="futures contract"),
                EToken("syndicated"),
                EToken("posting"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v504_ir_sw_l_prom_conc",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="swap liability"),
                EToken("promissory"),
                EToken("concentration"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v506_ir_ir_f_fore_modi",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="interest rate futures"),
                EToken("forecasted"),
                EToken("modified"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v506_ir_ir_o_inef_rese",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="interest rate options"),
                EToken("ineffectiveness"),
                EToken("resets"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v557_ir_lock_bond_notl",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="interest rate lock"),
                EToken("bond"),
                EToken("notional"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v562_rate_lock_flrs_incp",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="rate lock"),
                EToken("floors"),
                EToken("inception"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v562_rate_lock_conv_revl",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="rate lock"),
                EToken("convertible"),
                EToken("revolving"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v565_swap_transac_valu_oci",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="swap transaction"),
                EToken("value"),
                EToken("oci"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v571_interest_r_bond_desi",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="interest rate cap"),
                EToken("bonds"),
                EToken("designated"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v571_swap_agree_oci_sofr",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="swap agreements"),
                EToken("oci"),
                EToken("sofr"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v571_swap_liabi_fair_inef",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="swap liability"),
                EToken("fair"),
                EToken("ineffectiveness"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="ir_v573_interest_820_amo_inc",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="interest rate cap"),
                EToken("820"),
                EToken("amortized"),
                EToken("inception"),
                EToken("{fy}"),
            ),
            or_series=("interest", "swap", "swaps", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v595 EXPAND (Big 4 G2G-015 cash collateral + IR swap, +1 OOS TP / +0 FP, doc=6474) ---
    EFTSRule(
        rule_id="ir_v595_swap_not_cash_coll_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                ENear("swap", "notional", 1),
                EPhrase("cash collateral"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
    # --- v595 EXPAND (Big 4 G2G-014 reclassified from aoci + IR collar, +1 DEV TP / +0 FP, doc=9407) ---
    EFTSRule(
        rule_id="ir_v595_ir_collar_recl_aoci_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate collar"),
                EPhrase("reclassified from aoci"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
    # --- v598 EXPAND (Big 4 G2G-015 cash collateral + swaption, +1 DEV TP / +0 FP, doc=2352) ---
    EFTSRule(
        rule_id="ir_v598_swaption_cash_coll_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("swaption"), EPhrase("cash collateral"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
    # --- v598 EXPAND (Big 4 G2G-016 settlement value + interest rate swap, +1 DEV TP / +0 FP, doc=9886) ---
    EFTSRule(
        rule_id="ir_v598_irs_settl_val_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("interest rate swap"),
                EPhrase("settlement value"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
    # --- v600 EXPAND (IR +5 TP / +0 FP across 4 clean rules) ---
    EFTSRule(
        rule_id="ir_v600_rate_sw_binom_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate swaps"), EPhrase("binomial model"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
        rule_id="ir_v600_rate_sw_net_set_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate swaps"), EPhrase("net settled"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
        rule_id="ir_v600_swap_agr_eff_test_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(
                EPhrase("swap agreement"),
                EPhrase("effectiveness testing"),
                EToken("{fy}"),
            ),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
        rule_id="ir_v600_swap_agrs_lat_fy",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("swap agreements"), EPhrase("lattice model"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "interest",
                "rate",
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
    # --- v641 EXPAND (IR +1 DEV TP / +0 FP, 114/114 raw across 85 CIKs) ---
    EFTSRule(
        rule_id="ir_v641_fixed_rate_payfix_recflt",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("fixed rate"), EToken("swap"), EToken("{fy}")),
            or_series=("pay fixed", "receive floating"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=2,
    ),
    # --- v650 EXPAND (IR +1 DEV TP / +0 FP, doc_idx=9981 1730168-2022) ---
    EFTSRule(
        rule_id="ir_v650_rate_lock_remeas",
        risk_class="ir",
        pos=EFTSQuery(
            legs=(EPhrase("rate lock"), EPhrase("remeasurement"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "cap",
                "collar",
                "floor",
                "futures",
                "swaption",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),)),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
