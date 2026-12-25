"""General and modern equity options, futures, index, and misc derivative rules."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    EPhrase,
    EToken,
)

RULES = [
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
        era_max=None,
        min_hits=2,
    ),
]
