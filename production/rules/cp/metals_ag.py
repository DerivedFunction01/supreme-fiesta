"""Metals, agriculture, and soft-commodity derivative rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_05,
    SHARED_NEG_11,
    SHARED_NEG_12,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cp_v165_copper_fut_sfy2",
        risk_class="cp",
        pos=EFTSQuery(legs=(ENear("copper", "futures", 8), EToken("{fy}"))),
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
            EFTSQuery(legs=(EToken("cftc"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_d_copper_hedge_all",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(EToken("copper"), ENear("copper", "hedge", 6), EToken("{fy}"))
        ),
        neg=(
            (
                EFTSQuery(legs=(EPhrase("no derivative"),)),
                EFTSQuery(legs=(EPhrase("no derivatives"),)),
                EFTSQuery(legs=(EPhrase("no commodity"),)),
                EFTSQuery(legs=(EPhrase("normal purchases"),)),
            )
            + (EFTSQuery(legs=(EPhrase("no hedging"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cp_d_metals_derivatives_all",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EToken("metals"),
                ENear("metals", "derivatives", 6),
                EToken("{fy}"),
                EToken("basis"),
                EToken("fair"),
                EToken("counterparty"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_d_metals_futures_all_c4",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(ENear("metals", "futures", 6), EToken("metals"), EToken("{fy}"))
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
            EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="cp_z2_corn_futures_sett_c3",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(ENear("corn", "futures", 4), EToken("settlement"), EToken("{fy}"))
        ),
        neg=SHARED_NEG_12,
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cp_z2_corn_futures_dl_c2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("corn", "futures", 4),
                ENear("derivative", "liabilities", 2),
                EToken("{fy}"),
            )
        ),
        neg=(EFTSQuery(legs=(EToken("cftc"),)),),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_d2_ag_fwd_fv",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("agricultural", "forward", 8),
                EPhrase("fair value"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "futures", 6), ENear("dealer", "swap", 6))
            ),
            EFTSQuery(legs=(ENear("no", "derivative", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="cp_v180_01_metals_inventory_forward",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(EPhrase("metals inventory"), EToken("forward"), EToken("{fy}"))
        ),
        neg=(
            (EFTSQuery(legs=(EPhrase("discontinued businesses"),)),)
            + (EFTSQuery(legs=(EPhrase("did not hold"),)),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v39_m2_corn_fut_prisk",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("price", "risk", 2),
                EToken("corn"),
                EToken("futures"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "commodity", 3), ENear("commodity", "derivatives", 2))
            ),
            EFTSQuery(legs=(EToken("cftc"),)),
        ),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cp_v39_m2_soy_fut_prisk",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("price", "risk", 2),
                EToken("soybean"),
                EToken("futures"),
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
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v277_cocoa_futs_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                EToken("cocoa"),
                ENear("futures", "contracts", 3),
                EToken(token="hedges"),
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
        rule_id="cp_v210_alum_pos_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("aluminum", "prices", 6, ordered=True),
                EPhrase("positions"),
                EToken("{fy}"),
                EToken(token="derivatives"),
            ),
            or_series=("hedge", "hedges", "swap", "swaps"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("normal purchases"),)),
            EFTSQuery(legs=(EPhrase("no commodity"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v211_corn_fwd_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("corn", "market", 6, ordered=True),
                EPhrase("forward"),
                EToken("{fy}"),
            ),
            or_series=("hedge", "hedges", "fair", "commodity"),
        ),
        neg=(EFTSQuery(legs=(EPhrase("normal purchases"),)),),
        tier="tier4",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v211_copper_sw_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("copper", "swap", 6, ordered=True),
                EPhrase("contracts"),
                EToken("{fy}"),
            ),
            or_series=("hedge", "hedges", "fair", "notional"),
        ),
        neg=(EFTSQuery(legs=(EPhrase("normal purchases"),)),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v213_newsprint_sw_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("newsprint", "swap", 4, ordered=True),
                EPhrase("agreements"),
                EToken("{fy}"),
            ),
            or_series=("fixed", "expiring", "expire", "contracts"),
        ),
        neg=SHARED_NEG_11,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v216_lean_hogs_futs_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "contracts", 2),
                EPhrase("futures contracts"),
                EToken("hogs"),
                EToken("silver"),
                EToken("{fy}"),
            ),
            or_series=("basis swap", "volatility", "notional", "hedging", "commodity"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v217_soy_alum_futs_ord",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("forward", "contracts", 2),
                EPhrase("futures contracts"),
                EToken("soybeans"),
                EToken("aluminum"),
                EToken("{fy}"),
            ),
            or_series=("notional", "short", "positions", "commodity", "derivatives"),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no commodity"),)),
            EFTSQuery(legs=(EPhrase("did not hold"),)),
            EFTSQuery(legs=(ENear("positions", "closed", 5),)),
            EFTSQuery(legs=(ENear("no", "balance", 4),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v329_coffee_fut_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(ENear("coffee", "futures", 3), EPhrase("contracts"), EToken("{fy}")),
            or_series=("derivative", "notional", "hedge", "commodity", "swap"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v340_copper_fut_cmp",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(EPhrase("copper futures"), EToken("{fy}")),
            or_series=("copper", "futures", "commodity", "derivative"),
        ),
        neg=SHARED_NEG_05,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v347 additions ---
    EFTSRule(
        rule_id="cp_v347_price_risk_nickel",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="price risk"),
                EToken(token="nickel"),
                EToken(token="{fy}"),
                EToken("notional"),
            ),
            or_series=("commodity", "swap", "swaps", "derivative", "price", "forward"),
        ),
        neg=(EFTSQuery(legs=(EToken(token="settled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="cp_v347_unrl_gain_coffee",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="unrealized gain"),
                EToken(token="coffee"),
                EToken(token="{fy}"),
            ),
            or_series=("commodity", "swap", "swaps", "derivative", "price", "forward"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v347_price_risk_soybeans",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="price risk"),
                EToken(token="soybeans"),
                EToken(token="{fy}"),
                EToken("hedged"),
            ),
            or_series=("commodity", "swap", "swaps", "derivative", "price", "forward"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    # --- v394 EXPAND addition (zero-bleed {fy_p1} recovery) ---
    EFTSRule(
        rule_id="cp_v394_corn_futures_million_fyp1",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("corn", "futures", 3),
                ENear("futures", "million", 8),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "commodity",
                "commodities",
                "futures",
                "forward",
                "swap",
                "swaps",
                "option",
                "collar",
                "derivative",
                "hedge",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no commodity derivatives"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(ENear("contracts", "expired", 4),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v410_comm_swap_alumi_p1_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("commodity", "swaps", 2),
                EToken("aluminum"),
                EPhrase("fair value"),
                EToken("{fy_p1}"),
                EToken(token="liability"),
            ),
            or_series=("commodity", "swaps", "swap", "aluminum"),
        ),
        neg=tuple(SHARED_NEG_02[:3]),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v410_comm_futu_bushe_p1_m2",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                ENear("commodity", "futures", 2),
                EToken("bushels"),
                EPhrase("fair value"),
                EToken("{fy_p1}"),
            ),
            or_series=("commodity", "futures", "bushels", "hedge"),
        ),
        neg=tuple(SHARED_NEG_02[:3]),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cp_v570_aluminum_s_fair_hedg",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="aluminum swap"),
                EToken("fair"),
                EToken("hedged"),
                EToken("{fy}"),
            ),
            or_series=(
                "commodity",
                "gas",
                "oil",
                "fuel",
                "swap",
                "swaps",
                "forward",
                "futures",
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
]
