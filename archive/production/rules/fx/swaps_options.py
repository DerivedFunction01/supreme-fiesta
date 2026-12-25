"""Foreign-exchange swap, cross-currency, option, collar, and futures rules."""

from production.rules.common import (
    SHARED_NEG_01,
    EFTSQuery,
    EFTSRule,
    EPhrase,
)

RULES = [
    EFTSRule(
        rule_id="fx_v615_rmbs_aud_curr_swap",
        risk_class="fx",
        pos=EFTSQuery(
            legs=(
                EPhrase("currency swap"),
                EPhrase("australian dollars"),
                EPhrase("discharged from such"),
            ),
            or_series=(
                "currency swap",
                "australian dollars",
                "discharged",
                "trust",
                "exchange",
                "dollars",
            ),
        ),
        neg=SHARED_NEG_01,
        tier="strong",
        era_max=None,
        min_hits=1,
    ),
]
