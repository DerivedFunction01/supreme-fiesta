"""Guarantee, risk-participation, protection, and general credit derivative rules."""

from production.rules.common import (
    EFTSQuery,
    EFTSRule,
    EPhrase,
    EToken,
)

RULES = [
    EFTSRule(
        rule_id="cr_v496_ep_trs_earn_mont",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="total return swap"),
                EToken("earnout"),
                EToken("monte"),
                EToken("{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "derivatives", "cds"),
        ),
        neg=(),
        tier="strong",
        era_max=None,
        min_hits=2,
    ),
    EFTSRule(
        rule_id="cr_v500_ep_der__nova_call",
        risk_class="cr",
        pos=EFTSQuery(
            legs=(
                EPhrase(text="derivative contract"),
                EToken("novation"),
                EToken("callable"),
                EToken("{fy}"),
            ),
            or_series=("credit", "swap", "swaps", "derivative", "derivatives", "cds"),
        ),
        neg=(),
        tier="strong",
        era_max=None,
        min_hits=2,
    ),
]
