"""Re-export surface for modular EFTS pure rules.

All active rule definitions now live under ``production/rules/`` partitioned
by risk class, instrument family, and era. Dead pruned definitions from the
pre-v342 monolith have been removed (see ``MODULARIZATION_MAP.md``).
"""

from production.rules import (
    CP_RULES,
    CR_RULES,
    EQ_RULES,
    FX_RULES,
    IR_RULES,
    LONG_PHRASE_EXCEPTIONS,
    RULES_BY_CLASS,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)

__all__ = [
    "EFTSRule",
    "EFTSQuery",
    "EToken",
    "EPhrase",
    "ENear",
    "LONG_PHRASE_EXCEPTIONS",
    "IR_RULES",
    "FX_RULES",
    "CP_RULES",
    "CR_RULES",
    "EQ_RULES",
    "RULES_BY_CLASS",
]
