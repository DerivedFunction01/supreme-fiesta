"""Stage A output: the flat EFTS leaf IR and its syntax validator.

An EFTSLeafIR is the most a single flat EFTS query can carry:
legs joined by AND at the top level, where a leg is a bare-token
NEAR pair, an exact phrase, or a single bare token — plus at most
one flat OR series of alternative forms. Nothing nests: the
verified grammar facts below are the whole shape.

The facts are the harvest record's (`harvest/NEAR-COUNTS-REPORT.md`),
verified against the live API, no exceptions in either direction:

- NEAR takes exactly two bare single-token operands. A quoted
  phrase in either operand returns zero on the API by mechanism:
  of the battery's 181 NEAR leaves, the 63 with both operands
  bare counted nonzero and the 118 carrying a quoted phrase in an
  operand counted exactly zero. Those 118 stand unmeasured, not
  zero — a leaf this validator refuses is refused, never weakened:
  a NEAR that cannot be expressed as bare tokens does not become
  AND (the hitcache provenance rule, carried here).
- No nested parentheses: parentheses parse as literal terms.
- Multi-word phrases join at top level only, with AND or one flat
  OR series.
- Smart/straight apostrophes and non-ASCII characters break
  phrase matches.
- Hyphens and slashes split tokens, so a hyphenated or slashed
  string is not one bare token.
- NEAR widths are the priced set (6/8/10/15/20/35 — the
  generator's NEAR_WIDTHS, the fixture-mining parameter); a width
  outside the set is admitted only with a named mining basis.

Phrase-lock rides every leaf (PHRASE-LOCK): a zero-distance
construction lowers to an exact phrase leaf first, NEAR only as
the fallback for the interrupted construction; and a phrase
without its present-usage lock — the filing's own year in the
assertion's date position, or a present-usage word — is a
population leaf, never a cascade leaf. The leaf records which,
and a locked state without its basis named does not construct.

Anchoring is a compile-time validity rule beside the syntax
facts (owner ruling, 2026-12-06): every emitted leaf must carry
at least one anchor leg — a leg carrying a derivative/hedging
core term, a derivative instrument term, or a targeted
risk-class term (the closed data sets below, the battery and
harvest record's anchor vocabulary). A stance, negation, or
context leg is evidence about derivatives only through its
anchor: a leaf whose legs are all stance/negation/context legs
("do not enter into" with no anchor leg) harvests every negation
in the corpus, most of it about other subjects entirely, so it
is refused with the missing anchor named. One anchor leg
carries the leaf; its other legs ride.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

# The priced NEAR widths: the fixture-mining parameter set,
# generator2.contracts.NEAR_WIDTHS (pinned by test).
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
    """A NEAR pair over two bare single tokens at a priced
    width. Operands are plain strings so an invalid form (a
    multi-token phrase, an OR group) is representable — and is
    refused by the validator, never re-expressed silently."""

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
# Closed data sets: the terms that make a leg an anchor leg. The
# derivative/hedging cores and the derivative instrument nouns
# are single tokens; the class sets carry each class's targeted
# terms as the battery's leaves use them, tokens and phrases
# (a phrase matches as a contiguous token run inside a phrase
# leg). Class attribution is not this rule's office — a generic
# instrument leg anchors the leaf as derivative evidence, and
# the algebra intersects with a class's context set to count it
# toward that class.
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

# --- The loose-anchor refusal (owner ruling, restated 2026-12-06) --
# A NEAR leg anchors iff exactly one operand is an anchor token
# and the other is a content operand. The second operand is weak
# — never content — when it is itself an anchor token (two
# generic cores chained), a fragment/value token (rate, value,
# fair, amount: a magnitude or a piece of a phrase, never an
# instrument or a state), or a bare year token. So the banned
# shapes die by form: a year token as anchor leg; interest/rate
# NEAR value or fair; swap NEAR rate; swap chained to another
# derivative core. A phrase leg is prose-bearing and anchors as
# before — the ban is on the chain, not the compound. Notional
# is not a fragment/value token: it is derivative-specific
# content (the owner's carve-back), so an anchor token against
# notional anchors — NEAR(swap, notional) is a priced pair's
# leg — while notional itself is no anchor term.
_FRAGMENT_VALUE_TOKENS = frozenset({"rate", "value", "fair", "amount"})
# Generic cores and class words (lane 14's loose-anchor census,
# 2026-12-06): an operand from this set is never the content side
# of a NEAR anchor — a chain of two such operands, or of an anchor
# token against one, is the loose-anchor class itself.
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
# non-use statement's shape — the gen.zero family: a stated zero
# fair value is a non-use marker (the register's stated-zero
# rule in its priced leaf form). It validates only on a leaf
# carrying the nonuse role; under the default evidence role the
# shape refuses, because as evidence it harvests ACTIVE cells
# (its census prices inside ACTIVE filings run .307–.463).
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
    """The anchor term a leg carries, or None. A NEAR leg anchors
    through _near_anchor; a phrase leg anchors on any anchor token
    it carries or any anchor phrase appearing as a contiguous
    token run; a token leg anchors on its token."""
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
    """One flat leaf: AND-joined legs at the top level, at most
    one flat OR series of alternative bare tokens or phrases,
    and its phrase-lock state. `role` is the leaf's harvest
    role: "evidence" by default; "nonuse" marks a leaf whose
    office is a non-use statement — the B-zero shapes validate
    only under it."""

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
    if "/" in token:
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
    the fact. `width_basis` maps an unpriced width to the mining
    record that prices it; a width neither priced nor based is
    refused. A syntactically valid leaf is then refused on the
    anchoring rule when no leg anchors. Returns None on a valid,
    anchored leaf.
    """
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
