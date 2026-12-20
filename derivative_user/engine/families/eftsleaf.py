"""Stage A output: the flat EFTS leaf IR and its syntax validator.
A leaf is AND-joined legs (bare-token NEAR pairs, exact phrases,
single bare tokens) plus at most one flat OR series; the verified
grammar facts, phrase-lock, and the anchoring rule govern it."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePosixPath

# The priced NEAR widths: the fixture-mining parameter set,
# generator2.cooccurrence.WIDTHS (pinned by test).
PRICED_WIDTHS = (6, 8, 10, 15, 20, 35)

_BARE_TOKEN_RE = re.compile(r"[A-Za-z0-9]+")
_APOSTROPHES = ("'", "‘", "’")


class SyntaxFact(StrEnum):
    """The verified EFTS grammar facts a refusal can name."""

    NEAR_OPERAND_NOT_BARE_TOKEN = "near-operand-not-bare-token"
    NEAR_WIDTH_UNPRICED = "near-width-unpriced"
    NESTED_PARENTHESES = "nested-parentheses"
    PHRASE_APOSTROPHE = "phrase-apostrophe"
    PHRASE_NON_ASCII = "phrase-non-ascii"
    PHRASE_BRACE_PLACEHOLDER = "phrase-brace-placeholder"
    TOKEN_SPLIT_HYPHEN = "token-split-hyphen"
    TOKEN_SPLIT_SLASH = "token-split-slash"
    OR_SERIES_NOT_FLAT = "or-series-not-flat"
    EMPTY_LEAF = "empty-leaf"
    ANCHOR_MISSING = "anchor-missing"
    ANCHOR_YEAR_OPERAND = "anchor-year-operand"
    NONUSE_ROLE_REQUIRED = "nonuse-role-required"


class LeafRefusedError(ValueError):
    """A leaf violates a verified EFTS syntax fact. The refusal
    names the fact; the leaf is never silently weakened."""

    def __init__(self, fact: SyntaxFact, detail: str) -> None:
        self.fact = fact
        super().__init__(f"{fact.value}: {detail}")


class LockState(StrEnum):
    LOCKED = "locked"
    UNLOCKED = "unlocked"


class LockBasis(StrEnum):
    FILING_YEAR_IN_DATE_POSITION = "filing-year-in-date-position"
    PRESENT_USAGE_WORD = "present-usage-word"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class PhraseLock:
    """A leaf's phrase-lock state and, when locked, the lock's
    basis. A locked leaf is cascade-eligible; an unlocked leaf
    is a population leaf."""

    state: LockState
    basis: LockBasis = LockBasis.NONE

    def __post_init__(self) -> None:
        if self.state is LockState.LOCKED and self.basis is LockBasis.NONE:
            raise LeafRefusedError(
                SyntaxFact.EMPTY_LEAF,
                "a locked phrase-lock state names its basis (the "
                "filing's year in the date position, or a "
                "present-usage word)",
            )
        if self.state is LockState.UNLOCKED and self.basis is not LockBasis.NONE:
            raise LeafRefusedError(
                SyntaxFact.EMPTY_LEAF,
                "an unlocked leaf carries no lock basis; with a "
                "basis present it is locked, and without one it "
                "is a population leaf",
            )

    @property
    def cascade(self) -> bool:
        return self.state is LockState.LOCKED


@dataclass(frozen=True, slots=True)
class NearLeg:
    """A NEAR pair over two bare single tokens at a priced width.
    Operands are plain strings so an invalid form is representable
    — and refused by the validator, never re-expressed silently."""

    left: str
    right: str
    width: int


@dataclass(frozen=True, slots=True)
class PhraseLeg:
    text: str


@dataclass(frozen=True, slots=True)
class TokenLeg:
    token: str


Leg = NearLeg | PhraseLeg | TokenLeg


# --- The anchor vocabulary ---------------------------------------
# Closed data sets: the terms that make a leg an anchor leg —
# cores, instrument nouns, and each class's targeted terms.
DERIVATIVE_CORE_TERMS = frozenset(
    {"derivative", "derivatives", "hedge", "hedges", "hedged", "hedging"}
)
DERIVATIVE_INSTRUMENT_TERMS = frozenset(
    {
        "forward",
        "forwards",
        "future",
        "futures",
        "option",
        "options",
        "collar",
        "collars",
        "cap",
        "caps",
        "floor",
        "floors",
        "swaption",
        "swaptions",
        "fra",
        "fras",
    }
)
CLASS_ANCHOR_TERMS: dict[str, frozenset[str]] = {
    "IR": frozenset({"swap", "swaps", "interest rate"}),
    "FX": frozenset({"foreign currency", "foreign exchange", "currency"}),
    "CP": frozenset({"commodity", "commodities"}),
    "CR": frozenset(
        {"cds", "credit default swap", "credit default", "credit protection"}
    ),
    "EQ": frozenset({"warrant", "warrants"}),
}
_ANCHOR_TOKEN_TERMS = (
    DERIVATIVE_CORE_TERMS
    | DERIVATIVE_INSTRUMENT_TERMS
    | frozenset(
        term
        for terms in CLASS_ANCHOR_TERMS.values()
        for term in terms
        if " " not in term
    )
)
_ANCHOR_PHRASE_TERMS = frozenset(
    term for terms in CLASS_ANCHOR_TERMS.values() for term in terms if " " in term
)

# --- The loose-anchor refusal (owner ruling) ----------------------
# A NEAR leg anchors iff exactly one operand is an anchor token
# and the other a content operand; any other second is weak.
_FRAGMENT_VALUE_TOKENS = frozenset({"rate", "value", "fair", "amount"})
# Generic cores and class words (lane 14's loose-anchor census):
# an operand from this set is never the content side of a NEAR
# anchor — chaining two is the loose-anchor class itself.
_GENERIC_OPERANDS = frozenset(
    {
        "interest",
        "rates",
        "contract",
        "contracts",
        "agreement",
        "agreements",
        "credit",
        "equity",
        "crypto",
        "currencies",
    }
)
_YEAR_TOKEN_RE = re.compile(r"\d{4}")

# --- The B-zero polarity rule (lane 14's third form) ------------
# A NEAR leg pairing a zero/none operand with a value form is a
# non-use shape; it validates only under the nonuse role.
_ZERO_OPERANDS = frozenset({"0", "zero", "none", "nil", "not", "never"})
_VALUE_FORM_TOKENS = frozenset({"value", "values", "fv", "fair"})


def _near_anchor(leg: NearLeg) -> str | None:
    """The anchor token a NEAR leg anchors through, or None: an
    anchor token on one side, a content operand on the other."""
    left, right = leg.left.lower(), leg.right.lower()
    for anchor, other in ((left, right), (right, left)):
        if anchor not in _ANCHOR_TOKEN_TERMS:
            continue
        if (
            other in _ANCHOR_TOKEN_TERMS
            or other in _FRAGMENT_VALUE_TOKENS
            or other in _GENERIC_OPERANDS
            or _YEAR_TOKEN_RE.fullmatch(other)
        ):
            return None
        return anchor
    return None


def _leg_anchor(leg: Leg) -> str | None:
    """The anchor term a leg carries, or None: a NEAR leg anchors
    through _near_anchor; a phrase leg on any anchor token or
    phrase it carries; a token leg on its token."""
    if isinstance(leg, NearLeg):
        return _near_anchor(leg)
    if isinstance(leg, TokenLeg):
        token = leg.token.lower()
        return token if token in _ANCHOR_TOKEN_TERMS else None
    tokens = leg.text.lower().split()
    for phrase in sorted(_ANCHOR_PHRASE_TERMS, key=lambda p: -len(p.split())):
        words = phrase.split()
        for start in range(len(tokens) - len(words) + 1):
            if tokens[start : start + len(words)] == words:
                return phrase
    for token in tokens:
        if token in _ANCHOR_TOKEN_TERMS:
            return token
    return None


def leaf_anchor(leaf: EFTSLeafIR) -> str | None:
    """The anchor term the leaf carries — over its legs and its
    OR series terms — or None when no leg anchors."""
    for leg in leaf.legs:
        anchor = _leg_anchor(leg)
        if anchor is not None:
            return anchor
    for term in leaf.or_series:
        anchor = _leg_anchor(PhraseLeg(term) if " " in term else TokenLeg(term))
        if anchor is not None:
            return anchor
    return None


@dataclass(frozen=True, slots=True)
class EFTSLeafIR:
    """One flat leaf: AND-joined legs, at most one flat OR series,
    and its phrase-lock state. `role` is the harvest role —
    "evidence" by default; "nonuse" marks a non-use leaf."""

    legs: tuple[Leg, ...] = ()
    or_series: tuple[str, ...] = ()
    lock: PhraseLock = PhraseLock(LockState.UNLOCKED)
    role: str = "evidence"


def _check_phrase_text(text: str, where: str) -> None:
    if "(" in text or ")" in text:
        raise LeafRefusedError(
            SyntaxFact.NESTED_PARENTHESES,
            f"{where} {text!r} carries parentheses; parentheses "
            "parse as literal terms and no nesting exists",
        )
    if "{" in text or "}" in text:
        raise LeafRefusedError(
            SyntaxFact.PHRASE_BRACE_PLACEHOLDER,
            f"{where} {text!r} carries a brace placeholder; "
            "nothing expands a placeholder inside phrase text, "
            "so the brace form would ride as a literal token "
            "no document contains and the phrase would fail "
            "silently — refused, never carried literal",
        )
    if any(mark in text for mark in _APOSTROPHES):
        raise LeafRefusedError(
            SyntaxFact.PHRASE_APOSTROPHE,
            f"{where} {text!r} carries an apostrophe; apostrophes break phrase matches",
        )
    if not text.isascii():
        raise LeafRefusedError(
            SyntaxFact.PHRASE_NON_ASCII,
            f"{where} {text!r} carries non-ASCII characters; "
            "non-ASCII breaks phrase matches",
        )


def _check_bare_token(token: str, where: str) -> None:
    if _BARE_TOKEN_RE.fullmatch(token):
        return
    if "-" in token:
        raise LeafRefusedError(
            SyntaxFact.TOKEN_SPLIT_HYPHEN,
            f"{where} {token!r} carries a hyphen; hyphens split "
            "tokens, so it is not one bare token",
        )
    if PurePosixPath(token).name != token:
        raise LeafRefusedError(
            SyntaxFact.TOKEN_SPLIT_SLASH,
            f"{where} {token!r} carries a slash; slashes split "
            "tokens, so it is not one bare token",
        )
    if "(" in token or ")" in token:
        raise LeafRefusedError(
            SyntaxFact.NESTED_PARENTHESES,
            f"{where} {token!r} carries parentheses; an OR group "
            "or nested form cannot stand inside a flat leaf leg",
        )
    raise LeafRefusedError(
        SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
        f"{where} {token!r} is not a bare single token",
    )


def validate_leaf(
    leaf: EFTSLeafIR, *, width_basis: dict[int, str] | None = None
) -> None:
    """Refuse a leaf that violates a verified syntax fact, naming
    the fact; a width neither priced nor based in `width_basis`
    is refused, as is a valid leaf no leg anchors."""
    if not leaf.legs and not leaf.or_series:
        raise LeafRefusedError(
            SyntaxFact.EMPTY_LEAF, "a leaf carries at least one leg or OR term"
        )
    for leg in leaf.legs:
        if isinstance(leg, NearLeg):
            for side, operand in (("left", leg.left), ("right", leg.right)):
                if not _BARE_TOKEN_RE.fullmatch(operand):
                    raise LeafRefusedError(
                        SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
                        f"NEAR {side} operand {operand!r} is not a "
                        "bare single token; a quoted phrase, an OR "
                        "group, or a hyphen/slash-split string in "
                        "an operand returns zero on the API by "
                        "mechanism, so the NEAR is refused, never "
                        "degraded to AND",
                    )
            if leg.width not in PRICED_WIDTHS and not (
                width_basis and width_basis.get(leg.width)
            ):
                raise LeafRefusedError(
                    SyntaxFact.NEAR_WIDTH_UNPRICED,
                    f"NEAR width {leg.width} is outside the priced "
                    f"set {PRICED_WIDTHS} and names no mining basis",
                )
        elif isinstance(leg, PhraseLeg):
            _check_phrase_text(leg.text, "phrase leg")
        elif isinstance(leg, TokenLeg):
            _check_bare_token(leg.token, "token leg")
    for term in leaf.or_series:
        if not term.strip() or term != term.strip():
            raise LeafRefusedError(
                SyntaxFact.OR_SERIES_NOT_FLAT,
                f"OR series term {term!r} is not a flat series member",
            )
        if " " in term:
            _check_phrase_text(term, "OR series phrase")
        else:
            _check_bare_token(term, "OR series term")
    for leg in leaf.legs:
        if isinstance(leg, NearLeg) and (
            _YEAR_TOKEN_RE.fullmatch(leg.left) or _YEAR_TOKEN_RE.fullmatch(leg.right)
        ):
            raise LeafRefusedError(
                SyntaxFact.ANCHOR_YEAR_OPERAND,
                "a NEAR operand is a bare year token: a year "
                "proximity leg detects nothing about a position "
                "or a state, so the leaf refuses at authoring "
                "time whatever its other legs carry",
            )
    if leaf.role != "nonuse":
        for leg in leaf.legs:
            if isinstance(leg, NearLeg):
                operands = {leg.left.lower(), leg.right.lower()}
                if operands & _ZERO_OPERANDS and operands & _VALUE_FORM_TOKENS:
                    raise LeafRefusedError(
                        SyntaxFact.NONUSE_ROLE_REQUIRED,
                        "a NEAR leg pairs a zero/none operand with "
                        "a value form: that is a non-use "
                        "statement's shape (a stated zero fair "
                        "value), and it validates only on a leaf "
                        "carrying the nonuse role; under the "
                        "evidence role it harvests ACTIVE cells",
                    )
    if leaf_anchor(leaf) is None:
        raise LeafRefusedError(
            SyntaxFact.ANCHOR_MISSING,
            "no leg carries an anchor: a derivative/hedging core "
            "term, a derivative instrument term, or a targeted "
            "risk-class term (IR/FX/CP/CR/EQ); a leaf of "
            "stance/negation/context legs only — a bare negation "
            "form, a modal leg, a year anchor alone — harvests "
            "the whole corpus on subjects that are not "
            "derivatives, so it does not fire; a NEAR chain of "
            "generic cores, or of a class token against a "
            "fragment/value/year operand, is a loose anchor and "
            "carries no anchor either",
        )
