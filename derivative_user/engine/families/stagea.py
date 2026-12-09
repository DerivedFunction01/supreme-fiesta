"""Stage A: the lowering compiler.

Lowers templated queries — battery leaves in their flat query
text and TemplateIR nodes — into minimal, deduplicated
EFTSLeafIR sets under PHRASE-LOCK, plus the compositions and
named sets the flat leaves feed. The compiler is set algebra's
front end: it parses no filing text and fetches nothing; its
inputs are the recorded query forms and the registers that
price them.

The lowering rules, as the census and the season's rulings
state them:

- A quoted phrase operand inside NEAR counts zero by mechanism,
  so a quoted-operand leaf lowers by re-expression or refuses —
  it never degrades to AND. Two re-expression forms stand on
  the record: the register pattern (the phrase as an AND leg,
  a bare NEAR over the phrase's head token and the other
  operand, width retained — the standing registers' own form)
  and the phrase-NEAR derivation (the phrase as an OrderedJoin
  chain of gap-1 links plus the cross-over conjunct at the
  source width — the inventory's section 4). The compiled form
  is the register pattern wherever a register or the census
  prices it; the chain form is computed for every quoted leaf
  as its equivalence specimen.
- Compound binding: a compound's legs share a span binding and
  every leg carries the class anchor itself. Stage A emits the
  leaf sets and records the composition; the span binding is
  the composition's Stage B obligation, named on it.
- The product form — a group-NEAR over both sides' token sets
  — is a refused lowering shape, and a sentence form expands
  to a token path, never to group crossings. The one scoped
  exception is the governed product construction (strict cores
  only, the compound inherited entire by every cell), built by
  `governed_product` and by nothing else.
- Temporal legs bind under the temporal rule: a year
  comparison rides a compound bound to the class, the verb,
  and the derivative core — all three — and a temporal leg
  lowered on its own refuses, naming the missing bindings.
- Role is a lowering assignment: a leaf whose office is a
  non-use statement is emitted under the nonuse role (the
  B-zero shapes validate only there), and a leaf whose office
  is composition material is carried as a named set, not fired
  as a leaf.

Dedupe is common-subexpression elimination over a canonical
key: the Gemini evaluation's technique (a hash of the leaf's
canonical payload), with the payload corrected to carry what
the evaluation's omitted — the leaf's phrase-lock state, its
provenance, and its class x era — so two leaves that differ in
any of them never merge.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    LeafRefusedError,
    LockState,
    NearLeg,
    PhraseLeg,
    PhraseLock,
    TokenLeg,
    leaf_anchor,
    validate_leaf,
)

ERAS = ("pre2001", "fas133", "fas161", "offsetting_asu")
POST_2001_ERAS = ("fas133", "fas161", "offsetting_asu")

# Widths the standing registers price on their own legs (the
# ndxv subject-proximity legs at 2 and 4, the width-30 legs):
# admitted on a successor leaf with the register as the basis.
REGISTER_WIDTH_BASIS = {
    width: "the standing re-expression registers (register-priced legs)"
    for width in (2, 4, 30)
}
# The battery's measured list-bridges (lane 14's minimal-gap
# evidence, inventory section 3): not proximal pairs — their
# Stage B binding is the set conjunction with intra-list chains
# only, and cross-list distance is never widened into a width.
LIST_BRIDGE_IDS = frozenset(
    {"ir.near_swap_fv", "ir.nd_swap_near35_fv", "cp.near_comm_fv"}
)

# The lane-11 nonuse tranches derive their slot widths from the
# instrument -> descriptor -> value span over the comparative
# population, counted at corpus scale (the tranche-3 record):
# the mining basis for the slot family's unpriced widths.
TRANCHE_WIDTH_BASIS = {
    width: (
        "pricing/nonuse-near-tranche3.md: the slot width derived "
        "from the instrument -> descriptor -> value span over "
        "the comparative population, counted at corpus scale"
    )
    for width in (5, 12, 14)
}

# The closed droppable-filler set (inventory section 6): removed
# before any form is chosen; it extends only by ruling.
DROPPABLE_FILLER = frozenset({"a", "and", "the"})
# Strict cores from the glue census as the inventory records
# them: swap is the only head under the 1/3 generic-share line.
# Loose heads (option .373, derivative .431, instrument .435,
# forward .539, future .692, contract .722) and the unmeasured
# heads (swaption, cap, floor, collar, fra) take no product cell.
STRICT_CORES = frozenset({"swap"})
LOOSE_HEADS = frozenset(
    {"option", "derivative", "instrument", "forward", "future", "contract"}
)
UNMEASURED_HEADS = frozenset({"swaption", "cap", "floor", "collar", "fra"})


class LoweringError(ValueError):
    """A lowering that cannot be made under the discipline. The
    refusal names its fact; nothing is loosened to pass."""

    def __init__(self, fact: str, detail: str) -> None:
        self.fact = fact
        super().__init__(f"{fact}: {detail}")


# -- Query text parsing -------------------------------------------
# The flat EFTS grammar only: AND-joined parts at the top level,
# each a quoted phrase, a NEAR over two operands (bare or
# quoted), or a bare token; a whole query may be one flat OR
# series. Anything else is not a flat form and does not parse.

_NEAR_RE = re.compile(r"^(.+?)\s+NEAR\((\d+)\)\s+(.+)$")
_TOKEN_SPLIT_RE = re.compile(r"[\s\-/]+")


def tokenize_phrase(text: str) -> tuple[str, ...]:
    """A phrase's token path: hyphens and slashes split tokens
    (the syntax facts), case folded, droppable filler removed —
    the set {a, and, the} is dropped before any form is chosen."""
    tokens = [
        token
        for token in _TOKEN_SPLIT_RE.split(text.lower())
        if token and token not in DROPPABLE_FILLER
    ]
    return tuple(tokens)


@dataclass(frozen=True, slots=True)
class NearPart:
    """One NEAR part of a flat query: each operand as its token
    path, the authored phrase text where the operand was quoted,
    and the width."""

    left: tuple[str, ...]
    right: tuple[str, ...]
    width: int
    left_phrase: str | None = None
    right_phrase: str | None = None

    @property
    def quoted(self) -> bool:
        return self.left_phrase is not None or self.right_phrase is not None


Part = NearPart | PhraseLeg | TokenLeg


@dataclass(frozen=True, slots=True)
class ParsedQuery:
    parts: tuple[Part, ...] = ()
    or_series: tuple[str, ...] = ()


def _operand(text: str) -> tuple[tuple[str, ...], str | None]:
    text = text.strip()
    if text.startswith('"') and text.endswith('"'):
        phrase = text[1:-1]
        return tokenize_phrase(phrase), phrase
    if any(mark in text for mark in ' ()"') or " " in text:
        raise LoweringError(
            "not-a-flat-form",
            f"NEAR operand {text!r} is neither a quoted phrase nor a bare token",
        )
    return (text.lower(),), None


def parse_query(query: str) -> ParsedQuery:
    """Parse a flat query into its parts. Raises LoweringError
    naming the form that is not flat."""
    text = " ".join(query.split())
    if " OR " in text and " AND " not in text and " NEAR(" not in text:
        series = tuple(part.strip().strip('"') for part in text.split(" OR "))
        if any(not part for part in series):
            raise LoweringError("or-series-not-flat", f"query {query!r}")
        return ParsedQuery(or_series=series)
    parts: list[Part] = []
    for raw in text.split(" AND "):
        part = raw.strip()
        match = _NEAR_RE.match(part)
        if match:
            left, left_phrase = _operand(match.group(1))
            right, right_phrase = _operand(match.group(3))
            parts.append(
                NearPart(
                    left=left,
                    right=right,
                    width=int(match.group(2)),
                    left_phrase=left_phrase,
                    right_phrase=right_phrase,
                )
            )
        elif part.startswith('"') and part.endswith('"'):
            parts.append(PhraseLeg(part[1:-1]))
        elif " " in part or '"' in part or "(" in part:
            raise LoweringError(
                "not-a-flat-form",
                f"part {part!r} of query {query!r} is neither a "
                "quoted phrase, a NEAR, nor a bare token",
            )
        else:
            parts.append(TokenLeg(part))
    return ParsedQuery(parts=tuple(parts))


def chain_legs(part: NearPart) -> tuple[NearLeg, ...]:
    """The section-4 derivation: each phrase operand becomes an
    OrderedJoin chain of gap-1 links over its token path, and
    the cross-over conjunct — the source NEAR at its width, from
    the left path's last token to the right path's first — binds
    the two chains into one span. A bare operand is a one-token
    path. The quoted operand never reaches the emission."""
    legs: list[NearLeg] = []
    for path in (part.left, part.right):
        legs.extend(NearLeg(path[i], path[i + 1], 1) for i in range(len(path) - 1))
    legs.append(NearLeg(part.left[-1], part.right[0], part.width))
    return tuple(legs)


# Phrase heads that are function words (prepositions) are not
# content operands: a phrase ending in one has no head-token
# NEAR form — it binds by a NearJoin over the two sets instead
# (the prefixed verb family's priced form).
FUNCTION_HEADS = frozenset(
    {"into", "of", "for", "to", "in", "on", "at", "by", "with", "from"}
)


def register_pattern_legs(part: NearPart) -> tuple[Part, ...]:
    """The standing registers' re-expression: the phrase as an
    AND leg, and a bare NEAR over the phrase's head token (its
    last token, filler already dropped) and the other operand,
    width retained. Both operands quoted is the ndv shape — no
    register pattern exists for it; it refuses here and the
    family's register form carries it or nothing does. A phrase
    whose head token is a function word likewise has no
    head-token form and refuses here; its lowering is the
    phrase-and-token form with the proximity as an obligation."""
    if part.left_phrase is not None and part.right_phrase is not None:
        raise LoweringError(
            "both-operands-quoted",
            "a NEAR over two quoted phrases has no register-pattern "
            "re-expression; the chain derivation is its only form",
        )
    if part.left_phrase is not None:
        if part.left[-1] in FUNCTION_HEADS:
            raise LoweringError(
                "phrase-head-is-a-function-word",
                f"phrase {part.left_phrase!r} ends in a function "
                "word; it has no head-token NEAR form and binds "
                "by a NearJoin over the two sets",
            )
        return (
            PhraseLeg(part.left_phrase),
            NearLeg(part.left[-1], part.right[0], part.width),
        )
    if part.right_phrase is not None:
        if part.right[-1] in FUNCTION_HEADS:
            raise LoweringError(
                "phrase-head-is-a-function-word",
                f"phrase {part.right_phrase!r} ends in a function "
                "word; it has no head-token NEAR form and binds "
                "by a NearJoin over the two sets",
            )
        return (
            NearLeg(part.left[0], part.right[-1], part.width),
            PhraseLeg(part.right_phrase),
        )
    return (NearLeg(part.left[0], part.right[0], part.width),)


def parsed_to_leaf(
    parsed: ParsedQuery,
    *,
    role: str = "evidence",
    lock: PhraseLock | None = None,
) -> EFTSLeafIR:
    """Assemble a parsed flat query into a leaf. A quoted NEAR
    operand in the parse is a mechanism-zero form: it is
    refused here, never degraded — re-expression happens in the
    derivations, not in assembly."""
    legs: list[NearLeg | PhraseLeg | TokenLeg] = []
    for part in parsed.parts:
        if isinstance(part, NearPart):
            if part.quoted:
                raise LoweringError(
                    "near-operand-not-bare-token",
                    "a quoted phrase operand inside NEAR counts "
                    "zero by mechanism; the leaf lowers by "
                    "re-expression or not at all",
                )
            legs.append(NearLeg(part.left[0], part.right[0], part.width))
        else:
            legs.append(part)
    return EFTSLeafIR(
        legs=tuple(legs),
        or_series=parsed.or_series,
        lock=lock or PhraseLock(LockState.UNLOCKED),
        role=role,
    )


# -- Canonical keys (CSE) ------------------------------------------


def leg_key(leg: NearLeg | PhraseLeg | TokenLeg) -> str:
    """A leg's canonical form: NEAR operands sorted (the pair is
    symmetric), case folded, whitespace collapsed."""
    if isinstance(leg, NearLeg):
        left, right = sorted((leg.left.lower(), leg.right.lower()))
        return f"near({left},{right},{leg.width})"
    if isinstance(leg, PhraseLeg):
        return f"phrase({' '.join(leg.text.lower().split())})"
    return f"token({leg.token.lower()})"


def canonical_key(
    leaf: EFTSLeafIR, *, provenance: str, cls: str, eras: tuple[str, ...]
) -> str:
    """The CSE canonical key: the evaluation's hash-of-canonical-
    payload technique, the payload corrected to carry the
    leaf's phrase-lock state and basis, its role, its
    provenance, and its class x era beside its legs — two
    leaves differing in any of them never share a key, so a
    dedupe merge is always a true common subexpression."""
    payload = {
        "legs": sorted(leg_key(leg) for leg in leaf.legs),
        "or": sorted(term.lower() for term in leaf.or_series),
        "lock": [leaf.lock.state.value, leaf.lock.basis.value],
        "role": leaf.role,
        "provenance": provenance,
        "class": cls,
        "eras": sorted(eras),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def leaf_eras(leaf: EFTSLeafIR) -> tuple[str, ...]:
    """A leaf's era set, read off the statement forms it binds:
    designation language prices post-2001 only (the anchor
    set's era bound), so a leaf carrying a designated leg —
    token or phrase — excludes the pre-2001 era; every other
    leaf prices all eras, notional being the pre-133 anchor."""
    for leg in leaf.legs:
        if isinstance(leg, NearLeg):
            tokens = (leg.left.lower(), leg.right.lower())
        elif isinstance(leg, PhraseLeg):
            tokens = tuple(leg.text.lower().split())
        else:
            tokens = (leg.token.lower(),)
        if "designated" in tokens:
            return POST_2001_ERAS
    return ERAS


# -- Compiled output records ---------------------------------------


@dataclass(frozen=True, slots=True)
class CompiledLeaf:
    leaf: EFTSLeafIR
    key: str
    provenance: str
    source_id: str
    cls: str
    eras: tuple[str, ...]
    disposition: str
    obligations: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "provenance": self.provenance,
            "source": self.source_id,
            "class": self.cls,
            "eras": list(self.eras),
            "disposition": self.disposition,
            "legs": [leg_key(leg) for leg in self.leaf.legs],
            "or_series": list(self.leaf.or_series),
            "lock": self.leaf.lock.state.value,
            "lock_basis": self.leaf.lock.basis.value,
            "role": self.leaf.role,
            "obligations": list(self.obligations),
        }


@dataclass(frozen=True, slots=True)
class NamedSet:
    """Composition material carried as a named set, not fired as
    a leaf: anchor/context/fence vocabularies and the forms
    whose priced use is as leg material in Stage B chains."""

    name: str
    kind: str
    legs: tuple[str, ...]
    standing: str

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "kind": self.kind,
            "legs": list(self.legs),
            "standing": self.standing,
        }


@dataclass(frozen=True, slots=True)
class Refusal:
    source_id: str
    facts: tuple[str, ...]
    detail: str

    def to_dict(self) -> dict:
        return {
            "source": self.source_id,
            "facts": list(self.facts),
            "detail": self.detail,
        }


@dataclass(frozen=True, slots=True)
class Composition:
    """A composition over compiled leaves and named sets: the
    AND/OR/COUNT/REL forms and the anchor-gate combinations.
    Compositions never fire; they intersect from the store."""

    name: str
    kind: str
    members: tuple[str, ...]
    cls: str
    eras: tuple[str, ...]
    obligations: tuple[str, ...] = ()
    threshold: int | None = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "kind": self.kind,
            "members": list(self.members),
            "class": self.cls,
            "eras": list(self.eras),
            "threshold": self.threshold,
            "obligations": list(self.obligations),
        }


# -- Validation with the full fact set ------------------------------


def refusal_facts(
    leaf: EFTSLeafIR, *, width_basis: dict[int, str] | None = None
) -> tuple[str, ...]:
    """Every refusal fact a leaf carries, the validator's first
    fact first: the validator raises on its first fact, and the
    anchor arm is checked separately so a leaf refused on width
    still records its anchor standing beside it."""
    facts: list[str] = []
    try:
        validate_leaf(leaf, width_basis=width_basis)
        return ()
    except LeafRefusedError as error:
        facts.append(error.fact.value)
    if leaf_anchor(leaf) is None and "anchor-missing" not in facts:
        facts.append("anchor-missing")
    return tuple(facts)


def _compile(
    leaf: EFTSLeafIR,
    *,
    provenance: str,
    source_id: str,
    cls: str,
    disposition: str,
    obligations: tuple[str, ...] = (),
    width_basis: dict[int, str] | None = None,
) -> CompiledLeaf:
    facts = refusal_facts(leaf, width_basis=width_basis)
    if facts:
        raise LoweringError(
            facts[0], f"leaf for {source_id} refuses: {', '.join(facts)}"
        )
    eras = leaf_eras(leaf)
    return CompiledLeaf(
        leaf=leaf,
        key=canonical_key(leaf, provenance=provenance, cls=cls, eras=eras),
        provenance=provenance,
        source_id=source_id,
        cls=cls,
        eras=eras,
        disposition=disposition,
        obligations=obligations,
    )


# -- The battery lowering -------------------------------------------
# Disposition precedence, from the source records: the source
# module's own sets first (withdrawn, composition-only,
# unanchored-composition), then the standing registers (a
# successor is the leaf's compiled form), then the set-material
# roles, then the plain evidence lowering.

_SET_ROLES = ("anchor", "context", "contamination")


def _set_kind(role: str, leaf_id: str, source_sets: dict[str, list[str]]) -> str | None:
    if leaf_id in source_sets["UNANCHORED_COMPOSITION"]:
        return "unanchored-composition"
    if role == "anchor":
        return "anchor-set"
    if role == "context":
        return "context-set"
    if role == "contamination":
        return "contamination-fence"
    if role.startswith("statement-location"):
        return "statement-location-set"
    if role.startswith("generator pool term"):
        return "generator-pool-set"
    return None


def _parsed_legs(parsed: ParsedQuery) -> tuple[str, ...]:
    legs: list[str] = []
    for part in parsed.parts:
        if isinstance(part, NearPart):
            if part.quoted:
                legs.extend(leg_key(leg) for leg in chain_legs(part))
            else:
                legs.append(leg_key(NearLeg(part.left[0], part.right[0], part.width)))
        else:
            legs.append(leg_key(part))
    legs.extend(f"or({term.lower()})" for term in parsed.or_series)
    return tuple(legs)


_NEGATION_TOKENS = frozenset(
    {"not", "none", "nil", "zero", "0", "never", "no", "dedesignated", "dedesignation"}
)


def _material_kind(parsed: ParsedQuery) -> str:
    """The set-material kind of a refused form: negation/stance
    forms are fence material; the rest are operand vocabulary —
    the compound operands the structures consume."""
    tokens: set[str] = set()
    for part in parsed.parts:
        if isinstance(part, NearPart):
            tokens.update(part.left)
            tokens.update(part.right)
        elif isinstance(part, PhraseLeg):
            tokens.update(tokenize_phrase(part.text))
            if part.text.lower().startswith("no "):
                tokens.add("no")
        else:
            tokens.add(part.token.lower())
    tokens.update(term.lower() for term in parsed.or_series)
    return "fence-material" if tokens & _NEGATION_TOKENS else "operand-set"


@dataclass(frozen=True, slots=True)
class BatteryResult:
    leaves: tuple[CompiledLeaf, ...]
    sets: tuple[NamedSet, ...]
    compositions: tuple[Composition, ...]
    refusals: tuple[Refusal, ...]
    withdrawn: tuple[str, ...]


def lower_battery(snapshot: dict) -> BatteryResult:
    """Lower the snapshot's battery population per its census
    dispositions, re-derived mechanically: every leaf is parsed,
    lowered, and validated under the landed contracts, and its
    disposition is the outcome — a divergence from the census
    tally is data for the step record, not an input here."""
    source_sets = snapshot["source_sets"]
    withdrawn_ids = set(source_sets["WITHDRAWN_NONUSE"])
    composition_only = set(source_sets["COMPOSITION_ONLY_NONUSE"])
    successors = {row["supersedes"]: row for row in snapshot["successors"]}
    leaves: list[CompiledLeaf] = []
    sets: list[NamedSet] = []
    compositions: list[Composition] = []
    refusals: list[Refusal] = []
    withdrawn: list[str] = []

    def carry_as_set(leaf_id: str, kind: str, parsed: ParsedQuery, standing: str):
        sets.append(
            NamedSet(
                name=leaf_id, kind=kind, legs=_parsed_legs(parsed), standing=standing
            )
        )

    def carry_refused_material(leaf_id: str, parsed: ParsedQuery):
        carry_as_set(
            leaf_id,
            _material_kind(parsed),
            parsed,
            "refused as an emitted leaf under the merged "
            "validator (anchor-missing); its priced content is "
            "the union of its anchored compounds, and its form "
            "is carried as their operand/fence material",
        )

    for entry in snapshot["battery"]:
        leaf_id, cls, role = entry["id"], entry["cls"], entry["role"]
        query = entry["query"]
        if leaf_id in withdrawn_ids:
            withdrawn.append(leaf_id)
            try:
                parsed = parse_query(query)
                carry_as_set(
                    leaf_id,
                    "nonuse-marker",
                    parsed,
                    "withdrawn as a battery leaf by the source record "
                    "(WITHDRAWN_NONUSE); carried as Stage B nonuse "
                    "composition material",
                )
            except LoweringError as error:
                refusals.append(Refusal(leaf_id, (error.fact,), str(error)))
            continue
        try:
            parsed = parse_query(query)
        except LoweringError as error:
            refusals.append(Refusal(leaf_id, (error.fact,), str(error)))
            continue
        if leaf_id in composition_only:
            carry_as_set(
                leaf_id,
                "nonuse-composition",
                parsed,
                "composition-only nonuse material (COMPOSITION_ONLY_NONUSE): "
                "a chain component, never a standalone leaf",
            )
            continue
        set_kind = _set_kind(role, leaf_id, source_sets)
        if set_kind is not None:
            carry_as_set(
                leaf_id,
                set_kind,
                parsed,
                f"set material by its battery office (role {role!r}); "
                "fired once as a shared set, not emitted as a leaf",
            )
            continue
        if leaf_id in successors:
            row = successors[leaf_id]
            try:
                successor_leaf = parsed_to_leaf(parse_query(row["query"]))
                compiled = _compile(
                    successor_leaf,
                    provenance=row["id"],
                    source_id=leaf_id,
                    cls=cls,
                    disposition="via-successor",
                    obligations=(
                        "phrase position unbound at document level: the "
                        "ChainSpec binds the phrase and proximity spans "
                        "at sentence scope (Stage B)",
                    ),
                    width_basis=REGISTER_WIDTH_BASIS,
                )
                leaves.append(compiled)
            except (LoweringError, LeafRefusedError) as error:
                fact = getattr(error, "fact", "successor-refused")
                refusals.append(
                    Refusal(leaf_id, (str(fact),), f"successor {row['id']}: {error}")
                )
                if str(fact) == "anchor-missing":
                    carry_refused_material(leaf_id, parsed)
            continue
        # The plain evidence lowering, and the successor-less
        # quoted leaves' new re-expression.
        near_parts = [p for p in parsed.parts if isinstance(p, NearPart)]
        if any(part.quoted for part in near_parts) and leaf_id in LIST_BRIDGE_IDS:
            for part in near_parts:
                phrase = part.left_phrase or part.right_phrase
                bare = part.right[0] if part.left_phrase else part.left[0]
                assert phrase is not None
                sets.append(
                    NamedSet(
                        name=f"{leaf_id}:phrase-list",
                        kind="list-operand",
                        legs=(leg_key(PhraseLeg(phrase)),),
                        standing="one list of the list-bridge pair",
                    )
                )
                sets.append(
                    NamedSet(
                        name=f"{leaf_id}:operand-list",
                        kind="list-operand",
                        legs=(leg_key(TokenLeg(bare)),),
                        standing="one list of the list-bridge pair",
                    )
                )
                compositions.append(
                    Composition(
                        name=leaf_id,
                        kind="list-bridge",
                        members=(
                            leg_key(PhraseLeg(phrase)),
                            leg_key(TokenLeg(bare)),
                        ),
                        cls=cls,
                        eras=ERAS,
                        obligations=(
                            "kind: list-bridge (lane 14 minimal-gap "
                            "measurement) — the set conjunction of "
                            "the two lists with intra-list chains "
                            "only; cross-list distance is not a "
                            "width and no cross-list NEAR is "
                            "emitted; the register-pattern leaf "
                            "form refuses under the merged "
                            "validator (an anchor token against a "
                            "fragment/value token does not anchor)",
                        ),
                    )
                )
            continue
        if any(part.quoted for part in near_parts):
            try:
                legs: list[NearLeg | PhraseLeg | TokenLeg] = []
                for part in parsed.parts:
                    if isinstance(part, NearPart) and part.quoted:
                        legs.extend(register_pattern_legs(part))
                    elif isinstance(part, NearPart):
                        legs.append(NearLeg(part.left[0], part.right[0], part.width))
                    else:
                        legs.append(part)
            except LoweringError as error:
                refusals.append(Refusal(leaf_id, (error.fact,), str(error)))
                continue
            leaf = EFTSLeafIR(legs=tuple(legs), or_series=parsed.or_series)
            facts = refusal_facts(leaf)
            if facts:
                refusals.append(
                    Refusal(
                        leaf_id,
                        facts,
                        f"the new re-expression refuses: {', '.join(facts)}",
                    )
                )
                if "anchor-missing" in facts:
                    carry_refused_material(leaf_id, parsed)
                continue
            obligations = [
                "phrase position unbound at document level "
                "(Stage B sentence-scope binding)"
            ]
            if leaf_id in LIST_BRIDGE_IDS:
                obligations.append(
                    "kind: list-bridge (lane 14 minimal-gap "
                    "measurement) — Stage B binds the set "
                    "conjunction with intra-list chains only; "
                    "cross-list distance is not a width"
                )
            leaves.append(
                _compile(
                    leaf,
                    provenance=leaf_id,
                    source_id=leaf_id,
                    cls=cls,
                    disposition="new-reexpression",
                    obligations=tuple(obligations),
                )
            )
            continue
        leaf = parsed_to_leaf(parsed)
        basis = (
            TRANCHE_WIDTH_BASIS if leaf_id.startswith(("gen.nu_", "ir.nu_")) else None
        )
        facts = refusal_facts(leaf, width_basis=basis)
        if facts:
            refusals.append(
                Refusal(leaf_id, facts, f"leaf refuses: {', '.join(facts)}")
            )
            if "anchor-missing" in facts or "nonuse-role-required" in facts:
                carry_refused_material(leaf_id, parsed)
            continue
        leaves.append(
            _compile(
                leaf,
                provenance=leaf_id,
                source_id=leaf_id,
                cls=cls,
                disposition="lowers-clean",
                width_basis=basis,
            )
        )
    return BatteryResult(
        leaves=tuple(leaves),
        sets=tuple(sets),
        compositions=tuple(compositions),
        refusals=tuple(refusals),
        withdrawn=tuple(withdrawn),
    )
