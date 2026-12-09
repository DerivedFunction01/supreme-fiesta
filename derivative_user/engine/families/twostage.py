"""Two-stage compiler contracts: the templated-query IR.

Stage A lowers templated queries to flat EFTS leaves (the leaf IR
and its syntax validator live in `families.eftsleaf`); Stage B
verifies a template's own slots against a candidate's spans (the
chain form lives in `families.chainspec`). This module is the
shared input form both stages read: one node type covering the
boolean query tree's node kinds and the slot forms the program's
templates are authored in.

The query tree's kinds (QUERY-TREE-PLAN): TERM (one lemma's
surface forms, OR'd in a single query), PHRASE (an exact quoted
n-gram), NEAR (a proximity composition — its own query, never
derived from separate TERM hits), AND / OR (local set algebra),
NOT (evaluation-only, never at harvest), COUNT >= k (distinct-probe
accumulation) and REL >= p% (share of the max sibling). The slot
forms ride the same node type: a SLOT node carries one template
slot, and a SEQUENCE node is an ordered slot array — the sentence
template form (time prefix, year anchor, subject, aux/neg, verb,
glue, instrument, derivative core) is one SEQUENCE among many, not
the population's definition.

Slot kinds align with generator2's atom vocabulary
(`generator2.atoms.ATOM_KINDS`): the alignment is pinned by test,
not by import — generator2 is this IR's lexical source, and
nothing is ported from it. A verb slot carries a paradigm
reference (lexeme, form slot, surface, attestation) in the
`generator2.contracts.VerbParadigm` shape: the surface must be
the paradigm's attested form for the slot, so an unattested
crossing is unrepresentable here exactly as it is in the
generator.

Two node forms complete the contracts (the census's F1/F2
amendment): a YEAR_COMPARE probe — a year element, a comparison
relation, and a year operand (a literal year, or None for the
bound year anchor the evaluation supplies) — so a template's
year obligation lives inside its node tree instead of beside
it; and a COUNT in its distinct form — a threshold over 2+
probe children counted by distinct children satisfied, so the
verdict-grade >=2-distinct-anchor combination is a contracts
object, not an evaluator side-agreement. The year comparison
reads the statement's bound year element under the temporal
binding rule (a year element anchors only bound to the class,
the verb, and the derivative core); it never reads document
metadata, and the document-level filing year is its
zero-binding case, not an operand.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

# The atom vocabulary: the IR's own, pinned in full by test in
# derivative_user/engine/families/tests/test_twostage.py. Its former
# alignment home (the revival generator's atoms module) was disowned
# with that build; the greenfield generator carries no lexical atom
# vocabulary, so the set stands compiler-owned.
ATOM_KINDS = frozenset(
    {
        "subject",
        "entity",
        "counterparty",
        "verb",
        "time",
        "instrument",
        "amount",
        "location",
        "purpose",
        "designation",
        "standard",
        "metric",
        "clause",
        "list",
    }
)

# The paradigm form slots: the IR's own validation set, pinned in
# full by test. The greenfield generator's paradigm stock attests
# base/third_singular/past plus its negation pairs' present/plural;
# the participle slots are the IR's, unattested there.
FORM_SLOTS = (
    "base",
    "third_singular",
    "past",
    "past_participle",
    "present_participle",
)


class NodeKind(StrEnum):
    TERM = "term"
    PHRASE = "phrase"
    NEAR = "near"
    AND = "and"
    OR = "or"
    NOT = "not"
    COUNT = "count"
    REL = "rel"
    SLOT = "slot"
    SEQUENCE = "sequence"
    YEAR_COMPARE = "year_compare"


class YearRelation(StrEnum):
    """A year comparison's relation. The records' priced test is
    the floor (AT_LEAST: the statement's year element at or after
    the operand — a floor, not equality, and not a year-end
    date); AT_MOST and EQUAL complete the form."""

    AT_LEAST = "at_least"
    AT_MOST = "at_most"
    EQUAL = "equal"


class SlotRole(StrEnum):
    """The role a slot plays in its template, independent of the
    atom kind of the material that fills it (an anchor slot is
    filled by amount/designation/time material; the role is what
    the chain scopes)."""

    SUBJECT = "subject"
    VERB = "verb"
    INSTRUMENT = "instrument"
    ANCHOR = "anchor"
    TIME = "time"
    AUX_NEG = "aux_neg"
    MODIFIER = "modifier"
    GLUE = "glue"


class TemplateError(ValueError):
    """A template form violates the IR's own contracts."""


@dataclass(frozen=True, slots=True)
class ParadigmRef:
    """A verb slot's paradigm reference, in the VerbParadigm
    shape: the lexeme, the paradigm form slot the template
    crosses, the surface that crossing produces, and the
    attestation source the paradigm's forms rest on."""

    lexeme: str
    form_slot: str
    surface: str
    attestation: str

    def __post_init__(self) -> None:
        if self.form_slot not in FORM_SLOTS:
            raise TemplateError(
                f"form slot {self.form_slot!r} is not a paradigm slot {FORM_SLOTS}"
            )
        if not self.surface.strip():
            raise TemplateError(f"paradigm ref for {self.lexeme!r} carries no surface")
        if not self.attestation.strip():
            raise TemplateError(
                f"paradigm ref for {self.lexeme!r} names no attestation source"
            )


@dataclass(frozen=True, slots=True)
class Slot:
    """One template slot: a name, an atom kind, a role.

    `required` is False for the optional slots of the slot-array
    form (aux/neg, modifier). `paradigm` is set on verb slots
    whose surface is a paradigm crossing. `binds` names a
    substitution variable: the anchor-set template's instrument
    slot binds one, and `substitute` replaces every slot bound
    to that name at draw time, the anchor set riding unchanged.
    """

    name: str
    kind: str
    role: SlotRole
    required: bool = True
    paradigm: ParadigmRef | None = None
    binds: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in ATOM_KINDS:
            raise TemplateError(
                f"slot {self.name!r} kind {self.kind!r} stands outside "
                f"the atom vocabulary {sorted(ATOM_KINDS)}"
            )
        if self.paradigm is not None and self.role is not SlotRole.VERB:
            raise TemplateError(
                f"slot {self.name!r} carries a paradigm but its role "
                f"is {self.role.value!r}, not verb"
            )


@dataclass(frozen=True, slots=True)
class TemplateNode:
    """One node form for every templated query the program
    records. Fields are kind-scoped; construction goes through
    the classmethod builders, which enforce the per-kind shape.
    """

    kind: NodeKind
    terms: tuple[str, ...] = ()
    text: str = ""
    children: tuple[TemplateNode, ...] = ()
    width: int | None = None
    threshold: int | None = None
    percent: float | None = None
    slot: Slot | None = None
    relation: YearRelation | None = None
    year: int | None = None
    distinct: bool = False

    def __post_init__(self) -> None:
        kind = self.kind
        if kind is NodeKind.TERM:
            if not self.terms or any(not t.strip() for t in self.terms):
                raise TemplateError("a TERM node carries one or more surface forms")
            if self.children or self.slot is not None:
                raise TemplateError("a TERM node carries no children or slot")
        elif kind is NodeKind.PHRASE:
            if not self.text.strip():
                raise TemplateError("a PHRASE node carries its exact n-gram text")
            if self.children or self.terms:
                raise TemplateError("a PHRASE node carries no children or terms")
        elif kind is NodeKind.NEAR:
            if len(self.children) != 2:
                raise TemplateError("a NEAR node carries exactly two operands")
            if self.width is None or self.width <= 0:
                raise TemplateError("a NEAR node carries a positive width")
        elif kind in (NodeKind.AND, NodeKind.OR):
            if len(self.children) < 2:
                raise TemplateError(f"an {kind.value.upper()} node joins 2+ children")
        elif kind is NodeKind.NOT:
            if len(self.children) != 1:
                raise TemplateError("a NOT node carries exactly one child")
        elif kind is NodeKind.COUNT:
            if self.threshold is None or self.threshold < 1:
                raise TemplateError("a COUNT node carries a threshold >= 1")
            if self.distinct:
                if len(self.children) < 2:
                    raise TemplateError(
                        "a distinct COUNT counts 2+ probe children; "
                        "one child counted distinctly is the plain "
                        "form wearing the distinct form's dress"
                    )
                if self.threshold < 2:
                    raise TemplateError(
                        "a distinct COUNT's threshold is >= 2: the "
                        "form's office is the >=2-distinct-anchor "
                        "tier, and a threshold of 1 is a union"
                    )
                if self.threshold > len(self.children):
                    raise TemplateError(
                        "a distinct COUNT's threshold cannot exceed "
                        "its children; >=k distinct of fewer than k "
                        "probes is unsatisfiable by construction"
                    )
                if len(set(self.children)) != len(self.children):
                    raise TemplateError(
                        "a distinct COUNT carries each probe once: "
                        "the same probe twice is one distinct "
                        "probe, and counting it twice is the "
                        "same-anchor double-count the form exists "
                        "to refuse"
                    )
            elif len(self.children) != 1:
                raise TemplateError("a COUNT node carries exactly one child")
        elif kind is NodeKind.YEAR_COMPARE:
            if len(self.children) != 1:
                raise TemplateError(
                    "a YEAR_COMPARE node carries exactly one child: "
                    "the statement's year element it compares"
                )
            if self.children[0].kind not in (
                NodeKind.TERM,
                NodeKind.PHRASE,
                NodeKind.SLOT,
            ):
                raise TemplateError(
                    "a YEAR_COMPARE compares a year element — a "
                    "surface form or the year-anchor slot — not a "
                    "composition"
                )
            if self.relation is None:
                raise TemplateError(
                    "a YEAR_COMPARE node carries its comparison relation"
                )
            if self.year is not None and not 1000 <= self.year <= 9999:
                raise TemplateError(
                    f"a YEAR_COMPARE year operand is a year, got {self.year!r}"
                )
        elif kind is NodeKind.REL:
            if len(self.children) != 1:
                raise TemplateError("a REL node carries exactly one child")
            if self.percent is None or not 0.0 < self.percent <= 100.0:
                raise TemplateError("a REL node carries a percent in (0, 100]")
        elif kind is NodeKind.SLOT:
            if self.slot is None or self.children:
                raise TemplateError("a SLOT node carries exactly one slot")
        elif kind is NodeKind.SEQUENCE:
            if not self.children or any(
                child.kind is not NodeKind.SLOT for child in self.children
            ):
                raise TemplateError("a SEQUENCE node carries SLOT children only")
        else:  # pragma: no cover - the enum is closed
            raise TemplateError(f"unknown node kind {kind!r}")

    # -- builders -------------------------------------------------------

    @classmethod
    def term(cls, *forms: str) -> TemplateNode:
        return cls(kind=NodeKind.TERM, terms=tuple(forms))

    @classmethod
    def phrase(cls, text: str) -> TemplateNode:
        return cls(kind=NodeKind.PHRASE, text=text)

    @classmethod
    def near(cls, left: TemplateNode, right: TemplateNode, width: int) -> TemplateNode:
        return cls(kind=NodeKind.NEAR, children=(left, right), width=width)

    @classmethod
    def and_(cls, *children: TemplateNode) -> TemplateNode:
        return cls(kind=NodeKind.AND, children=tuple(children))

    @classmethod
    def or_(cls, *children: TemplateNode) -> TemplateNode:
        return cls(kind=NodeKind.OR, children=tuple(children))

    @classmethod
    def not_(cls, child: TemplateNode) -> TemplateNode:
        return cls(kind=NodeKind.NOT, children=(child,))

    @classmethod
    def count_at_least(cls, child: TemplateNode, k: int) -> TemplateNode:
        return cls(kind=NodeKind.COUNT, children=(child,), threshold=k)

    @classmethod
    def count_distinct(cls, children: tuple[TemplateNode, ...], k: int) -> TemplateNode:
        """The distinct-probe count: satisfied when >= k of the
        probe children are satisfied, each child counting once —
        the >=2-distinct-anchor verdict tier's node form."""
        return cls(
            kind=NodeKind.COUNT,
            children=tuple(children),
            threshold=k,
            distinct=True,
        )

    @classmethod
    def year_compare(
        cls,
        element: TemplateNode,
        relation: YearRelation,
        year: int | None = None,
    ) -> TemplateNode:
        """A year-comparison probe: the statement's year element
        compared under `relation` against `year`, or — with no
        literal operand — against the bound year anchor the
        evaluation supplies (the floor test of record)."""
        return cls(
            kind=NodeKind.YEAR_COMPARE,
            children=(element,),
            relation=relation,
            year=year,
        )

    @classmethod
    def rel_at_least(cls, child: TemplateNode, percent: float) -> TemplateNode:
        return cls(kind=NodeKind.REL, children=(child,), percent=percent)

    @classmethod
    def slot_node(cls, slot: Slot) -> TemplateNode:
        return cls(kind=NodeKind.SLOT, slot=slot)

    @classmethod
    def sequence(cls, *slots: Slot) -> TemplateNode:
        return cls(
            kind=NodeKind.SEQUENCE,
            children=tuple(cls.slot_node(slot) for slot in slots),
        )


def substitute(node: TemplateNode, bindings: dict[str, TemplateNode]) -> TemplateNode:
    """Replace every SLOT node whose slot binds a name in
    `bindings` with the bound node. This is the anchor-set
    template's draw: the instrument slot is replaced by the
    target instrument's node and the anchor set rides unchanged.
    Unbound slots and all other nodes pass through structurally.
    """
    if node.kind is NodeKind.SLOT:
        assert node.slot is not None
        if node.slot.binds is not None and node.slot.binds in bindings:
            return bindings[node.slot.binds]
        return node
    if not node.children:
        return node
    return TemplateNode(
        kind=node.kind,
        terms=node.terms,
        text=node.text,
        children=tuple(substitute(child, bindings) for child in node.children),
        width=node.width,
        threshold=node.threshold,
        percent=node.percent,
        slot=node.slot,
        relation=node.relation,
        year=node.year,
        distinct=node.distinct,
    )


# -- The sentence-structure templates (battery/structures.md) ----


class SubjectClass(StrEnum):
    STRICT = "strict"
    SPECIFIC = "specific"
    WEAK = "weak"
    ANY = "any"


class AnchorKind(StrEnum):
    DATE_STATE = "date_state"
    MATURITY = "maturity"
    VALUE_NOTIONAL = "value_notional"
    VALUE_FAIR = "value_fair"
    VALUE_GENERIC = "value_generic"
    USE_VERB = "use_verb"
    MODEL = "model"
    LOCATION = "location"
    TERM = "term"
    ZERO = "zero"


class YearComponent(StrEnum):
    RELEVANT = "relevant"
    FUTURE = "future"
    ABSENT = "absent"


class StructureForm(StrEnum):
    """The structure record's EFTS-form disposition: a direct form,
    a composite form (three ends approximated as two NEAR hit sets
    ANDed at filing level), or contingent-only (no EFTS form
    exists; the record carries the reason)."""

    DIRECT = "direct"
    COMPOSITE = "composite"
    CONTINGENT = "contingent"
    VIEW = "view"


@dataclass(frozen=True, slots=True)
class StructureTemplate:
    """One sentence-structure template in the structures record's
    shape: a tag, a subject class, an anchor kind, a year
    component, and its EFTS form as a TemplateNode probe — or,
    for the contingent-only tags (TABLE, PNL_REC, UNCAT), no
    probe and the reason no form exists. Paragraph views are
    StructureTemplates whose probe is a tree node (OR/AND/COUNT)
    over member tags' probes: a rollup, not a leaf.
    """

    tag: str
    subject_class: SubjectClass
    anchor_kind: AnchorKind | None
    year: YearComponent | None
    form: StructureForm
    probe: TemplateNode | None = None
    contingent_reason: str = ""

    def __post_init__(self) -> None:
        if self.form is StructureForm.CONTINGENT:
            if self.probe is not None:
                raise TemplateError(
                    f"structure {self.tag!r} is contingent-only and "
                    "carries no probe; a probe would invent its form"
                )
            if not self.contingent_reason.strip():
                raise TemplateError(
                    f"structure {self.tag!r} is contingent-only and "
                    "must name why no EFTS form exists"
                )
        elif self.probe is None:
            raise TemplateError(
                f"structure {self.tag!r} has a {self.form.value} EFTS "
                "form and must carry its probe"
            )
        if self.form is StructureForm.VIEW and self.probe.kind not in (
            NodeKind.OR,
            NodeKind.AND,
            NodeKind.COUNT,
        ):
            raise TemplateError(
                f"view {self.tag!r} is a set-algebra rollup; its "
                "probe is a tree node over member tags, not a leaf"
            )
