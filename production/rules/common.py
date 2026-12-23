"""Shared types, guard constants, and metadata for modular EFTS rules."""

from production.efts_pure_scorer import EFTSQuery, EFTSRule, ENear, EPhrase, EToken

__all__ = [
    "EFTSRule",
    "EFTSQuery",
    "EToken",
    "EPhrase",
    "ENear",
    "LONG_PHRASE_EXCEPTIONS",
    "SHARED_NEG_01",
    "SHARED_NEG_02",
    "SHARED_NEG_03",
    "SHARED_NEG_04",
    "SHARED_NEG_05",
    "SHARED_NEG_06",
    "SHARED_NEG_07",
    "SHARED_NEG_08",
    "SHARED_NEG_09",
    "SHARED_NEG_10",
    "SHARED_NEG_11",
    "SHARED_NEG_12",
]

# Shared negative-guard tuples reused across 5+ rules
# Used in 26 rules
SHARED_NEG_01 = (EFTSQuery(legs=(EPhrase("no derivatives"),)),)

# Used in 23 rules
SHARED_NEG_02 = (
    EFTSQuery(legs=(ENear("no", "outstanding", 3),)),
    EFTSQuery(legs=(ENear("none", "outstanding", 4),)),
    EFTSQuery(legs=(ENear("no", "derivatives", 3),)),
    EFTSQuery(legs=(ENear("contracts", "expired", 6),)),
    EFTSQuery(legs=(ENear("contracts", "settled", 6),)),
    EFTSQuery(legs=(ENear("contracts", "terminated", 6),)),
    EFTSQuery(legs=(ENear("contracts", "matured", 6),)),
    EFTSQuery(legs=(ENear("swaps", "expired", 6),)),
    EFTSQuery(legs=(ENear("swaps", "settled", 6),)),
    EFTSQuery(legs=(ENear("swaps", "terminated", 6),)),
    EFTSQuery(legs=(ENear("swaps", "matured", 6),)),
    EFTSQuery(legs=(ENear("futures", "expired", 6),)),
    EFTSQuery(legs=(ENear("futures", "settled", 6),)),
    EFTSQuery(legs=(ENear("futures", "terminated", 6),)),
    EFTSQuery(legs=(ENear("futures", "matured", 6),)),
)

# Used in 22 rules
SHARED_NEG_03 = (
    EFTSQuery(legs=(EPhrase("no derivatives"),)),
    EFTSQuery(legs=(EPhrase("not a derivative"),)),
)

# Used in 18 rules
SHARED_NEG_04 = (
    EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
    EFTSQuery(legs=(ENear("no", "commodity", 3), ENear("commodity", "derivatives", 2))),
    EFTSQuery(legs=(ENear("not", "hedge", 5), EToken("commodity"))),
)

# Used in 11 rules
SHARED_NEG_05 = (EFTSQuery(legs=(ENear("settled", "swap", 6),)),)

# Used in 10 rules
SHARED_NEG_06 = (
    EFTSQuery(legs=(EPhrase("no derivatives"),)),
    EFTSQuery(legs=(EPhrase("no warrants outstanding"),)),
)

# Used in 8 rules
SHARED_NEG_07 = (
    EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
    EFTSQuery(legs=(ENear("no", "commodity", 3), ENear("commodity", "derivatives", 2))),
)

# Used in 8 rules
SHARED_NEG_08 = (
    EFTSQuery(legs=(ENear("no", "equity", 3), ENear("equity", "derivatives", 2))),
)

# Used in 6 rules
SHARED_NEG_09 = (
    EFTSQuery(legs=(ENear("did", "hold", 4), EToken("not"))),
    EFTSQuery(legs=(ENear("did", "enter", 4), EToken("not"))),
    EFTSQuery(legs=(ENear("no", "commodity", 3), EToken("derivatives"))),
    EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
)

# Used in 5 rules
SHARED_NEG_10 = (EFTSQuery(legs=(EPhrase("no derivative instruments"),)),)

# Used in 5 rules
SHARED_NEG_11 = (
    EFTSQuery(legs=(EToken("terminated"),)),
    EFTSQuery(legs=(EToken("settled"),)),
    EFTSQuery(legs=(EToken("expired"),)),
)

# Used in 5 rules
SHARED_NEG_12 = (
    EFTSQuery(legs=(EToken("cftc"),)),
    EFTSQuery(legs=(EPhrase("normal purchases"), EPhrase("normal sales"))),
)

LONG_PHRASE_EXCEPTIONS = {
    ("eq_v237_warr_liab_fv_mark_ord", "warrants classified as equity"): {
        "firm_overfit_check": "PASS (generic US GAAP ASC 815 / EITF 00-19 equity-classification boilerplate, 0 firm-specific terms)",
        "non_cartesian_proof": "PASS (single contiguous 4-word accounting exclusion phrase)",
        "explicit_reason": "Excludes non-derivative equity-classified warrants from EQ derivative-liability rule eq_v237_warr_liab_fv_mark_ord",
    },
    ("eq_v237_warr_liab_fv_mark_ord", "classified in stockholders equity"): {
        "firm_overfit_check": "PASS (generic US GAAP ASC 815 balance-sheet classification boilerplate, 0 firm-specific terms)",
        "non_cartesian_proof": "PASS (single contiguous 4-word accounting exclusion phrase)",
        "explicit_reason": "Excludes equity-classified warrants in stockholders equity from EQ derivative-liability rule eq_v237_warr_liab_fv_mark_ord",
    },
    ("ir_v555_treasury_lock_cpty_notl_m2", "did not have any"): {
        "firm_overfit_check": "PASS (generic negative-attestation boilerplate, 0 firm-specific terms)",
        "non_cartesian_proof": "PASS (single contiguous 4-word negative-attestation exclusion phrase)",
        "explicit_reason": "Excludes no-derivative negative attestations from IR treasury-lock rule ir_v555_treasury_lock_cpty_notl_m2",
    },
    ("ir_v555_ir_futures_desig_hedge_m2", "did not have any"): {
        "firm_overfit_check": "PASS (generic negative-attestation boilerplate, 0 firm-specific terms)",
        "non_cartesian_proof": "PASS (single contiguous 4-word negative-attestation exclusion phrase)",
        "explicit_reason": "Excludes no-derivative negative attestations from IR futures rule ir_v555_ir_futures_desig_hedge_m2",
    },
}
