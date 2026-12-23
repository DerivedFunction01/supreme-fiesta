"""Era-bounded pre-2009 equity derivative rules (era_max <= 2008)."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="eq_v52_put_opt_cla_war_pre04",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("put", "option", 3),
                EToken("classified"),
                EToken("warrants"),
                EToken("{fy}"),
                EToken("derivative"),
                EToken("hedges"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(ENear("not", "derivative", 3),)),
            EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
            EFTSQuery(legs=(EPhrase("classified as equity"),)),
            EFTSQuery(legs=(EPhrase("equity classification"),)),
            EFTSQuery(legs=(EToken("antidilutive"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v60_put_opt_unr_warrs_p04",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("put", "option", 4),
                EToken("unrealized"),
                EToken("warrants"),
                EToken("{fy}"),
                EToken("fair"),
                EToken(token="hedging"),
                EToken(token="accumulated"),
                EToken("values"),
                EToken("warrant"),
            )
        ),
        neg=(
            (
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
                EFTSQuery(legs=(EPhrase("unvested options outstanding"),)),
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
                EFTSQuery(legs=(EToken(token="eliminated"),), or_series=()),
            )
            + (EFTSQuery(legs=(EPhrase("does not hold"),)),)
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_stk_fut_contracts_pre04_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("stock", "futures", 3),
                EToken("contracts"),
                EToken("{fy}"),
                EToken("asset"),
                EToken("notional"),
                EToken("terminate"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_stk_fut_agreements_pre04_m2",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("stock", "futures", 3),
                EToken("agreements"),
                EToken("{fy}"),
                EToken("values"),
                EToken("notional"),
                EToken("designation"),
            )
        ),
        neg=(),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v155_sh_opt_not_pre00",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("shares", "option", 8),
                ENear("option", "notional", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "swap",
                "derivative",
                "forward",
                "conversion",
            ),
        ),
        neg=(
            EFTSQuery(legs=(ENear("employee", "stock", 3),)),
            EFTSQuery(legs=(EToken("terminated"),)),
            EFTSQuery(legs=(ENear("stock", "based", 2), EToken("compensation"))),
            EFTSQuery(legs=(EPhrase("treasury stock"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v156_purch_ex_pre00",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("equity", "purchase", 8),
                ENear("equity", "exercise", 8),
                EToken("{fy}"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "swap",
                "derivative",
                "forward",
                "conversion",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EPhrase("treasury stock"),)),
            EFTSQuery(legs=(ENear("no", "outstanding", 4),)),
            EFTSQuery(legs=(EToken("expired"),)),
            EFTSQuery(legs=(EToken("vests"),)),
        ),
        tier="standard",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v183_ex_warr_held_fyp1_pre08",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("exercise", "warrants", 8),
                ENear("held", "warrants", 8),
                EToken("{fy_p1}"),
            ),
            or_series=(
                "warrant",
                "warrants",
                "swap",
                "derivative",
                "forward",
                "conversion",
            ),
        ),
        neg=(
            EFTSQuery(legs=(EToken("officers"),)),
            EFTSQuery(legs=(EToken("financing"),)),
        ),
        tier="tier1",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2008,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v239_cftc_stock_indices_opt_pre00",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("cftc"),
                ENear("stock", "indices", 2),
                EToken("options"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "futures", 3), EToken("contracts"))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=1,
    ),
    EFTSRule(
        rule_id="eq_v240_cftc_stock_index_opt_pre00",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                EToken("cftc"),
                ENear("stock", "index", 2),
                EToken("options"),
                EToken("{fy}"),
            )
        ),
        neg=(
            EFTSQuery(legs=(ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery(legs=(ENear("no", "futures", 3), EToken("contracts"))),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2000,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="eq_v334_put_opt_war_pre04_cmp",
        risk_class="eq",
        pos=EFTSQuery(
            legs=(
                ENear("put", "option", 3),
                EToken("classified"),
                EToken("warrants"),
                EToken("{fy}"),
                EPhrase("put option"),
                EToken("notional"),
                EToken("hedges"),
            ),
            or_series=("warrants", "classified", "option", "derivative", "equity"),
        ),
        neg=(
            EFTSQuery(legs=(ENear("not", "derivatives", 3),)),
            EFTSQuery(legs=(EToken("expired"),)),
        ),
        tier="strong",
        scope="sent_fy2",
        sent_neg=(),
        era_max=2004,
        min_hits=3,
    ),
]
