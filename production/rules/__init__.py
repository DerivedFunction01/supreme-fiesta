"""Modular EFTS pure rule definitions organized by risk class, instrument family, and era."""

from production.rules.common import (
    LONG_PHRASE_EXCEPTIONS,
    EFTSQuery,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
)
from production.rules.cp import CP_RULES
from production.rules.cr import CR_RULES
from production.rules.eq import EQ_RULES
from production.rules.fx import FX_RULES
from production.rules.ir import IR_RULES

RULES_BY_CLASS = {
    "ir": IR_RULES,
    "fx": FX_RULES,
    "cp": CP_RULES,
    "cr": CR_RULES,
    "eq": EQ_RULES,
}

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
