"""The single template engine (spec §6).

`render` is the only function in the package that turns a template
record into prose. It resolves each slot by its declared kind
against the loaded indexes and the composer's resolved environment,
and returns the text with its render trace — every slot's resolved
source and value, every paradigm form used — plus the leaf shapes
the record's forms propose (provenance: generator-proposed), which
the compiler proof leg's bridge check consumes. Refusal is a named
result, never a degraded output (§6.3): the four refusal types of
records.py are raised with the offending element named.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from generator2 import names, quantities
from generator2.arrays import ArrayRecord
from generator2.contracts import EraId, Persona, RiskClass
from generator2.cooccurrence import WIDTHS
from generator2.entities import EntityRecord, Pronouncement
from generator2.eras import EraRecord
from generator2.intents import AssemblyPattern
from generator2.inventory import Composition, Inventory
from generator2.paradigms import ParadigmRecord
from generator2.records import (
    CategoryMismatch,
    Refusal,
    UnattestedCrossing,
    UnresolvedReference,
)
from generator2.state import ListSlotProof
from generator2.templates import SlotSpec, TemplateRecord

# The priced anchor phrases a NEAR shape may pair an instrument
# fill with (the patterns stock's evidence-tag anchors, M22).
NEAR_ANCHORS = ("fair value", "notional amount", "designated")

# Fixed-span reasons whose text is a content phrase the record's
# forms propose as a phrase leaf shape (grammar frames and captions
# propose none).
PHRASE_REASONS = frozenset({"ATTESTED_ONLY", "TERM_OF_ART", "SPECIMEN_LITERAL"})

# Self-reference coherence: the possessive/object forms that belong
# to a subject form in the tracked inventory (M13). The arrays carry
# the values; this table is the agreement machinery over them.
_POSSESSIVE = {"we": "our"}
_OBJECT = {"we": "us"}


@dataclass(frozen=True)
class SlotFill:
    """One resolved slot: its name, kind, source, rendered value,
    and the detail that proves the resolution (composition id,
    paradigm form name, pattern id, amount context)."""

    slot: str
    kind: str
    source: str
    value: str
    detail: str = ""


@dataclass(frozen=True)
class LeafShape:
    """A leaf shape one rendered record's forms propose, for the
    compiler proof leg's bridge check. Kinds mirror the compiler's
    leaf vocabulary by the standing pin discipline (pins, not
    imports): a TERM (one instrument/entity fill), a PHRASE (an
    attested fixed span), a NEAR (an instrument fill paired with a
    co-occurring form at a priced width)."""

    kind: str
    text: str = ""
    a: str = ""
    b: str = ""
    width: int | None = None
    record: str = ""
    classes: tuple[str, ...] = ()
    eras: tuple[str, ...] = ()
    provenance: str = "generator-proposed"


@dataclass
class RenderResult:
    text: str
    record_key: str
    fills: tuple[SlotFill, ...] = ()
    leaf_shapes: tuple[LeafShape, ...] = ()
    list_proofs: tuple[ListSlotProof, ...] = ()


@dataclass(frozen=True)
class PositionFacts:
    """The per-position environment facts the composer fixes before
    rendering: one notional, one maturity, one surface form per
    placed (class, instrument) pair, so every record that speaks of
    a position speaks of the same one."""

    instrument: str
    surface_form: str
    position_form: str
    notional: str
    maturity_year: int
    maturity_date: str


@dataclass
class RenderContext:
    """The composer's resolved environment for one specimen: the
    loaded indexes, the persona and era register, the base state
    values, the placed (class, instrument) pairs, and the per-leg
    bindings a section render sets. Surface-form realizations are
    cached per composition so a specimen names each instrument one
    way throughout."""

    persona: Persona
    era: EraRecord
    arrays: dict[str, ArrayRecord]
    paradigms: dict[str, ParadigmRecord]
    inventory: Inventory
    underlyings: dict[str, tuple[EntityRecord, ...]]
    institutions: tuple[EntityRecord, ...]
    pronouncements: dict[str, Pronouncement]
    patterns: dict[str, AssemblyPattern]
    state_values: dict[str, str]
    placed: tuple[tuple[str, str], ...] = ()
    position_facts: dict[tuple[str, str], PositionFacts] = field(default_factory=dict)
    leg_instrument: str | None = None
    leg_class: RiskClass | None = None
    leg_facts: PositionFacts | None = None
    expected_realizes: str | None = None
    list_pattern_override: str | None = None
    grouped_rows: str | None = None
    surface_cache: dict[str, str] = field(default_factory=dict)

    @property
    def era_id(self) -> EraId:
        return self.era.id

    def surface_form(self, comp: Composition, rng: random.Random) -> str:
        """The specimen's one realization of a composition: a
        surface form, or a prefixed name where the record declares
        a prefix axis and the draw takes it (a prefixed name is a
        realization of the one record, never a record)."""
        if comp.id in self.surface_cache:
            return self.surface_cache[comp.id]
        text = rng.choice(comp.surface_forms) if comp.surface_forms else comp.head
        if comp.prefix_forms and rng.random() < 0.5:
            form = rng.choice(comp.prefix_forms)
            fills = self.inventory.draw_prefix(rng, comp, self.era_id, form)
            text = f"{_prefix_text(fills, form)} {comp.head}"
        self.surface_cache[comp.id] = text
        return text


def _prefix_text(fills: tuple[EntityRecord, ...], form: str) -> str:
    def label(entity: EntityRecord) -> str:
        if form == "pair" and entity.code:
            return entity.code
        return entity.adjectives[0] if entity.adjectives else entity.name

    if form == "pair" and len(fills) == 2:
        return f"{label(fills[0])}/{label(fills[1])}"
    if form == "basket":
        labels = [label(f) for f in fills]
        return ", ".join(labels[:-1]) + f", and {labels[-1]}"
    return label(fills[0])


def plural_form(comp: Composition) -> str:
    """The composition's attested plural surface form, where the
    stock declares one; the head as-is where it does not. Plurals
    are attested forms in the stock — never machinery (port-map §1)."""
    for form in comp.surface_forms:
        if form != comp.head and form.lower().endswith("s"):
            return form
    return comp.head


class _Resolver:
    """Slot resolution for one record render. Draws are seeded and
    uniform over the attested stock; no draw reads a prior."""

    def __init__(
        self,
        record: TemplateRecord,
        key: str,
        ctx: RenderContext,
        rng: random.Random,
    ) -> None:
        self.record = record
        self.key = key
        self.ctx = ctx
        self.rng = rng
        self.fills: dict[str, SlotFill] = {}
        self.proofs: list[ListSlotProof] = []
        self._drawn: dict[str, set[str]] = {}

    # -- per-kind resolution -------------------------------------

    def resolve(self, name: str, slot: SlotSpec) -> SlotFill:
        handler = {
            "array": self._array,
            "entity": self._entity,
            "paradigm": self._paradigm,
            "state": self._state,
            "era": self._era,
            "derived": self._derived,
            "list": self._list,
        }[slot.kind]
        fill = handler(name, slot)
        self.fills[name] = fill
        return fill

    def _array(self, name: str, slot: SlotSpec) -> SlotFill:
        ctx = self.ctx
        if slot.source == "amounts":
            context = str((slot.filters or {}).get("context", "notional"))
            value = quantities.format_amount(self.rng, ctx.arrays, context)
            return SlotFill(name, "array", slot.source, value, f"amount:{context}")
        record = ctx.arrays.get(slot.source)
        if record is None:
            raise UnresolvedReference(
                f"{self.key}: slot {name!r} names array {slot.source!r}, "
                "which does not exist"
            )
        coherent = self._coherent_value(slot.source)
        candidates = [
            entry
            for entry in record.entries
            if entry.value is not None
            and (not entry.eras or ctx.era_id.value in entry.eras)
            and (
                not entry.classes
                or (ctx.leg_class is not None and ctx.leg_class.value in entry.classes)
                or ctx.leg_class is None
            )
        ]
        if coherent is not None and any(e.value == coherent for e in candidates):
            return SlotFill(name, "array", slot.source, coherent, "self-reference")
        if not candidates:
            raise UnresolvedReference(
                f"{self.key}: array {slot.source!r} has no entry live "
                f"in era {ctx.era_id.value} for this render"
            )
        value = self.rng.choice(candidates).value or ""
        return SlotFill(name, "array", slot.source, value)

    def _coherent_value(self, source: str) -> str | None:
        """Self-reference arrays resolve coherently with the
        persona's subject form where the inventory carries the
        belonging form: a specimen speaks in one voice."""
        subject = self.ctx.persona.subject_form
        if source == "subjects":
            return subject
        if source == "self_reference_possessive":
            if subject in _POSSESSIVE:
                return _POSSESSIVE[subject]
            return f"{subject}'s" if subject.startswith("the ") else None
        if source == "self_reference_object":
            if subject in _OBJECT:
                return _OBJECT[subject]
            return subject if subject.startswith("the ") else None
        return None

    def _entity(self, name: str, slot: SlotSpec) -> SlotFill:
        filters = slot.filters or {}
        if slot.source == "instruments":
            return self._instrument(name, filters)
        if slot.source == "pronouncements":
            return self._pronouncement(name, filters)
        if slot.source == "institutions":
            pool = self.ctx.institutions
            return self._entity_draw(name, slot.source, pool, filters)
        pool = self.ctx.underlyings.get(slot.source)
        if pool is None:
            raise UnresolvedReference(
                f"{self.key}: slot {name!r} names entity set "
                f"{slot.source!r}, which does not exist"
            )
        live = tuple(e for e in pool if e.live_in(self.ctx.era_id.value))
        return self._entity_draw(name, slot.source, live, filters)

    def _entity_draw(
        self,
        name: str,
        source: str,
        pool: tuple[EntityRecord, ...],
        filters: dict,
    ) -> SlotFill:
        pinned = filters.get("id") or filters.get("underlying")
        if pinned:
            for entity in pool:
                if entity.id == pinned:
                    return SlotFill(name, "entity", source, entity.name, entity.id)
            raise UnresolvedReference(
                f"{self.key}: entity {pinned!r} is not in the {source!r} set"
            )
        drawn = self._drawn.setdefault(source, set())
        candidates = [e for e in pool if e.id not in drawn] or list(pool)
        if not candidates:
            raise UnresolvedReference(
                f"{self.key}: entity set {source!r} is empty for this render"
            )
        entity = self.rng.choice(candidates)
        drawn.add(entity.id)
        return SlotFill(name, "entity", source, entity.name, entity.id)

    def _grounding_pool(self, class_name: str) -> tuple[Composition, ...]:
        """The compositions an unpinned instrument slot may draw
        for a class: the class's grounding compositions — except
        GEN, whose instrument pool is the generic compositions
        (a generic form grounds gen alone, R-B12)."""
        if class_name == RiskClass.GEN.value:
            return self.ctx.inventory.generic_compositions(self.ctx.era_id)
        return self.ctx.inventory.grounding_for(RiskClass(class_name), self.ctx.era_id)

    def _instrument(self, name: str, filters: dict) -> SlotFill:
        ctx = self.ctx
        pinned = (
            filters.get("instrument") or filters.get("composition") or filters.get("id")
        )
        comp: Composition | None = None
        if pinned:
            comp = ctx.inventory.get(str(pinned))
        elif ctx.leg_instrument:
            candidate = ctx.inventory.get(ctx.leg_instrument)
            wanted = filters.get("class")
            if wanted is None or RiskClass(str(wanted)) in candidate.grounds:
                comp = candidate
        if comp is None and (
            ctx.expected_realizes is not None
            and ctx.expected_realizes.startswith("NONUSE")
            and ctx.leg_facts is not None
        ):
            # A NONUSE leg places no instrument and demands no
            # instrument fill (the membership discipline): its
            # prose names the representative form the composer
            # fixed the leg's facts for, and no composition is
            # drawn. Pinned form-source records resolve above, on
            # the pinned branch, untouched.
            facts = ctx.leg_facts
            return SlotFill(
                name, "entity", "instruments", facts.surface_form, facts.instrument
            )
        if comp is None:
            wanted = filters.get("class") or (
                ctx.leg_class.value if ctx.leg_class is not None else None
            )
            pool: tuple[Composition, ...] = ()
            if wanted:
                pool = self._grounding_pool(str(wanted))
            else:
                for class_name in self.record.classes:
                    pool += self._grounding_pool(class_name)
            drawn = self._drawn.setdefault("instruments", set())
            candidates = [c for c in pool if c.id not in drawn] or list(pool)
            if not candidates:
                raise UnattestedCrossing(
                    f"{self.key}: no attested composition for "
                    f"{wanted or self.record.classes} x {ctx.era_id.value} "
                    "fills this instrument slot"
                )
            comp = self.rng.choice(candidates)
            drawn.add(comp.id)
        if ctx.era_id not in comp.eras:
            raise UnattestedCrossing(
                f"{self.key}: composition {comp.id!r} is not attested "
                f"in era {ctx.era_id.value}"
            )
        return SlotFill(
            name, "entity", "instruments", ctx.surface_form(comp, self.rng), comp.id
        )

    def _pronouncement(self, name: str, filters: dict) -> SlotFill:
        pid = str(filters.get("id", ""))
        pron = self.ctx.pronouncements.get(pid)
        if pron is None:
            raise UnresolvedReference(
                f"{self.key}: pronouncement {pid!r} does not resolve"
            )
        if pid not in self.ctx.era.standards_citable:
            raise UnattestedCrossing(
                f"{self.key}: pronouncement {pid!r} is not citable in "
                f"era {self.ctx.era_id.value} (era register governs citation)"
            )
        field_name = str(filters.get("field", "number"))
        value = getattr(pron, field_name, "")
        if not value:
            raise UnresolvedReference(
                f"{self.key}: pronouncement {pid!r} carries no {field_name}"
            )
        return SlotFill(name, "entity", "pronouncements", str(value), pid)

    def _paradigm(self, name: str, slot: SlotSpec) -> SlotFill:
        lexeme, _, role = slot.source.partition(":")
        paradigm = self.ctx.paradigms.get(lexeme)
        if paradigm is None:
            raise UnresolvedReference(
                f"{self.key}: paradigm lexeme {lexeme!r} does not exist"
            )
        if role and role not in paradigm.roles:
            raise UnresolvedReference(
                f"{self.key}: paradigm {lexeme!r} has no role {role!r}"
            )
        form_name = str((slot.filters or {}).get("form", ""))
        if not form_name:
            form_name = self._agreement_form(paradigm, name)
        form = paradigm.form(form_name)
        return SlotFill(
            name, "paradigm", slot.source, form.text, f"{lexeme}:{form_name}"
        )

    def _subject(self) -> str:
        """The render's bound subject form: the subject fill where
        the record carries one (state and subjects-array fills both
        resolve coherently to it), else the persona's own form."""
        for fill in self.fills.values():
            if fill.slot == "subject" or fill.source in ("subject_form", "subjects"):
                return fill.value
        return self.ctx.persona.subject_form

    # The closed modal set a fixed-text governor may carry.
    _MODALS = frozenset(
        {"may", "might", "will", "would", "can", "could", "shall", "should", "must"}
    )
    # Fills whose presence governs the next verb's form: the
    # negation paradigms and the composer's auxiliary state values.
    # Do-negation takes the base form; a be form takes the
    # participle (passive); have takes the participle (perfect).
    _GOVERNORS = {
        "negate_do": "negated",
        "negate_be": "passive",
        "aux_do": "negated",
        "aux_be": "passive",
        "aux_be_past": "passive",
        "aux_have": "perfect",
    }

    def _governing_frame(self, slot_name: str) -> str:
        """The construction governing a paradigm slot, read off the
        record's own skeleton and the fills already resolved for
        this clause (resolution runs in skeleton order): the
        nearest governing signal before the slot — a modal, a
        negation or be/have auxiliary fill, an infinitive or
        passive fixed-text tail — or "plain" where the verb answers
        to the subject alone. A non-auxiliary verb fill spends the
        governance; a subject fill or a sentence boundary opens a
        new clause."""
        parts = re.split(r"\{(\w+)\}", self.record.skeleton)
        signal: str | None = None
        for i, part in enumerate(parts):
            if i % 2 == 1:
                if part == slot_name:
                    break
                fill = self.fills.get(part)
                if fill is None:
                    continue
                if fill.slot == "subject" or fill.source in (
                    "subject_form",
                    "subjects",
                ):
                    signal = None
                    continue
                if fill.kind == "paradigm":
                    governor = self._GOVERNORS.get(fill.source.partition(":")[0])
                    signal = governor if governor else None
                elif fill.kind == "state":
                    governor = self._GOVERNORS.get(fill.source)
                    if governor:
                        signal = governor
                continue
            text = part
            if "." in text or ";" in text:
                text = re.split(r"[.;]", text)[-1]
                signal = None
            words = re.findall(r"[a-z']+", text.lower())
            if not words:
                continue
            if words[-1] == "to":
                signal = "infinitive"
            elif words[-1] == "be":
                signal = "passive"
            elif any(word in self._MODALS for word in words):
                signal = "modal"
        return signal or "plain"

    def _agreement_form(self, paradigm: ParadigmRecord, slot_name: str) -> str:
        """A paradigm slot with no form filter is selected by
        construction: the governing frame first (a modal, negation,
        or infinitive construction takes the base form; a passive
        or perfect construction takes the past form), else the
        bound subject (first-person plural against third-person
        singular, in each lexeme class's own form names). The
        selected form is the only candidate: where the paradigm
        carries no attested form of that name, the caller's form()
        lookup refuses with UnattestedCrossing — agreement is
        never approximated by a neighbouring form."""
        frame = self._governing_frame(slot_name)
        if frame in ("modal", "negated", "infinitive"):
            return "base"
        if frame in ("passive", "perfect"):
            return "past"
        first_plural = self._subject() == "we"
        if paradigm.lexeme == "negate_be":
            return "plural" if first_plural else "present"
        if paradigm.lexeme == "negate_do":
            return "present" if first_plural else "third_singular"
        return "base" if first_plural else "third_singular"

    def _state(self, name: str, slot: SlotSpec) -> SlotFill:
        ctx = self.ctx
        facts = ctx.leg_facts
        if slot.source == "position_form" and facts is not None:
            return SlotFill(name, "state", slot.source, facts.position_form, "position")
        if slot.source == "notional" and facts is not None:
            return SlotFill(name, "state", slot.source, facts.notional, "position")
        if slot.source == "maturity_date" and facts is not None:
            return SlotFill(name, "state", slot.source, facts.maturity_date, "position")
        value = ctx.state_values.get(name) or ctx.state_values.get(slot.source)
        if value is None:
            raise UnresolvedReference(
                f"{self.key}: state field {slot.source!r} is unbound "
                f"for slot {name!r} in this render"
            )
        return SlotFill(name, "state", slot.source, value)

    def _era(self, name: str, slot: SlotSpec) -> SlotFill:
        era = self.ctx.era
        if slot.source == "table_placement":
            return SlotFill(name, "era", slot.source, era.table_placement)
        values = getattr(era, slot.source, ())
        if slot.source == "standards_citable":
            if not values:
                raise UnresolvedReference(
                    f"{self.key}: era {era.id.value} cites no standards"
                )
            pid = self.rng.choice(values)
            pron = self.ctx.pronouncements.get(pid)
            if pron is None:
                raise UnresolvedReference(
                    f"{self.key}: citable pronouncement {pid!r} does not resolve"
                )
            return SlotFill(name, "era", slot.source, pron.number, pid)
        if not values:
            raise UnresolvedReference(
                f"{self.key}: era {era.id.value} carries no {slot.source} forms"
            )
        return SlotFill(name, "era", slot.source, self.rng.choice(values))

    def _derived(self, name: str, slot: SlotSpec) -> SlotFill:
        if slot.source == "ticker_from_name":
            return SlotFill(
                name,
                "derived",
                slot.source,
                names.derive_ticker(self.ctx.persona.name),
                "persona_name",
            )
        if slot.source == "grouped_instruments":
            if self.ctx.grouped_rows is None:
                raise UnresolvedReference(
                    f"{self.key}: the grouped_instruments derivation is "
                    "bound by the table engine only"
                )
            return SlotFill(name, "derived", slot.source, self.ctx.grouped_rows)
        raise UnresolvedReference(
            f"{self.key}: derivation {slot.source!r} is not registered"
        )

    def _list(self, name: str, slot: SlotSpec) -> SlotFill:
        ctx = self.ctx
        pattern_id = ctx.list_pattern_override or slot.source
        pattern = ctx.patterns.get(pattern_id)
        if pattern is None:
            raise UnresolvedReference(
                f"{self.key}: list slot names pattern {pattern_id!r}, "
                "which is not an intents/patterns record"
            )
        if pattern.kind == "generic-glue":
            pairs, text, distribution = self._glue_list(pattern_id)
        else:
            pairs, text, distribution = self._placed_list(pattern_id)
        self.proofs.append(
            ListSlotProof(pattern=pattern_id, pairs=pairs, distribution=distribution)
        )
        return SlotFill(name, "list", slot.source, text, pattern_id)

    def _standing_pairs(self) -> tuple[tuple[str, str], ...]:
        """The placed pairs that stand as positions in the record:
        GEN legs place none (state.py's rule — a gen truth is not a
        position), so list proofs claim only the standing pairs."""
        return tuple(p for p in self.ctx.placed if p[0] != RiskClass.GEN.value)

    def _placed_list(
        self, pattern_id: str
    ) -> tuple[tuple[tuple[str, str], ...], str, str]:
        placed = self._standing_pairs()
        if len(placed) < 2:
            raise Refusal(
                f"{self.key}: a compounded list under pattern "
                f"{pattern_id!r} needs at least two placed positions "
                f"to name, has {len(placed)}"
            )
        comps = [self.ctx.inventory.get(comp_id) for _, comp_id in placed]
        forms = [plural_form(c) for c in comps]
        # Distributed prefixing: the items' modifiers distribute
        # over one shared final head word ("interest rate, basis,
        # and commodity swaps") — the plan's compounded-list form.
        finals = [form.split()[-1] for form in forms]
        if len(set(finals)) == 1 and all(len(form.split()) > 1 for form in forms):
            modifiers = [" ".join(form.split()[:-1]) for form in forms]
            text = _join_list(modifiers) + f" {finals[0]}"
            return placed, text, "distributed-prefixing"
        return placed, _join_list(forms), "per-item"

    def _glue_list(
        self, pattern_id: str
    ) -> tuple[tuple[tuple[str, str], ...], str, str]:
        ctx = self.ctx
        generic_ids = {c.id for c in ctx.inventory.generic_compositions(ctx.era_id)}
        pairs = tuple(p for p in self._standing_pairs() if p[1] in generic_ids)
        if not pairs:
            raise Refusal(
                f"{self.key}: the glue list under pattern {pattern_id!r} "
                "has no standing generic instrument to name — the "
                "assignment leg is the composer's to place"
            )
        comps = [ctx.inventory.get(comp_id) for _, comp_id in pairs]
        text = _join_list([plural_form(c) for c in comps])
        return pairs, text, "glue-assignment"


def _join_list(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


# Slot-boundary seam discipline: a fill and the fixed text it meets
# can carry the same standalone word on both sides of the boundary
# (a skeleton segment ending "the" before a fill opening "the
# Company's…"; an index fill ending "rate" before a fixed span
# opening "rate falls…"). Composed naively the seam reads as a
# doubled token — a collapsed form. The composition drops the
# duplicated word once, from the fill at a start seam and from the
# fixed text at an end seam. A token counts only standing alone:
# hyphen-joined forms ("zero-premium" against a "Premium…" fill)
# are attested names, never seams.
_TOKEN_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def _trailing_token(text: str) -> str | None:
    match = re.search(r"([A-Za-z]+(?:'[A-Za-z]+)?)\s*$", text)
    if match is None:
        return None
    if match.start(1) > 0 and not text[match.start(1) - 1].isspace():
        return None
    return match.group(1)


def _leading_token(text: str) -> str | None:
    match = re.match(r"\s*([A-Za-z]+(?:'[A-Za-z]+)?)", text)
    if match is None:
        return None
    end = match.end(1)
    if end < len(text) and (text[end].isalpha() or text[end] == "-"):
        return None
    return match.group(1)


def _assemble_text(skeleton: str, fills: dict[str, SlotFill]) -> str:
    """Substitute the resolved fills into the skeleton, resolving
    the doubled-token seam at each slot boundary."""
    parts = re.split(r"\{(\w+)\}", skeleton)
    text = parts[0]
    for i in range(1, len(parts), 2):
        fill = fills[parts[i]].value
        following = parts[i + 1]
        lead = _leading_token(fill)
        if lead is not None and (_trailing_token(text) or "").lower() == lead.lower():
            stripped = re.sub(r"^[A-Za-z]+(?:'[A-Za-z]+)?\s+", "", fill, count=1)
            if stripped:
                fill = stripped
        trail = _trailing_token(fill)
        if (
            trail is not None
            and (_leading_token(following) or "").lower() == trail.lower()
        ):
            if following[:1].isspace():
                following = re.sub(
                    r"^\s*[A-Za-z]+(?:'[A-Za-z]+)?", "", following, count=1
                )
            else:
                following = re.sub(
                    r"^[A-Za-z]+(?:'[A-Za-z]+)?\s?", "", following, count=1
                )
        text += fill + following
    return text


def _leaf_shapes(
    record: TemplateRecord,
    key: str,
    text: str,
    fills: tuple[SlotFill, ...],
) -> tuple[LeafShape, ...]:
    shapes: list[LeafShape] = []

    def shape(kind: str, **kwargs: str | int | None) -> LeafShape:
        return LeafShape(
            kind=kind, record=key, classes=record.classes, eras=record.eras, **kwargs
        )

    for span in record.fixed_spans:
        if span.reason in PHRASE_REASONS and len(span.text.split()) >= 2:
            shapes.append(shape("phrase", text=span.text))
    instruments = [f for f in fills if f.kind == "entity" and f.source == "instruments"]
    for fill in instruments:
        shapes.append(shape("term", text=fill.value))
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    for fill in instruments:
        for sentence in sentences:
            tokens = sentence.replace(",", " ").split()
            lowered = [t.lower().strip(".") for t in tokens]
            needle = fill.value.lower().split()
            start = _find_run(lowered, needle)
            if start is None:
                continue
            partners = [f.value for f in fills if f.kind == "paradigm"]
            partners += [a for a in NEAR_ANCHORS if a in sentence.lower()]
            for partner in partners:
                at = _find_run(lowered, partner.lower().split())
                if at is None or at == start:
                    continue
                distance = abs(at - start)
                width = next((w for w in sorted(WIDTHS) if w >= distance), None)
                if width is not None:
                    shapes.append(
                        shape(kind="near", a=fill.value, b=partner, width=width)
                    )
    return tuple(shapes)


def _find_run(tokens: list[str], needle: list[str]) -> int | None:
    if not needle:
        return None
    for i in range(len(tokens) - len(needle) + 1):
        if tokens[i : i + len(needle)] == needle:
            return i
    return None


def render(
    record: TemplateRecord, key: str, ctx: RenderContext, rng: random.Random
) -> RenderResult:
    """Render one template record through the one engine. The
    composer's expected realization is checked against the record's
    `realizes`/`grounds` before any slot resolves: a record asked
    to realize what it does not declare is a CategoryMismatch."""
    if (
        ctx.expected_realizes is not None
        and ctx.expected_realizes not in record.realizes
    ):
        raise CategoryMismatch(
            f"{key}: record realizes {list(record.realizes)}, not "
            f"{ctx.expected_realizes!r} — a record is never asked to "
            "realize a leg its declares do not cover"
        )
    if ctx.era_id.value not in record.eras:
        raise UnattestedCrossing(
            f"{key}: record is not attested in era {ctx.era_id.value}"
        )
    resolver = _Resolver(record, key, ctx, rng)
    ordered: list[str] = []
    for match in re.finditer(r"\{(\w+)\}", record.skeleton):
        if match.group(1) not in ordered:
            ordered.append(match.group(1))
    for slot_name in ordered:
        slot = record.slots.get(slot_name)
        if slot is None:
            raise UnresolvedReference(
                f"{key}: skeleton names slot {slot_name!r} with no slot spec"
            )
        resolver.resolve(slot_name, slot)
    text = _assemble_text(record.skeleton, resolver.fills)
    fills = tuple(resolver.fills[slot_name] for slot_name in ordered)
    return RenderResult(
        text=text,
        record_key=key,
        fills=fills,
        leaf_shapes=_leaf_shapes(record, key, text, fills),
        list_proofs=tuple(resolver.proofs),
    )
