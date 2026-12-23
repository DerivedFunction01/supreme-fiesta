"""General, modern, and weather commodity-price derivative rules."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cp_v496_ep_gas__matr_indu",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="natural gas"),
                EToken("matrix"),
                EToken("inducement"),
                EToken("{fy}"),
            ),
            or_series=(
                "commodity",
                "swap",
                "swaps",
                "forward",
                "futures",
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
        rule_id="cp_v504_cp_fwd__appr_semi",
        risk_class="cp",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="forward purchase"),
                EToken("appraised"),
                EToken("semi"),
                EToken("{fy}"),
            ),
            or_series=(
                "commodity",
                "swap",
                "swaps",
                "forward",
                "futures",
                "derivative",
                "derivatives",
            ),
        ),
        neg=(),
        tier="strong",
        era_max=None,
        min_hits=2,
    ),
]
