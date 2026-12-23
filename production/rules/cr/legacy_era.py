"""Era-bounded pre-2009 credit derivative rules (era_max <= 2008)."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cr_m_credit_derivatives_pre04",
        risk_class="cr",
        pos=EFTSQuery(legs=(EPhrase("credit derivatives"), EToken("{fy}"))),
        neg=(
            EFTSQuery(legs=(EPhrase("meet the needs"), EPhrase("derivatives markets"))),
            EFTSQuery(legs=(ENear("terminated", "inception", 6),)),
            EFTSQuery(legs=(EPhrase("swap at inception"),)),
            EFTSQuery(legs=(EPhrase("reached maturity"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("net cash amount"), EToken("settled"))),
            EFTSQuery(legs=(EPhrase("terminated"), EPhrase("scheduled maturity"))),
            EFTSQuery(legs=(EPhrase("matured and settle"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("no credit default"),)),
            EFTSQuery(legs=(ENear("no", "credit", 3), ENear("credit", "swaps", 4))),
            EFTSQuery(legs=(EPhrase("no credit derivatives"),)),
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
            EFTSQuery(
                legs=(
                    EPhrase("impact of counterparty"),
                    EPhrase("of counterparty credit"),
                    EPhrase("counterparty credit risk"),
                    ENear("impact", "risk", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
            EFTSQuery(legs=(EPhrase("commercial banking customers"),)),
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
            EFTSQuery(legs=(EPhrase("nonrecurring basis"),)),
            EFTSQuery(legs=(EPhrase("warrants rights contracts"),)),
            EFTSQuery(
                legs=(
                    EPhrase("excluding cds transactions"),
                    EPhrase("cds transactions and"),
                    EPhrase("transactions and total"),
                    EPhrase("and total return"),
                    EPhrase("total return swaps"),
                    ENear("excluding", "swaps", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no longer was"),)),
            EFTSQuery(legs=(EPhrase("longer was party"),)),
            EFTSQuery(
                legs=(
                    EPhrase("mitigate the risk"),
                    EPhrase("the risk of"),
                    EPhrase("risk of mortgage"),
                    EPhrase("of mortgage defaults"),
                    ENear("mitigate", "defaults", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("non performance by"),
                    EPhrase("performance by counterparties"),
                    ENear("non", "counterparties", 3),
                )
            ),
            EFTSQuery(legs=(ENear("derivative", "terminated", 5),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_m_credit_default_swaps_pre04",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit default swaps"),
                EToken("{fy}"),
                EToken("sold"),
                EToken("termination"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("swap at inception"),)),
            EFTSQuery(legs=(EPhrase("reached maturity"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("net cash amount"), EToken("settled"))),
            EFTSQuery(legs=(EPhrase("terminated"), EPhrase("scheduled maturity"))),
            EFTSQuery(legs=(EPhrase("matured and settle"), EToken("{fy}"))),
            EFTSQuery(legs=(EPhrase("no credit default"),)),
            EFTSQuery(legs=(ENear("no", "credit", 3), ENear("credit", "swaps", 4))),
            EFTSQuery(legs=(EPhrase("no credit derivatives"),)),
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
            EFTSQuery(
                legs=(
                    EPhrase("impact of counterparty"),
                    EPhrase("of counterparty credit"),
                    EPhrase("counterparty credit risk"),
                    ENear("impact", "risk", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("economically equivalent"),)),
            EFTSQuery(legs=(EPhrase("commercial banking customers"),)),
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
            EFTSQuery(legs=(EPhrase("nonrecurring basis"),)),
            EFTSQuery(legs=(EPhrase("warrants rights contracts"),)),
            EFTSQuery(
                legs=(
                    EPhrase("excluding cds transactions"),
                    EPhrase("cds transactions and"),
                    EPhrase("transactions and total"),
                    EPhrase("and total return"),
                    EPhrase("total return swaps"),
                    ENear("excluding", "swaps", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no longer was"),)),
            EFTSQuery(legs=(EPhrase("longer was party"),)),
            EFTSQuery(
                legs=(
                    EPhrase("mitigate the risk"),
                    EPhrase("the risk of"),
                    EPhrase("risk of mortgage"),
                    EPhrase("of mortgage defaults"),
                    ENear("mitigate", "defaults", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("non performance by"),
                    EPhrase("performance by counterparties"),
                    ENear("non", "counterparties", 3),
                )
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v167_deriv_inv_pre08",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "contracts", 5),
                ENear("investments", "derivative", 5),
                EToken("{fy}"),
            ),
            or_series=(
                "credit default",
                "credit risk",
                "counterparty",
                "swaps",
                "derivatives",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("lease"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v172_deriv_debt_time_pre04",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "debt", 8),
                ENear("derivative", "time", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "credit",
                "default",
                "counterparty",
                "swaps",
                "derivatives",
                "notional",
            ),
        ),
        neg=(
            (EFTSQuery(legs=(EPhrase("terminated"),)),)
            + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v181_trs_risk_val_fym1_pre08",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return"),
                ENear("risk", "value", 8),
                EToken("{fy_m1}"),
                EToken("ineffectiveness"),
            ),
            or_series=(
                "credit default",
                "credit risk",
                "counterparty",
                "swaps",
                "derivatives",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("may", "enter", 3),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("matured"),)),
            EFTSQuery(legs=(EToken("policyholders"),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v189_fair_notes_hedging_fy_pre08",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("fair", "notes", 6),
                ENear("fair", "hedging", 8),
                EToken("{fy}"),
                EToken("hedges"),
            ),
            or_series=(
                "credit default",
                "credit risk",
                "credit",
                "default",
                "swap",
                "swaps",
                "total return",
                "risk participation",
                "derivative",
                "derivatives",
                "guarantee",
                "guarantees",
                "counterparty",
                "collateral",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(EToken("sensitivity"),)),
            EFTSQuery(legs=(ENear("no", "outstanding", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v271_cds_not_07_mh4",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("credit", "default", 2),
                EToken("swaps"),
                EToken("notional"),
                EToken("values"),
                EToken("designation"),
                EToken("gain"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),)),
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
            EFTSQuery(legs=(ENear("settled", "in", 2),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="cr_v241_fin45_cr_derivs_not_pre08",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                ENear("fin", "45", 2),
                ENear("credit", "derivatives", 3),
                EToken("notional"),
                EToken("{fy}"),
                EToken("designation"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v241_mitig_cd_notional_pre08",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken("mitigating"),
                ENear("credit", "derivatives", 3),
                EToken("notional"),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cr_v246_unfunded_cds_not_pre08_mh3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken("unfunded"),
                ENear("credit", "default", 2),
                EToken("notional"),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v247_syn_fin45_not_pre08_mh3",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EToken("synthetic"),
                ENear("fin", "45", 2),
                EToken("notional"),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(ENear("no", "credit", 3), EToken("derivatives"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cr_v339_cds_not_07_cmp",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase("credit default"),
                EToken("swaps"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("values"),
                EToken("level"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "notional", "default"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("settled", "in", 2),)),
            EFTSQuery(legs=(EPhrase("reached maturity"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2007,
        min_hits=3,
    ),
]
