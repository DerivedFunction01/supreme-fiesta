"""General and modern equity options, futures, index, and misc derivative rules."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_02,
    SHARED_NEG_06,
    SHARED_NEG_08,
    SHARED_NEG_10,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="eq_v116_call_put_prom",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("call", "put", 6),
                ENear("forward", "options", 6),
                EToken("promissory"),
                EToken("{fy}"),
                EToken("aoci"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v116_liab_bs_prom",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("liability", "black", 4),
                ENear("notes", "promissory", 6),
                EToken("warrants"),
                EToken("{fy}"),
                EToken("hedging"),
            )
        ),
        neg=(),
        local_neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
        ),
        local_neg_win=12,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v118_liab_opt_redemp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("liabilities", "option", 6),
                EToken("redemptions"),
                EToken("repricing"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    ENear("settled", "convertible", 6),
                    ENear("terminated", "derivatives", 6),
                )
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v108_deriv_mark_notes",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "mark", 4),
                ENear("value", "notes", 4),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "futures", 6), ENear("dealer", "swap", 6))
            ),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v99_eq_fut_fv_mh2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "futures", 3),
                ENear("futures", "fair", 2),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "swap", 6), ENear("trading", "forwards", 6))
            ),
            EFTSQuery(legs=(EPhrase("open trade equity"),)),
            EFTSQuery(legs=(EPhrase("members equity"),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(
            EFTSQuery(legs=(EPhrase("equity in"),)),
            EFTSQuery(legs=(EPhrase("open trade equity"),)),
            EFTSQuery(legs=(EPhrase("members equity"),)),
        ),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v99_eq_fut_not_mh1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "futures", 3),
                ENear("futures", "notional", 6),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("open trade equity"),)),
            EFTSQuery(legs=(EPhrase("members equity"),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v97_eq_idx_fut_fy2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "index", 2),
                ENear("index", "futures", 2),
                EToken("{fy}"),
                EToken("convertible"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("trading", "swap", 6), ENear("trading", "forwards", 6))
            ),
            EFTSQuery(legs=(EPhrase("for future funding"),)),
            EFTSQuery(legs=(EPhrase("open trade equity"),)),
            EFTSQuery(legs=(EPhrase("members equity"),)),
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("growth", "stock", 2), EToken("portfolio"))),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_g78_pref_put_bs_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("preferred", "stock", 3),
                ENear("option", "put", 3),
                ENear("black", "model", 3),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("reclassification to equity"),)),
            EFTSQuery(legs=(EPhrase("reclassified to equity"),)),
            EFTSQuery(legs=(ENear("reclassified", "equity", 4),)),
            EFTSQuery(legs=(ENear("reclassification", "equity", 4),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(EPhrase("no warrant liability"),)),
            EFTSQuery(legs=(EPhrase("no warrant liabilities"),)),
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("no longer outstanding"),)),
            EFTSQuery(legs=(EPhrase("not considered derivatives"),)),
            EFTSQuery(legs=(EPhrase("not derivative instruments"),)),
            EFTSQuery(legs=(EPhrase("did not hold"), EToken("derivatives"))),
            EFTSQuery(legs=(EPhrase("did not enter"), EToken("derivatives"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v74_eq_price_risk_std_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "price", 2),
                EToken("risk"),
                ENear("fair", "value", 6),
                EToken("derivative"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(
                legs=(ENear("classified", "equity", 3), EPhrase("stockholders equity"))
            ),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(ENear("expired", "unexercised", 4),)),
            EFTSQuery(legs=(ENear("did", "not", 3), EToken("bifurcate"))),
            EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v73_eq_ctr_fv_tbl",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "contracts", 2),
                ENear("fair", "value", 2),
                EToken("notional"),
                EToken("{fy}"),
                EToken("hedged"),
                EToken("liability"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(
                legs=(ENear("classified", "equity", 3), EPhrase("stockholders equity"))
            ),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(EPhrase("statements of shareholders"),)),
        ),
        tier="tier3",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_3z_st_fut_fv_fvs_c2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("stock", "futures", 3),
                ENear("fair", "value", 2),
                ENear("fair", "values", 2),
                EToken("{fy}"),
                EToken("designation"),
            )
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_3z_eq_link_not_l3_c2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "linked", 2),
                ENear("level", "3", 2),
                EToken("notional"),
                EToken("{fy}"),
                EToken("derivatives"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_3s_eq_ctr_bs_dls_c2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "contracts", 2),
                ENear("black", "scholes", 2),
                ENear("derivative", "liabilities", 2),
                EToken("{fy}"),
                EToken("notional"),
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
        rule_id="eq_c_eqc_hed_n8",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity contracts"),
                ENear("contracts", "hedge", 8),
                EToken("{fy}"),
                EToken("settlement"),
                EToken("foreign"),
                EToken("loan"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("as other expense"),)),
            EFTSQuery(legs=(EPhrase("accumulated comprehensive"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_3z_eq_link_sfas133_deriv_c1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "linked", 2),
                ENear("sfas", "133", 2),
                EToken("derivative"),
                EToken("{fy}"),
                EToken("carrying"),
            )
        ),
        neg=SHARED_NEG_08,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v160_to_hedge_eq_sfy2",
        risk_class="eq",
        pos=EFTSQuery(legs=(EPhrase("to hedge equity"), EToken("{fy}"))),
        neg=(
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(ENear("warrants", "indexed", 6), ENear("own", "stock", 3))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v21_eqderivs_075_outst_c1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivatives", 3),
                ENear("07", "5", 2),
                EToken("outstanding"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(ENear("warrants", "indexed", 6), ENear("own", "stock", 3))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_m_equity_options_fy_c3",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity options"),
                EToken("{fy}"),
                EToken("hedged"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("attributable to redeemable"),
                    EPhrase("to redeemable noncontrolling"),
                    ENear("attributable", "noncontrolling", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("proceeds from sale"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="eq_d_brokerage_eq_opt",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("equity", "option", 2), EToken("brokerage"), EToken("{fy}"))
        ),
        neg=(
            (
                EFTSQuery(
                    legs=(ENear("warrants", "indexed", 8), ENear("own", "stock", 3))
                ),
                EFTSQuery(
                    legs=(
                        ENear("warrants", "additional", 4),
                        ENear("paid", "capital", 3),
                    )
                ),
                EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
                EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
                EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
                EFTSQuery(
                    legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
                ),
                EFTSQuery(legs=(ENear("options", "expired", 6),)),
                EFTSQuery(legs=(EToken(token="settled"),), or_series=()),
            )
            + (EFTSQuery(legs=(ENear("not", "use", 2), EToken("derivative"))),)
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_m_index_futures_equity_c4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("futures", "equity", 8),
                EPhrase("index futures"),
                EToken("{fy}"),
                EToken("notional"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("approximates their fair"),
                    EPhrase("their fair value"),
                    ENear("approximates", "value", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no warrant liability"),)),
            EFTSQuery(legs=(EPhrase("no warrant liabilities"),)),
            EFTSQuery(legs=(EPhrase("reclassification to equity"),)),
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
            EFTSQuery(legs=(EPhrase("we reclassified the"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock warrants prior"),
                    EPhrase("warrants prior to"),
                    ENear("stock", "to", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("converted to warrants"),
                    EPhrase("to warrants to"),
                    ENear("converted", "to", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no equity"), ENear("equity", "derivatives", 6))),
            EFTSQuery(
                legs=(
                    EPhrase("our equity method"),
                    EPhrase("equity method investments"),
                    ENear("our", "investments", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("attributable to redeemable"),
                    EPhrase("to redeemable noncontrolling"),
                    ENear("attributable", "noncontrolling", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("deferred compensation program"),)),
            EFTSQuery(legs=(EPhrase("warrant only"),)),
            EFTSQuery(legs=(EPhrase("embedded control"),)),
            EFTSQuery(legs=(EPhrase("embedded cost"),)),
            EFTSQuery(legs=(EPhrase("embedded into"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock options was"),
                    EPhrase("options was calculated"),
                    ENear("stock", "calculated", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("warrant agreements that"),)),
            EFTSQuery(legs=(EPhrase("do we anticipate"),)),
            EFTSQuery(legs=(EPhrase("as other expense"),)),
            EFTSQuery(
                legs=(
                    EPhrase("convertible preferred stock"),
                    EPhrase("preferred stock warrant"),
                    ENear("convertible", "warrant", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("expired unexercised in"),)),
            EFTSQuery(legs=(EPhrase("specific hedge accounting"),)),
            EFTSQuery(legs=(EPhrase("proceeds from sale"),)),
            EFTSQuery(legs=(EPhrase("regulated marketplaces"),)),
            EFTSQuery(legs=(EPhrase("adopted this guidance"),)),
            EFTSQuery(legs=(EPhrase("market services"),)),
            EFTSQuery(legs=(EPhrase("equity price fluctuations"),)),
            EFTSQuery(legs=(EPhrase("new venture"),)),
            EFTSQuery(legs=(EPhrase("accumulated comprehensive"),)),
            EFTSQuery(legs=(EPhrase("unvested options outstanding"),)),
            EFTSQuery(legs=(EPhrase("transferred them"),)),
            EFTSQuery(legs=(EPhrase("payment of dividends"),)),
            EFTSQuery(legs=(EPhrase("stock purchase warrants"),)),
            EFTSQuery(
                legs=(
                    EPhrase("consideration for the"),
                    EPhrase("for the assets"),
                    EPhrase("the assets purchased"),
                    ENear("consideration", "purchased", 4),
                )
            ),
            EFTSQuery(legs=(ENear("funds", "time", 5),)),
            EFTSQuery(legs=(EPhrase("no warrants"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="eq_v43_idx_ann4_crediting",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("indexed", "annuities", 4),
                EToken("crediting"),
                EToken("derivatives"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("warrants", "indexed", 8), ENear("own", "stock", 3))),
            EFTSQuery(
                legs=(ENear("warrants", "additional", 4), ENear("paid", "capital", 3))
            ),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
            EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(
                legs=(
                    ENear("stock", "based", 2),
                    EToken("compensation"),
                    EToken("warrants"),
                )
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v54_promissory_deriv_remeas_lvl3",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("promissory"),
                EToken("derivative"),
                EToken("remeasurement"),
                ENear("level", "3", 2),
                EToken("{fy}"),
                EToken("warrant"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EPhrase("treasury stock method"),)),
            EFTSQuery(legs=(EToken("antidilutive"),)),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(ENear("no", "warrants", 3),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v58_promissory_gl_liab",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("convertible", "promissory", 3),
                EToken("derivative"),
                ENear("gain", "loss", 2),
                ENear("liability", "classified", 6),
                EToken("{fy}"),
                EToken("foreign"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("treasury stock method"),)),
            EFTSQuery(legs=(EToken("antidilutive"),)),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v60_stk_fut_mtm",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("stock", "futures", 6),
                EPhrase("mark to market"),
                EToken("{fy}"),
                EToken("derivative"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
            EFTSQuery(legs=(EPhrase("no warrant liability"),)),
            EFTSQuery(legs=(EPhrase("no warrant liabilities"),)),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(EPhrase("no embedded"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EPhrase("not a derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("no longer outstanding"),)),
            EFTSQuery(legs=(EPhrase("treasury stock method"),)),
            EFTSQuery(legs=(EToken("antidilutive"),)),
            EFTSQuery(legs=(EPhrase("unvested options outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock options was"),
                    EPhrase("options was calculated"),
                    ENear("stock", "calculated", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("expired unexercised in"),)),
            EFTSQuery(legs=(EPhrase("as other expense"),)),
            EFTSQuery(
                legs=(
                    EPhrase("approximates their fair"),
                    EPhrase("their fair value"),
                    ENear("approximates", "value", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("reclassification to equity"),)),
            EFTSQuery(legs=(EPhrase("we reclassified the"),)),
            EFTSQuery(legs=(EPhrase("warrant only"),)),
            EFTSQuery(legs=(EPhrase("embedded control"),)),
            EFTSQuery(legs=(EPhrase("embedded cost"),)),
            EFTSQuery(legs=(EPhrase("embedded into"),)),
            EFTSQuery(legs=(EPhrase("warrant agreements that"),)),
            EFTSQuery(legs=(EPhrase("do we anticipate"),)),
            EFTSQuery(
                legs=(
                    EPhrase("attributable to redeemable"),
                    EPhrase("to redeemable noncontrolling"),
                    ENear("attributable", "noncontrolling", 3),
                )
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v60_eq_link_hedg_c3_nb",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "linked", 4),
                EToken("hedging"),
                EToken("{fy}"),
                EToken(token="hedge"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(
                    EPhrase("approximates their fair"),
                    EPhrase("their fair value"),
                    ENear("approximates", "value", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no warrant liability"),)),
            EFTSQuery(legs=(EPhrase("no warrant liabilities"),)),
            EFTSQuery(legs=(EPhrase("reclassification to equity"),)),
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
            EFTSQuery(legs=(EPhrase("we reclassified the"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock warrants prior"),
                    EPhrase("warrants prior to"),
                    ENear("stock", "to", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("converted to warrants"),
                    EPhrase("to warrants to"),
                    ENear("converted", "to", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("no equity"), ENear("equity", "derivatives", 6))),
            EFTSQuery(
                legs=(
                    EPhrase("our equity method"),
                    EPhrase("equity method investments"),
                    ENear("our", "investments", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("attributable to redeemable"),
                    EPhrase("to redeemable noncontrolling"),
                    ENear("attributable", "noncontrolling", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("deferred compensation program"),)),
            EFTSQuery(legs=(EPhrase("warrant only"),)),
            EFTSQuery(legs=(EPhrase("embedded control"),)),
            EFTSQuery(legs=(EPhrase("embedded cost"),)),
            EFTSQuery(legs=(EPhrase("embedded into"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock options was"),
                    EPhrase("options was calculated"),
                    ENear("stock", "calculated", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("warrant agreements that"),)),
            EFTSQuery(legs=(EPhrase("do we anticipate"),)),
            EFTSQuery(legs=(EPhrase("as other expense"),)),
            EFTSQuery(
                legs=(
                    EPhrase("convertible preferred stock"),
                    EPhrase("preferred stock warrant"),
                    ENear("convertible", "warrant", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("expired unexercised in"),)),
            EFTSQuery(legs=(EPhrase("specific hedge accounting"),)),
            EFTSQuery(legs=(EPhrase("proceeds from sale"),)),
            EFTSQuery(legs=(EPhrase("regulated marketplaces"),)),
            EFTSQuery(legs=(EPhrase("adopted this guidance"),)),
            EFTSQuery(legs=(EPhrase("market services"),)),
            EFTSQuery(legs=(EPhrase("equity price fluctuations"),)),
            EFTSQuery(legs=(EPhrase("new venture"),)),
            EFTSQuery(legs=(EPhrase("accumulated comprehensive"),)),
            EFTSQuery(legs=(EPhrase("unvested options outstanding"),)),
            EFTSQuery(legs=(EPhrase("transferred them"),)),
            EFTSQuery(legs=(EPhrase("payment of dividends"),)),
            EFTSQuery(legs=(EPhrase("stock purchase warrants"),)),
            EFTSQuery(
                legs=(
                    EPhrase("consideration for the"),
                    EPhrase("for the assets"),
                    EPhrase("the assets purchased"),
                    ENear("consideration", "purchased", 4),
                )
            ),
            EFTSQuery(legs=(ENear("funds", "time", 5),)),
            EFTSQuery(legs=(EPhrase("no warrants"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EPhrase("not a derivative"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="eq_v60p_note_hedge_instrument",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("note", "hedge", 4),
                EToken("instrument"),
                EToken("{fy}"),
                EToken("pricing"),
                EToken("designated"),
                EToken("counterparties"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
            EFTSQuery(legs=(EPhrase("no warrant liability"),)),
            EFTSQuery(legs=(EPhrase("no warrant liabilities"),)),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(EPhrase("no embedded"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EPhrase("not a derivative"),)),
            EFTSQuery(legs=(EPhrase("no derivatives"),)),
            EFTSQuery(legs=(EPhrase("no derivative"),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("no longer outstanding"),)),
            EFTSQuery(legs=(EPhrase("treasury stock method"),)),
            EFTSQuery(legs=(EToken("antidilutive"),)),
            EFTSQuery(legs=(EPhrase("unvested options outstanding"),)),
            EFTSQuery(
                legs=(
                    EPhrase("stock options was"),
                    EPhrase("options was calculated"),
                    ENear("stock", "calculated", 3),
                )
            ),
            EFTSQuery(
                legs=(
                    EPhrase("our equity method"),
                    EPhrase("equity method investments"),
                    ENear("our", "investments", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("expired unexercised in"),)),
            EFTSQuery(legs=(EPhrase("as other expense"),)),
            EFTSQuery(
                legs=(
                    EPhrase("approximates their fair"),
                    EPhrase("their fair value"),
                    ENear("approximates", "value", 3),
                )
            ),
            EFTSQuery(legs=(EPhrase("reclassification to equity"),)),
            EFTSQuery(legs=(EPhrase("we reclassified the"),)),
            EFTSQuery(legs=(EPhrase("warrant only"),)),
            EFTSQuery(legs=(EPhrase("embedded control"),)),
            EFTSQuery(legs=(EPhrase("embedded cost"),)),
            EFTSQuery(legs=(EPhrase("embedded into"),)),
            EFTSQuery(legs=(EPhrase("warrant agreements that"),)),
            EFTSQuery(legs=(EPhrase("do we anticipate"),)),
            EFTSQuery(
                legs=(
                    EPhrase("attributable to redeemable"),
                    EPhrase("to redeemable noncontrolling"),
                    ENear("attributable", "noncontrolling", 3),
                )
            ),
            EFTSQuery(legs=(ENear("notes", "converted", 5),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v89_eq_price_risk_liab_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "{fy}", 8),
                ENear("derivative", "liabilities", 3),
                EPhrase("equity price risk"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no equity"), EToken("derivatives"))),
            EFTSQuery(legs=(ENear("did", "hold", 4), EPhrase("equity derivatives"))),
            EFTSQuery(legs=(EPhrase("not a party"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("equity classification"), EToken("warrants"))),
            EFTSQuery(legs=(ENear("warrants", "indexed", 8), ENear("own", "stock", 3))),
        ),
        tier="standard",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v126_eq_idx_deriv_fy",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity indexed derivatives"),
                EToken("liabilities"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(
                legs=(ENear("classified", "equity", 3), EPhrase("stockholders equity"))
            ),
            EFTSQuery(legs=(ENear("not", "bifurcated", 3),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v132_deriv_used_opt",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("derivative used"),
                ENear("derivatives", "options", 6),
                EToken("{fy}"),
                EToken("summarized"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(ENear("no", "option", 4),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v149_equity_indexed",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "indexed", 2),
                EPhrase("equity indexed"),
                EToken("{fy}"),
            ),
            or_series=("derivative", "derivatives", "annuities", "annuity"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "embedded", 4),)),
            EFTSQuery(legs=(ENear("not", "derivative", 4),)),
            EFTSQuery(legs=(EPhrase("life insurance"),)),
            EFTSQuery(legs=(EPhrase("deferred compensation"),)),
            EFTSQuery(legs=(ENear("prior", "scheduled", 4),)),
            EFTSQuery(legs=(EPhrase("do not use"),)),
        ),
        tier="standard",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v158_fair_index",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "fair", 8),
                ENear("fair", "index", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
                "option",
                "options",
                "forward",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(EToken("matured"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v176_opt_bus_chg",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("options", "business", 6),
                ENear("options", "changes", 6),
                EToken("{fy}"),
                EToken("liability"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "convertible",
                "conversion",
                "call option",
                "put option",
                "equity swap",
                "capped call",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("matured"),)),
            EFTSQuery(legs=(ENear("may", "enter", 2),)),
            EFTSQuery(legs=(EPhrase("stockholders equity"),)),
            EFTSQuery(legs=(EToken("adoption"),)),
            EFTSQuery(legs=(EPhrase("on behalf of"),)),
            EFTSQuery(legs=(EToken("cancelled"),)),
        ),
        tier="tier1",
        scope="sent_fy5",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v187_auth_deriv_ensure",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("authorized", "derivative", 8),
                ENear("derivative", "ensure", 8),
                EToken("{fy}"),
                EToken("model"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "equity",
                "common stock",
                "convertible",
                "call option",
                "call options",
                "put option",
                "put options",
                "earnout",
                "accelerated share",
                "collar",
                "forward",
                "derivative",
                "derivatives",
                "option",
                "options",
            ),
        ),
        neg=SHARED_NEG_10,
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v204_capped_call_mh2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("capped", "call", 2, ordered=True),
                EPhrase("capped call"),
                EToken("{fy}"),
            ),
            or_series=("convertible", "strike", "option", "hedge", "hedging"),
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("clearly and closely"),)),
            EFTSQuery(legs=(EToken("equity"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v270_eq_drv_ctr4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("{fy}"),
                ENear("equity", "derivative", 2),
                EToken("contracts"),
                EToken("fair"),
            )
        ),
        neg=SHARED_NEG_02,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="eq_v304_eq_derivs_deriv_liab_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "liabilities", 2),
                EPhrase("equity derivatives"),
                EToken("{fy}"),
                EToken("hedges"),
            ),
            or_series=(
                "equity",
                "derivative",
                "derivatives",
                "liabilities",
                "liability",
                "fair",
                "value",
                "swap",
            ),
        ),
        neg=SHARED_NEG_06,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v304_eq_opts_deriv_ast_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "assets", 2),
                EPhrase("equity options"),
                EToken("{fy}"),
                EToken("loans"),
                EToken("prior"),
            ),
            or_series=(
                "equity",
                "option",
                "options",
                "derivative",
                "assets",
                "asset",
                "fair",
                "value",
            ),
        ),
        neg=SHARED_NEG_06,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v305_eq_derivs_expires_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity derivatives"),
                EToken("expiring"),
                EToken("{fy}"),
                EToken("designation"),
            ),
            or_series=(
                "equity",
                "derivative",
                "derivatives",
                "expiring",
                "expire",
                "option",
                "swap",
                "fair",
            ),
        ),
        neg=SHARED_NEG_06 + (EFTSQuery(legs=(EToken(token="lawsuit"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v308_eq_sws_w5_remeas_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("equity swaps"), EToken("remeasurement"), EToken("{fy}")),
            or_series=(
                "equity",
                "swap",
                "swaps",
                "remeasurement",
                "derivative",
                "fair",
                "value",
                "gain",
            ),
        ),
        neg=SHARED_NEG_06,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v308_eq_col_w5_settle_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("equity collar"), EToken("settlement"), EToken("{fy}")),
            or_series=(
                "equity",
                "collar",
                "settlement",
                "settled",
                "derivative",
                "option",
                "fair",
                "value",
            ),
        ),
        neg=SHARED_NEG_06,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v318_nr_eq_put_counterpty_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "put", 6),
                EPhrase("counterparty"),
                EToken("{fy}"),
                EToken("realized"),
            ),
            or_series=(
                "equity",
                "put",
                "counterparty",
                "derivative",
                "option",
                "swap",
                "fair",
                "value",
            ),
        ),
        neg=SHARED_NEG_01
        + (EFTSQuery(legs=(EToken(token="cancelled"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v328_idx_fut_mh3",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "index", 2),
                EPhrase("futures contracts"),
                EToken("{fy}"),
                EToken("inception"),
            ),
            or_series=(
                "derivative",
                "hedge",
                "hedging",
                "fair",
                "value",
                "notional",
                "annuity",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("margin deposits"),)),
            EFTSQuery(legs=(EPhrase("plan assets"),)),
            EFTSQuery(legs=(EPhrase("exchange traded funds"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=4,
    ),
    EFTSRule(
        rule_id="eq_v330_fair_index_fym1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "fair", 8),
                ENear("fair", "index", 8),
                EToken("{fy}"),
                EPhrase("fair value"),
                EToken("{fy_m1}"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "swap",
                "swaps",
                "derivative",
                "derivatives",
                "option",
                "options",
                "forward",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no derivative instruments"),)),
            EFTSQuery(legs=(ENear("did", "not", 3),)),
            EFTSQuery(legs=(EToken("matured"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v332_price_risk_liab_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "{fy}", 8),
                ENear("derivative", "liabilities", 3),
                EPhrase("equity price risk"),
            ),
            or_series=("fair value", "level 3", "warrant", "equity price"),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v337_eq_link_not_l3_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "linked", 2),
                EPhrase("level 3"),
                EToken("notional"),
                EToken("{fy}"),
                EToken("derivatives"),
                EToken("hedges"),
            ),
            or_series=("equity", "linked", "notional", "level"),
        ),
        neg=(EFTSQuery(legs=(EPhrase("clearly and closely"),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v339_eq_fut_fv_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "futures", 3),
                ENear("futures", "fair", 6),
                EPhrase("fair value"),
                EToken("{fy}"),
            ),
            or_series=("equity", "futures", "fair", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EToken("settled"),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v342_unrl_loss_eq_deriv",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("unrealized loss"),
                EPhrase("equity derivative"),
                EToken("{fy}"),
                EToken("liability"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "shares",
                "convertible",
                "derivative",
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
    EFTSRule(
        rule_id="eq_v379_conv_feat_deriv_e5_woul",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "feature", 3, ordered=True),
                EToken("derivative"),
                EToken("lattice"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EPhrase("would be"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v383 EXPAND: {fy_m1}/{fy_p1}-anchored zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v383_warr_level3_fym1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("warrant", "level", 8), EToken("liability"), EToken("{fy_m1}"))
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
        rule_id="eq_v383_warr_level3_fyp1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("warrant", "level", 8), EToken("liability"), EToken("{fy_p1}"))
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
        rule_id="eq_v383_warr_liab_bifurc_fym1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "liability", 8),
                EToken("bifurcated"),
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
        rule_id="eq_v383_warr_liabs_round_fym1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "liabilities", 8),
                EToken("round"),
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
        rule_id="eq_v383_conv_deriv_cpty_fyp1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "derivative", 8),
                EToken("counterparty"),
                EToken("{fy_p1}"),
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
        rule_id="eq_v383_convertible_ratchet_fym1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("convertible", "derivative", 8),
                EToken("ratchet"),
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
    # --- v414 EXPAND: Gate-10-composed zero-bleed EQ rules (ALL +4/+0) ---
    EFTSRule(
        rule_id="eq_v414_equi_deri_swap_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivative", 3),
                EToken("swap"),
                EPhrase("equity linked"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v414_capp_call_settl_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("capped", "call", 3),
                EToken("settlements"),
                EPhrase("net share"),
                EToken("{fy_p1}"),
                EToken("collateral"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v414_shar_repu_call_fy_m1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("share", "repurchase", 3),
                EToken("call"),
                EPhrase("return swap"),
                EToken("{fy_m1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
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
        rule_id="eq_v414_equi_deri_redem_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivatives", 3),
                EToken("redemption"),
                EPhrase("return swap"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v416 EXPAND: Gate-10-composed zero-bleed EQ rules (breaks 0.8000 F1 & 0.8500 P!) ---
    EFTSRule(
        rule_id="eq_v416_equi_hedg_binom_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "hedge", 4),
                EToken("binomial"),
                EPhrase("forward purchase"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v416_warr_liab_strik_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liabilities", 4),
                EToken("strike"),
                EPhrase("down round"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=(),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v418 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v418_equi_opti_capp_spon_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "option", 4),
                EToken("capped"),
                EToken("sponsor"),
                EPhrase("fair value"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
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
        rule_id="eq_v418_equi_deri_coll_exch_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivative", 4),
                EToken("collar"),
                EToken("exchangeable"),
                EPhrase("exercise price"),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "convertible",
                "option",
                "forward",
                "swap",
            ),
        ),
        neg=SHARED_NEG_02[:3],
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v424 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v424_matu_carl_warr_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("warrant liability"),
                EToken("maturing"),
                EToken("carlo"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
        rule_id="eq_v424_bino_latt_conv_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("convertible senior"),
                EToken("binomial"),
                EToken("lattice"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
        rule_id="eq_v424_deta_pled_put_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("put option"),
                EToken("detachable"),
                EToken("pledged"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
    # --- v426 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v426_spac_tran_fair_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("fair value"),
                EToken("spac"),
                EToken("tranche"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
        rule_id="eq_v426_earn_cash_stri_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("strike price"),
                EToken("earnout"),
                EToken("cashless"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
        rule_id="eq_v426_spon_capp_embe_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("embedded derivative"),
                EToken("sponsor"),
                EToken("capped"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
    # --- v428 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v428_deta_tend_call_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("call option"),
                EToken("detachable"),
                EToken("tender"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
        rule_id="eq_v428_pled_noti_rede_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("redeemable convertible"),
                EToken("pledged"),
                EToken("notional"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative"),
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
    # --- v430 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v430_cash_seni_equi_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity swap"),
                EToken("cash"),
                EToken("senior"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v432 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v432_roun_trig_call_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("call option"),
                EToken("round"),
                EToken("trigger"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v432_deta_brid_tota_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return"),
                EToken("detachable"),
                EToken("bridge"),
                EToken("{fy_p1}"),
                EToken("hedging"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v432_rede_reme_conv_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("convertible note"),
                EToken("redeemable"),
                EToken("remeasured"),
                EToken("{fy_p1}"),
                EToken("hedging"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v434 EXPAND: Gate-10-composed zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v434_escr_mile_call_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("call option"),
                EToken("escrow"),
                EToken("milestone"),
                EToken("{fy_p1}"),
                EToken("derivative"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v434_escr_repr_call_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("call options"),
                EToken("escrow"),
                EToken("repriced"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v434_brid_pled_conv_fy_p1",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("convertible notes"),
                EToken("bridge"),
                EToken("pledged"),
                EToken("{fy_p1}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v436 EXPAND: sent_pos ENear 3-leg zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v436_link_bino_warlia_sp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "liability", 4),
                EToken("linked"),
                EToken("binomial"),
                EToken("designation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v436_brid_link_warlia_sp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liability", 4),
                EToken("bridge"),
                EToken("linked"),
                EToken("notional"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v436_stri_trig_warlia_sp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liability", 4),
                EToken("strike"),
                EToken("trigger"),
                EToken("gains"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v438 EXPAND: sent_pos ENear 3-leg zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v438_brid_liqu_warlia_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liabilities", 4),
                EToken("bridge"),
                EToken("liquidation"),
                EToken("designation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v438_escr_liqu_warder_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "derivative", 4),
                EToken("escrow"),
                EToken("liquidation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v440 EXPAND: sent_pos ENear 3-leg zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v440_ceil_coup_makwho_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("make", "whole", 4),
                EToken("ceiling"),
                EToken("coupon"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v440_hedg_exti_equlin_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "linked", 4),
                EToken("hedged"),
                EToken("extinguishment"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v440_swap_modi_warlia_w6",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liabilities", 6),
                EToken("swaps"),
                EToken("modification"),
                EToken("notional"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v442 EXPAND: sent_pos ENear(w=6) 3-leg zero-bleed EQ rule ---
    EFTSRule(
        rule_id="eq_v442_clas_hybr_warlia_w6",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrants", "liabilities", 6),
                EToken("classified"),
                EToken("hybrid"),
                EToken("notional"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v444 EXPAND: fresh sent_pos ENear(w=4) 3-leg zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v444_conv_asr_dergai_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "gain", 4),
                EToken("convertible"),
                EToken("asr"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v444_deta_canc_derlos_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "loss", 4),
                EToken("detachable"),
                EToken("cancelled"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v444_escr_bifu_serwar_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("series", "warrant", 4),
                EToken("escrow"),
                EToken("bifurcation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v446 EXPAND: exact phrase + sent_pos ENear(w=4) 3-leg zero-bleed EQ rules ---
    EFTSRule(
        rule_id="eq_v446_notion_deta_liqu",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("notional amount of"),
                EToken("detachable"),
                EToken("liquidation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v446_cont_hybr_prewar_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("preferred", "warrant", 4),
                EToken("contingent"),
                EToken("hybrid"),
                EToken("hedge"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v446_floo_exti_warval_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "valuation", 4),
                EToken("floor"),
                EToken("extinguishment"),
                EToken("unobservable"),
                EToken("underlying"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v448 EXPAND: exact phrases (carrying amount / notional amount of) + sent_pos ENear(w=4) 3-leg EQ rules ---
    EFTSRule(
        rule_id="eq_v448_carryi_canc_claw",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("carrying amount"),
                EToken("canceled"),
                EToken("clawback"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v448_carryi_coll_claw",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("carrying amount"),
                EToken("collar"),
                EToken("clawback"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v448_notion_bifu_call",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("notional amount of"),
                EToken("bifurcated"),
                EToken("callable"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v448_call_rede_equder_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivative", 4),
                EToken("callable"),
                EToken("redemption"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v448_exti_rese_equder_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivative", 4),
                EToken("extinguishment"),
                EToken("reset"),
                EToken("designated"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v450 EXPAND: fresh EQ sent_pos ENear(w=4) 3-leg zero-bleed OOS rules ---
    EFTSRule(
        rule_id="eq_v450_call_mezz_presto_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("preferred", "stock", 4),
                EToken("callable"),
                EToken("mezzanine"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v450_deta_spon_derlia_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("derivative", "liability", 4),
                EToken("detachable"),
                EToken("sponsor"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v450_escr_call_calopt_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("call", "option", 4),
                EToken("escrow"),
                EToken("callable"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v450_penn_whol_conopt_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "option", 4),
                EToken("penny"),
                EToken("whole"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v452 EXPAND: wider phrase families (embedded derivative / fair value hierarchy) + ENear(private/placement,4) ---
    EFTSRule(
        rule_id="eq_v452_embedd_coll_repr",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("embedded derivative"),
                EToken("collar"),
                EToken("repricing"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v452_fairva_escr_repr",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("fair value hierarchy"),
                EToken("escrow"),
                EToken("repricing"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v454 EXPAND: sibling accounting phrase (derivative liabilities) + ENear(convertible/debentures,4) ---
    EFTSRule(
        rule_id="eq_v454_deriva_canc_mezz",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("derivative liabilities"),
                EToken("canceled"),
                EToken("mezzanine"),
                EToken("notional"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v454_hybr_rese_condeb_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("convertible", "debentures", 4),
                EToken("hybrid"),
                EToken("reset"),
                EToken("designation"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v456_convfe_canc_repr",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("conversion feature"),
                EToken("canceled"),
                EToken("reprice"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v456_embedd_call_mezz",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("embedded derivative"),
                EToken("callable"),
                EToken("mezzanine"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v456_montec_debe_indu",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("monte carlo"),
                EToken("debentures"),
                EToken("inducement"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v456_eqder_deta_spon_w4",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "derivatives", 4),
                EToken("detachable"),
                EToken("sponsor"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v458_hybr_recl_eq_con",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity contracts"),
                EToken("hybrid"),
                EToken("reclassified"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v460_cont_repr_conv_p",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "price", 6),
                EToken("contingent"),
                EToken("reprice"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v460_bifu_escr_down_r",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("down", "round", 4),
                EToken("bifurcate"),
                EToken("escrow"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v462 EXPAND: fresh EQ anchor pivot (conversion price, conversion feature, TRS, derivative liability) ---
    EFTSRule(
        rule_id="eq_v462_reme_repr_conv_p",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "price", 6),
                EToken("remeasured"),
                EToken("repriced"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v462_pipe_stru_conv_f",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("conversion feature"),
                EToken("pipe"),
                EToken("structured"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v462_plac_stan_deriv_",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("derivative liability"),
                EToken("placement"),
                EToken("standalone"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "outstanding", 3),), or_series=()),
            EFTSQuery(legs=(ENear("none", "outstanding", 4),), or_series=()),
        ),
        tier="standard",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v464 EXPAND: DEV-mined zero-bleed strong/mh=2 EQ rules ---
    EFTSRule(
        rule_id="eq_v464_conv_n4_coll_repr",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear(left="convertible", right="note", width=4, ordered=False),
                EToken("collateralized"),
                EToken("repriced"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v464_conv_p6_amor_brid",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear(left="conversion", right="price", width=6, ordered=False),
                EToken("amortizing"),
                EToken("bridge"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v468 EXPAND: DEV-mined zero-bleed strong/mh=2 EQ rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="eq_v468_share_r_w5_clea_guar",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear(left="share", right="repurchase", width=5, ordered=False),
                EToken("cleared"),
                EToken("guaranty"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v472 EXPAND: DEV-mined zero-bleed EPhrase + 2 EToken strong/mh=2 EQ rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="eq_v472_ep_conv_notes_guar_indu",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("convertible notes"),
                EToken("guaranty"),
                EToken("inducement"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v476 EXPAND: 2 clean strong/mh=2 EQ rules (+2 TP / 0 FP -> EQ FNs 201->199) ---
    EFTSRule(
        rule_id="eq_v476_ep_leve_atta_dede",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("level 3"),
                EToken("attachment"),
                EToken("dedesignated"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
        rule_id="eq_v476_ep_blac_unwi_earn",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("black scholes"),
                EToken("unwinding"),
                EToken("earnout"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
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
    # --- v482 EXPAND: clean strong/mh=2 EQ rule (+1 TP / 0 FP) ---
    EFTSRule(
        rule_id="eq_v482_ep_put__exch_acce",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("put options"),
                EToken("exchangeable"),
                EToken("accelerated"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
    # --- v484 EXPAND: clean strong/mh=2 EQ rules (+3 TP / 0 FP) ---
    EFTSRule(
        rule_id="eq_v484_en_conv_rest_cash",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("conversion", "embedded", 6),
                EToken("restructured"),
                EToken("cashless"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
        rule_id="eq_v484_ep_stoc_anne_roun",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("stock options"),
                EToken("annex"),
                EToken("round"),
                EToken("hedging"),
                EToken("loan"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
        rule_id="eq_v484_en_warr_ceil_diff",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "shares", 5),
                EToken("ceiling"),
                EToken("differential"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
    # --- v486 EXPAND: clean strong/mh=2 EQ rules (+2 TP / 0 FP) ---
    EFTSRule(
        rule_id="eq_v486_en_warr_diff_brid",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("warrant", "exercise", 5),
                EToken("differential"),
                EToken("bridge"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
        rule_id="eq_v486_ep_shar_bask_amor",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("share option"),
                EToken("basket"),
                EToken("amortizable"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
        rule_id="eq_v494_ep_conv_amor_brok",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("convertible notes"),
                EToken("amortizable"),
                EToken("brokerage"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "equities",
                "share",
                "shares",
                "stock",
                "warrant",
                "warrants",
                "option",
                "options",
                "convertible",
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
        rule_id="eq_v498_ep_asr_floo_mont",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="accelerated share repurchase"),
                EToken("floors"),
                EToken("monthly"),
                EToken("{fy}"),
                EToken("hedges"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v500_ep_conv_repr_synt",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="conversion feature"),
                EToken("repriced"),
                EToken("synthetic"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v504_eq_ph_s_brid_canc",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="phantom stock"),
                EToken("bridge"),
                EToken("canceled"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v504_eq_tr_r_clif_synt",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="total return"),
                EToken("cliff"),
                EToken("synthetic"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v506_eq_cv_r_reva_thou",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="conversion rate"),
                EToken("revaluation"),
                EToken("thousand"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v508_eq_eq_p_amor_exti",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="equity price"),
                EToken("amortizing"),
                EToken("extinguishment"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v508_eq_eq_p_eitf_insu",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="equity price"),
                EToken("eitf"),
                EToken("insured"),
                EToken("{fy}"),
            ),
            or_series=("warrant", "warrants", "derivative", "derivatives"),
        ),
        neg=(),
        tier="strong",
        scope="doc",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v580_eq_opt_hdg_rst_fy",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity price"),
                EToken("option"),
                EToken("hedges"),
                EToken("reset"),
                EToken("{fy}"),
            ),
            or_series=("equity", "option", "options", "derivative", "derivatives"),
        ),
        neg=SHARED_NEG_01,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
