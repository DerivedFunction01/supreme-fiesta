"""Era-bounded pre-2009 commodity-price derivative rules (era_max <= 2008)."""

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
        rule_id="cp_d_oil_hedge_p04_c2",
        risk_class="cp",
        pos=EFTSQuery(legs=(ENear("oil", "hedge", 6), EToken("oil"), EToken("{fy}"))),
        neg=(
            EFTSQuery(
                legs=(ENear("without", "hedging", 6), ENear("settled", "swaps", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
            EFTSQuery(legs=(ENear("tariff", "rate", 3),)),
            EFTSQuery(legs=(ENear("no", "longer", 2), EToken("party"))),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_d_commodity_hedges_p04_c2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(ENear("commodity", "hedges", 6), EToken("commodity"), EToken("{fy}"))
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
            EFTSQuery(legs=(ENear("no", "futures", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_p04_fuel_hedge_6_c4",
        risk_class="cp",
        pos=EFTSQuery(legs=(ENear("fuel", "hedge", 6), EToken("fuel"), EToken("{fy}"))),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("did not hold"),
                    EPhrase("not hold any"),
                    EPhrase("hold any commodity"),
                    ENear("did", "commodity", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no commodity derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity swaps"),)),
            EFTSQuery(legs=(EPhrase("had no commodity"),)),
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
                    EPhrase("normal purchase and"),
                    EPhrase("purchase and normal"),
                    EPhrase("and normal sale"),
                    ENear("normal", "sale", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("no open commodity"),)),
            EFTSQuery(
                legs=(
                    EPhrase("did not enter"),
                    EPhrase("not enter into"),
                    EPhrase("enter into any"),
                    EPhrase("into any commodity"),
                    ENear("did", "commodity", 5),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("regulation as a"),
                    EPhrase("as a commodity"),
                    ENear("regulation", "commodity", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("carrying values and"),
                    EPhrase("values and estimated"),
                    EPhrase("and estimated fair"),
                    ENear("carrying", "fair", 4),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("no outstanding commodity"),
                    EPhrase("outstanding commodity futures"),
                    ENear("no", "futures", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("cost or supply"),
                    EPhrase("or supply of"),
                    EPhrase("supply of fuel"),
                    ENear("cost", "fuel", 4),
                )
            ),
            EFTSQuery(legs=(EPhrase("guaranteed depreciation arrangements"),)),
            EFTSQuery(
                legs=(
                    EPhrase("had no open"),
                    EPhrase("no open commodity"),
                    ENear("had", "commodity", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("except for unleveraged"),)),
            EFTSQuery(legs=(EPhrase("discontinued businesses"),)),
            EFTSQuery(legs=(EPhrase("impact of supply"),)),
            EFTSQuery(legs=(EPhrase("other costs for"),)),
            EFTSQuery(legs=(EPhrase("ability to protect"),)),
            EFTSQuery(legs=(EPhrase("qualitative assessment"),)),
            EFTSQuery(legs=(EPhrase("managed futures llc"),)),
            EFTSQuery(legs=(EPhrase("not derivatives are"),)),
            EFTSQuery(legs=(EPhrase("option of first"),)),
            EFTSQuery(legs=(EPhrase("non employee warrants"),)),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=5,
    ),
    EFTSRule(
        rule_id="cp_d_metals_options_p04",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(EToken("metals"), ENear("metals", "options", 6), EToken("{fy}"))
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cp_p04_gdist_sw",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase("gas distribution"),
                EToken("swaps"),
                EToken("{fy}"),
                EToken("losses"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("tariff", "rate", 3),)),
            EFTSQuery(legs=(ENear("not", "swaps", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v32_fut_ctr_fix_pre04",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("futures", "contracts", 2),
                EPhrase("fix the cost"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
            EFTSQuery(
                legs=(ENear("no", "commodity", 3), ENear("commodity", "derivatives", 2))
            ),
            EFTSQuery(legs=(EToken("cftc"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v269_gas_fut_mmbtu_07",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("natural", "gas", 2),
                EToken("futures"),
                EToken("mmbtu"),
                EToken("contracts"),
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
        rule_id="cp_v287_commodity_forward_2000_m3",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(ENear("commodity", "forward", 4), EToken("{fy}")),
            or_series=(
                "forward contract",
                "forward contracts",
                "forwards",
                "currency forward",
                "currency forwards",
                "foreign currency forward",
                "foreign currency forwards",
                "forward exchange contract",
                "forward exchange contracts",
                "rate forward",
                "commodity forward",
                "commodity forwards",
            ),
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
            EFTSQuery(legs=(ENear("contract", "expired", 6),)),
            EFTSQuery(legs=(ENear("contract", "settled", 6),)),
            EFTSQuery(legs=(ENear("contract", "terminated", 6),)),
            EFTSQuery(legs=(ENear("contract", "matured", 6),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cp_v248_gpc_fut_open_mark_pre01",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("natural", "gas", 2),
                EToken("power"),
                EToken("coal"),
                EToken("future"),
                EToken("open"),
                EToken("mark"),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(EToken("nuclear"), EToken("hydroelectric"))),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=6,
    ),
    EFTSRule(
        rule_id="cp_v396_crude_bbl_billions_fyp1_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EToken("{fy_p1}"),
                ENear("crude", "oil", 2),
                EToken("futures"),
                EToken("bbl"),
                EToken("contracts"),
                EToken("billions"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        min_hits=2,
    ),
    # --- v402 EXPAND: Gate-10-compliant zero-bleed CP commodity forward/netting rule (100493/2020 OOS) ---
    EFTSRule(
        rule_id="cp_v402_comm_fwd_inv_netting_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase("commodity forward"),
                EToken("hedge"),
                EToken("{fy}"),
                EToken("netting"),
            ),
            or_series=("commodity", "commodities"),
        ),
        neg=SHARED_NEG_02[:6],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
