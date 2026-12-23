"""Equity forwards, prepaid forwards, ASR, swaps, collars, and call spreads."""

from production.rules.common import (
    SHARED_NEG_01,
    SHARED_NEG_06,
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
        rule_id="eq_v198_open_fwd_fair_fut",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("open forward"),
                ENear("fair", "futures", 8, ordered=True),
                EToken("{fy}"),
                EToken("recorded"),
                EToken("outstanding"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("open forward exchange"),)),
            EFTSQuery(legs=(EPhrase("open forward currency"),)),
            EFTSQuery(legs=(EPhrase("normal and recurring"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v112_liab_repurch_notes",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("liabilities", "repurchase", 6),
                ENear("shares", "notes", 6),
                EToken("derivative"),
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
            EFTSQuery(legs=(EPhrase("no equity derivatives"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v180_01_equity_swaps_forwards_c2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("equity swaps"), EToken("forwards"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_equity_swaps_hedge_n8",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("equity swaps"),
                ENear("swaps", "hedge", 6),
                EToken("{fy}"),
                EToken("pricing"),
            )
        ),
        neg=(EFTSQuery(legs=(EPhrase("as other expense"),)),),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_g_trs_defc",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return swap"),
                EPhrase("deferred compensation"),
                EToken("{fy}"),
                EToken("hedges"),
            )
        ),
        neg=SHARED_NEG_10,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_z_equi_swap_sfas133",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("equity", "swaps", 6), ENear("sfas", "133", 2), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v59_trss_mc",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("total return swaps"), EPhrase("monte carlo"), EToken("{fy}"))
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
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v60p_eq_swaps_reprice_exercised_nb",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "swaps", 6),
                EToken("repricing"),
                EToken("exercised"),
                EToken("{fy}"),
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
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v66_total_ret_eq_swap_fy_c2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("return", "swap", 2),
                EPhrase("total return"),
                EToken("equity"),
                EToken("{fy}"),
                EToken("hedges"),
            )
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("no embedded derivatives"),)),
            EFTSQuery(legs=(EPhrase("no embedded derivative"),)),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
            EFTSQuery(legs=(EPhrase("not considered derivatives"),)),
            EFTSQuery(legs=(EPhrase("not derivative instruments"),)),
            EFTSQuery(
                legs=(ENear("classified", "equity", 4), EPhrase("stockholders equity"))
            ),
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(ENear("warrants", "indexed", 8), ENear("own", "stock", 3))),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrants"))),
            EFTSQuery(legs=(EPhrase("classified as equity"), EToken("warrant"))),
            EFTSQuery(legs=(ENear("not", "derivative", 3), EToken("warrants"))),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v86_asr_deriv_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("accelerated", "share", 2),
                ENear("share", "repurchase", 2),
                EToken("derivative"),
                ENear("repurchase", "{fy}", 8),
                EToken("expense"),
                EToken("table"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("repurchase", "matured", 4), ENear("repurchase", "{fy}", 8))
            ),
            EFTSQuery(legs=(EPhrase("incorporated by reference"),)),
            EFTSQuery(legs=(ENear("notes", "converted", 5),)),
        ),
        tier="tier3",
        scope="sent_pos",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v87_fwd_stk_purch_ctr_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("forward stock purchase"), EToken("contract"), EToken("{fy}"))
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v87_trs_pl_hedg_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("economic", "hedge", 2),
                EPhrase("total return swaps"),
                EToken("{fy}"),
                EToken("ineffective"),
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
        rule_id="eq_v126_prep_fwd_ctr_fy",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("prepaid forward contracts"),
                EToken("derivatives"),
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
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v132_deriv_used_fwd_fut",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("derivative used"),
                ENear("forwards", "futures", 6),
                EToken("{fy}"),
                EToken("designation"),
            )
        ),
        neg=(
            EFTSQuery(
                legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
            ),
            EFTSQuery(legs=(EPhrase("no freestanding derivatives"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v200_prepaid_fwd_mh2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("prepaid forward"), EToken("{fy}"), EToken("notional")),
            or_series=(
                "fair value",
                "notional",
                "shares",
                "common stock",
                "derivative",
                "collar",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("repurchase"),)),
            EFTSQuery(legs=(EToken("terminated"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v212_prepaid_fwd_ord",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("prepaid", "forward", 3, ordered=True),
                EPhrase("fair value"),
                EToken("{fy}"),
            ),
            or_series=("contract", "contracts", "notional", "equity"),
        ),
        neg=SHARED_NEG_11,
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v234_swap_notional_ord",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "swap", 2, ordered=True),
                EToken("notional"),
                EToken("{fy}"),
                EToken("long"),
                EToken("exchange"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "equity", 3), EToken("swaps"))),
            EFTSQuery(legs=(ENear("was", "liquidated", 3),), or_series=()),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v300_eq_swaps_fv_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("fair", "value", 2), EPhrase("equity swaps"), EToken("{fy}")),
            or_series=(
                "swap",
                "swaps",
                "derivative",
                "derivatives",
                "fair",
                "value",
                "notional",
                "settlement",
            ),
        ),
        neg=SHARED_NEG_06,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v306_eq_collar_settled_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(EPhrase("equity collar"), EToken("settled"), EToken("{fy}")),
            or_series=(
                "equity",
                "collar",
                "settled",
                "settlement",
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
        rule_id="eq_v306_eq_swap_carry_v_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("carrying", "value", 2),
                EPhrase("equity swap"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "swap",
                "carrying",
                "value",
                "derivative",
                "fair",
                "notional",
                "contract",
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
        rule_id="eq_v317_nr_var_fwd_ex_date_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("variable", "forward", 5),
                EPhrase("expiration date"),
                EToken("{fy}"),
            ),
            or_series=(
                "variable",
                "forward",
                "expiration",
                "date",
                "equity",
                "derivative",
                "share",
                "contract",
            ),
        ),
        neg=(SHARED_NEG_01 + (EFTSQuery(legs=(ENear("not", "derivatives", 3),)),)),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v318_nr_call_opt_sh_fwd_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("call", "shares", 6),
                EPhrase("forward contract"),
                EToken("{fy}"),
            ),
            or_series=(
                "call",
                "shares",
                "forward",
                "contract",
                "equity",
                "derivative",
                "option",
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
        rule_id="eq_v318_nr_repurch_fwd_net_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("repurchase", "forward", 6),
                EPhrase("net share"),
                EToken("{fy}"),
            ),
            or_series=(
                "repurchase",
                "forward",
                "net",
                "share",
                "equity",
                "derivative",
                "settlement",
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
        rule_id="eq_v319_nr_eq_swaps_fas133_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(ENear("equity", "swaps", 8), EPhrase("fas 133"), EToken("{fy}")),
            or_series=(
                "equity",
                "swaps",
                "fas",
                "derivative",
                "fair",
                "value",
                "hedge",
                "contract",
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
        rule_id="eq_v324_asr_tx_fv_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("asr", "transaction", 4),
                EPhrase("share repurchase"),
                EToken("{fy}"),
            ),
            or_series=(
                "asr",
                "forward",
                "settlement",
                "collar",
                "shares",
                "counterparty",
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
    EFTSRule(
        rule_id="eq_v335_liab_repurch_notes_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("liabilities", "repurchase", 6),
                ENear("shares", "notes", 6),
                EPhrase("repurchase"),
                EToken("derivative"),
                EToken("{fy}"),
            ),
            or_series=("derivative", "shares", "notes", "liabilities"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(EToken("expired"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v338_trss_mc_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase("total return swaps"),
                EPhrase("monte carlo"),
                EToken("{fy}"),
                EToken("aoci"),
            ),
            or_series=("swap", "swaps", "equity", "derivative"),
        ),
        neg=(EFTSQuery(legs=(EPhrase("no equity derivatives"),)),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v344 additions ---
    EFTSRule(
        rule_id="eq_v344_emb_capped_call",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="embedded derivative"),
                EPhrase(text="capped call"),
                EToken(token="{fy}"),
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
        min_hits=3,
    ),
    EFTSRule(
        rule_id="eq_v344_binom_capped_call",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken(token="binomial"),
                EPhrase(text="capped call"),
                EToken(token="{fy}"),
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
        neg=(
            EFTSQuery(
                legs=(ENear(left="not", right="derivatives", width=3),), or_series=()
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v344_bif_share_rep",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken(token="bifurcated"),
                EPhrase(text="share repurchase"),
                EToken(token="{fy}"),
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
        neg=(
            EFTSQuery(
                legs=(ENear(left="not", right="derivative", width=3),), or_series=()
            ),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v347 addition ---
    EFTSRule(
        rule_id="eq_v347_init_fv_emb_deriv",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="initial fair"),
                EPhrase(text="embedded derivative"),
                EToken(token="{fy}"),
                EToken("values"),
                EToken("designation"),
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
        neg=(EFTSQuery(legs=(EPhrase(text="classified as equity"),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v348 addition ---
    EFTSRule(
        rule_id="eq_v348_exch_agr_opt_liab",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="exchange agreement"),
                EPhrase(text="option liability"),
                EToken(token="{fy}"),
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
    # --- v351 addition (width 7-8 ENear + {fy_m1} pin) ---
    EFTSRule(
        rule_id="eq_v351_gain_ch_eq_sw_w8",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("gain", "change", 8, ordered=False),
                ENear("equity", "swap", 7, ordered=False),
                EToken(token="{fy_m1}"),
                EToken("million"),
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
        neg=(EFTSQuery(legs=(ENear("not", "derivatives", 3),), or_series=()),),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v568_call_spread_amor_term",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="call spread"),
                EToken("amortized"),
                EToken("terminated"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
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
        rule_id="eq_v571_accelerate_bino_scho",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="accelerated share"),
                EToken("binomial"),
                EToken("scholes"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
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
        rule_id="eq_v573_conversi_uno_lat_mon",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="conversion feature"),
                EToken("unobservable"),
                EToken("lattice"),
                EToken("monte"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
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
    # --- v612 EXPAND (vocab-skew FN-vs-TN analysis, n=10,045; +5/+0 ZERO-FP, DEV +2/+0, OOS +3/+0) ---
    EFTSRule(
        rule_id="eq_v612_dax_fut_fv",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("dax"),
                EToken("futures"),
                EPhrase(text="fair value"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
                "derivative",
                "derivatives",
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
        rule_id="eq_v612_eqidx_fut_nfa_not",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="equity index"),
                EToken("futures"),
                EToken("nfa"),
                EPhrase(text="notional amount"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
                "derivative",
                "derivatives",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
    # --- v614 EXPAND (vocab-skew FN-vs-TN analysis, n=10,045; +2/+0 ZERO-FP, DEV +1/+0, OOS +1/+0) ---
    EFTSRule(
        rule_id="eq_v614_stoxx_fut_fv",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("stoxx"),
                EToken("futures"),
                EPhrase(text="fair value"),
                EToken("{fy}"),
            ),
            or_series=(
                "equity",
                "warrant",
                "warrants",
                "stock",
                "share",
                "option",
                "forward",
                "derivative",
                "derivatives",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=None,
        min_hits=2,
    ),
]
