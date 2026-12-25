"""Interest-rate swaps, basis swaps, and cross-currency swap rules."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    EPhrase,
    EToken,
)

RULES = [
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
        era_max=None,
        min_hits=2,
    ),
]
