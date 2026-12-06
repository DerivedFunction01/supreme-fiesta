"""The recovered template stock renderer (step 6h).

The old2 generator's literal sentence templates — filing-derived
prose seeded from real filings — ride on the frame families as
variant records (`derivative_user.apps.generator2.inventory.StockVariant`). This module
is their one drawing surface: given a family (and, for class
sections, the class and position kind), it draws a variant whose
slots it can fill, and fills them from the composer's state —
placed instruments, class data, the era's date — never from a
second draw against the prose. A variant naming a `pending_slot`
is carried in the data and never drawn here.

Slot fills are values, not crossings, except `{verb}`: the record
names its lexemes and a paradigm slot, and the form is placed
through the paradigm engine, so the stock inherits the
attested-inflection rule. Clause slots (result, designation,
composition, maturity, interest-rate, gain/loss) draw from the
recovered clause pools in `data/slots.json` and are formatted with
the same value map, one level deep — old2's clause composition,
with every pool carried as data.

Atomic mode (step 6n): `stock_sentence(..., atomic=True)` draws
only variants whose atomization record in `derivative_user.apps.generator2.atoms` is
decomposed, and renders the variant's recorded skeleton through
the same value map — each atom resolved by kind from the
composer's state (its subject, its placed instruments, its era
date), the `{verb}` atom placed through the paradigm engine as
in whole-template mode. The non-decomposable remainder (pending
variants, fixed text) keeps the whole-template draw.
"""

from __future__ import annotations

import json
import random
import re

from derivative_user.apps.generator2 import atoms, names
from derivative_user.apps.generator2.contracts import (
    LengthBand,
    PositionKind,
    RiskClass,
)
from derivative_user.apps.generator2.inventory import (
    STOCK_SLOTS,
    StockVariant,
    load_commodity_catalog,
    load_frame_families,
)
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))
_FAMILIES = load_frame_families()
_CATALOG = load_commodity_catalog()
_ATOMS = atoms.load_atoms()

_FIELD_RE = re.compile(r"\{([a-z_0-9]+)\}")


def _drawable_pool(key: str) -> list[str]:
    """A slots pool's members the value map can fully fill.

    A pool member naming a slot outside the renderer's vocabulary
    stays in the data (carried) and is not drawn — the pending
    discipline, one level down.
    """
    return [text for text in _SLOTS[key] if set(_FIELD_RE.findall(text)) <= STOCK_SLOTS]


_CLAUSE_POOLS = {
    "result_phrases": _drawable_pool("result_phrases"),
    "designation_clauses": _drawable_pool("designation_clauses"),
    "composition_clauses": _drawable_pool("composition_clauses"),
    "maturity_clauses": _drawable_pool("maturity_clauses"),
    "interest_rate_clauses": _drawable_pool("interest_rate_clauses"),
    "gain_loss_phrases": _drawable_pool("gain_loss_phrases"),
    "time_prefixes": _drawable_pool("time_prefixes"),
}

# Slots that only a class section can fill.
_CLASS_SLOTS = {
    "instrument",
    "instrument_plural",
    "generic_plural",
    "exposure",
    "purpose",
    "market_variable",
    "commodity",
    "category_risk_phrase",
}

# List-drawn slots: slot name -> the slots.json list that feeds it.
_LIST_SLOTS = {
    "time_prefix": "time_prefixes",
    "sec_form": "sec_forms",
    "amount_prefix": "amount_prefixes",
    "amount_connector": "amount_connectors",
    "issuer": "issuers",
    "geography": "geography",
    "state_descriptor": "state_descriptors",
    "mitigation_verb": "mitigation_verbs",
    "mitigation_verb_ing": "mitigation_verbs_ing",
    "risk_action_verb": "risk_action_verbs",
    "financial_outcome_verb": "financial_outcome_verbs",
    "debt_type": "debt_types",
    "ir_term": "ir_terms",
    "rate_term": "ir_terms",
    "risk_term": "risk_terms",
    "frequency": "frequencies",
    "currency": "currencies",
    "industry": "industries",
    "litigation_example": "litigation_examples",
}

# Clause slots: drawn from a pool and formatted with the same map.
_CLAUSE_SLOTS = {
    "result_clause": "result_phrases",
    "hedge_designation_clause": "designation_clauses",
    "composition_clause": "composition_clauses",
    "maturity_clause": "maturity_clauses",
    "interest_rate_clause": "interest_rate_clauses",
    "gain_loss": "gain_loss_phrases",
}

_FIELD = re.compile(r"\{([a-z_0-9]+)\}")


def _article(noun_phrase: str) -> str:
    return "an" if noun_phrase[0].lower() in "aeiou" else "a"


_EMPTY_CLAUSE_SLOTS = {
    slot for slot, key in _CLAUSE_SLOTS.items() if not _CLAUSE_POOLS[key]
}
_PLACEMENT_SLOTS = {"instrument", "instrument_plural", "unit"}


class _NotDrawable(Exception):
    """A drawn variant needs state this context does not stand."""


def drawable_variants(
    family_id: str, cls: RiskClass | None = None, *, atomic: bool = False
) -> list[StockVariant]:
    """The family's variants the renderer can draw in this context.

    In atomic mode, only variants whose atomization record is
    decomposed are drawable — the named remainder keeps the
    whole-template draw.
    """
    family = _FAMILIES[family_id]
    drawable = []
    for index, variant in enumerate(family.variants):
        if variant.pending_slot:
            continue
        if variant.classes and (cls is None or cls not in variant.classes):
            continue
        if cls is None and _CLASS_SLOTS.intersection(variant.slots):
            continue
        if _EMPTY_CLAUSE_SLOTS.intersection(variant.slots):
            continue
        if atomic:
            record = _ATOMS.get(f"frames:{family_id}:{index}")
            if record is None or record.status != atoms.DECOMPOSED:
                continue
        drawable.append(variant)
    return drawable


class _Values:
    """Lazy, memoized slot values for one stock sentence."""

    def __init__(self, c, cls, kind, variant) -> None:
        self.c = c
        self.cls = cls
        self.kind = kind if kind is not None else PositionKind.HELD
        self.variant = variant
        self.cache: dict[str, str] = {}
        self.depth = 0
        # All stock-local draws ride the composer's stock stream, so
        # the recovered stock never shifts the main seeded stream
        # the established panels and occurrence tests price against.
        self.rng: random.Random = c.stock_rng

    def __getitem__(self, slot: str) -> str:
        if slot not in self.cache:
            self.cache[slot] = self._build(slot)
        return self.cache[slot]

    def _placed(self):
        """The first already-placed composition for the class.

        The stock never places instruments as a side effect of a
        sentence: a variant needing an instrument the section has
        not placed is not drawable in that section.
        """
        placed = self.c._placed.get(self.cls) if self.cls is not None else None
        if not placed:
            raise _NotDrawable(f"no placed instrument for {self.cls}")
        return placed[0]

    def _notional(self) -> str:
        return f"${self.rng.randint(5, 950)} million"

    def _build(self, slot: str) -> str:
        c, cls = self.c, self.cls
        rng = self.rng
        if slot == "subject":
            return c.company
        if slot == "possessive":
            return c.possessive(c.company)
        if slot in ("company_other", "company_other2"):
            other = names.draw_company_name(rng)
            return other if other != c.company else names.draw_company_name(rng)
        if slot == "price_str" or slot == "price_str2":
            return f"${rng.randint(1, 200)}.{rng.randint(0, 99):02d}"
        if slot == "maturity_year":
            return str(c.year + rng.randint(1, 10))
        if slot == "quarter":
            return rng.choice(["first", "second", "third", "fourth"])
        if slot == "next_year":
            return str(c.year + 1)
        if slot == "prev2_year":
            return str(c.year - 2)
        if slot == "large_int":
            return f"{rng.randint(100, 9999):,}"
        if slot == "short_int":
            return str(rng.randint(1, 90))
        if slot == "level_num":
            return rng.choice(["1", "2", "3"])
        if slot == "unit":
            units = self._placed().units
            return rng.choice(list(units)) if units else "units"
        if slot == "standard":
            return rng.choice(_SLOTS["standards_by_era"][c.request.era.value])
        if slot == "article":
            return _article(self["instrument"])
        if slot == "instrument":
            return self._placed().phrase()
        if slot == "instrument_plural":
            return self._placed().plural()
        if slot == "generic_plural":
            return c.class_data(cls)["generic_plural"]
        if slot == "exposure":
            return c.exposure_phrase(cls, self.kind)
        if slot == "purpose":
            return rng.choice(c.class_data(cls)["purposes"])
        if slot == "market_variable":
            return c.class_data(cls)["market_variable"]
        if slot == "category_risk_phrase":
            return c.class_data(cls)["exposure"]
        if slot == "commodity":
            return rng.choice(sorted(_CATALOG))
        if slot == "notional":
            return self._notional()
        if slot == "notional_prior":
            return self._notional()
        if slot == "percentage":
            return str(rng.randint(1, 60))
        if slot == "percentage2":
            return str(rng.randint(1, 60))
        if slot == "share_count":
            return f"{rng.randint(10, 950) * 1000:,}"
        if slot == "shares_str":
            return f"{self['share_count']} shares"
        if slot == "date":
            return c.date
        if slot == "year":
            return str(c.year)
        if slot == "year_prior":
            return str(c.year - rng.randint(1, 3))
        if slot == "month":
            return c.date.split()[0]
        if slot == "day":
            return c.date.split()[1].rstrip(",")
        if slot == "industry" and c.persona is not None:
            return c.persona.industry
        if slot == "counterparty":
            return rng.choice(_SLOTS["counterparties"])
        if slot == "verb":
            return self._verb()
        if slot == "fl_topic":
            return ", ".join(rng.sample(_SLOTS["fl_topics"], 3))
        if slot == "fl_word":
            words = rng.sample(_SLOTS["fl_words"], 4)
            return ", ".join(f'"{w}"' for w in words)
        if slot == "small_int":
            return str(rng.randint(2, 50))
        if slot == "time_prefix":
            return self._format(rng.choice(_CLAUSE_POOLS["time_prefixes"]))
        if slot in _LIST_SLOTS:
            return rng.choice(_SLOTS[_LIST_SLOTS[slot]])
        if slot in _CLAUSE_SLOTS:
            return self._format(rng.choice(_CLAUSE_POOLS[_CLAUSE_SLOTS[slot]]))
        raise KeyError(f"no value builder for slot {slot!r}")

    def _verb(self) -> str:
        lexemes = self.variant.verb_lexemes or ("enter", "hold", "use")
        lexeme = self.rng.choice(list(lexemes))
        slot = self.variant.verb_slot or "past"
        if slot == "present":
            return self.c.engine.inflect(lexeme, tense="present", subject_plural=False)
        return self.c.engine.place(lexeme, slot)

    def _format(self, text: str) -> str:
        if self.depth >= 2:
            return text
        self.depth += 1
        try:
            return _FIELD.sub(lambda m: self[m.group(1)], text)
        finally:
            self.depth -= 1


def _atomic_text(c, family_id: str, cls, kind, variant) -> str:
    """Render one variant through its recorded atom skeleton.

    The resolver is the same value map the whole-template form
    formats with — the composer's state, atom by atom — so the
    `{verb}` atom is placed through the paradigm engine and a
    class atom reads the placed instruments, exactly as the
    whole-template fill does.
    """
    family = _FAMILIES[family_id]
    index = family.variants.index(variant)
    record = _ATOMS[f"frames:{family_id}:{index}"]
    values = _Values(c, cls, kind, variant)
    return atoms.render_skeleton(record.skeleton, lambda name, _kind: values[name])


def stock_sentence(
    c, family_id: str, cls=None, kind=None, *, atomic: bool = False
) -> str:
    """Draw and fill one recovered template from a frame family.

    With `atomic=True`, the draw is restricted to decomposed
    variants and the fill renders the recorded atom skeleton
    (step 6n); the whole-template form otherwise stands.
    """
    pool = drawable_variants(family_id, cls, atomic=atomic)
    if not pool:
        raise ValueError(
            f"frame family {family_id!r} has no drawable stock variant for class {cls}"
        )
    order = list(pool)
    c.stock_rng.shuffle(order)
    for variant in order:
        try:
            if atomic:
                return _atomic_text(c, family_id, cls, kind, variant)
            return _Values(c, cls, kind, variant)._format(variant.text)
        except _NotDrawable:
            continue
    raise ValueError(
        f"frame family {family_id!r} has no stock variant drawable"
        f" against the placed state for class {cls}"
    )


# The position kind whose class section a stock sentence joins, and
# the family it draws from (the section's primary family).
_PRIMARY_FAMILY = {
    PositionKind.HELD: "position",
    PositionKind.DESIGNATED: "designation",
    PositionKind.NONUSE: "nonuse",
    PositionKind.MENTION_ONLY: "mention",
    PositionKind.EXITED: "exit",
}


def class_stock_step(c, cls: RiskClass, kind: PositionKind, band: LengthBand):
    """The (family, builder) step adding a stock sentence to a class
    section, or None where the family's stock does not reach."""
    if band is LengthBand.SHORT:
        return None
    family_id = _PRIMARY_FAMILY.get(kind)
    if family_id is None:
        return None
    pool = drawable_variants(family_id, cls)
    placed = c._placed.get(cls)
    if not placed:
        pool = [v for v in pool if not _PLACEMENT_SLOTS.intersection(v.slots)]
    if not pool:
        return None
    return (family_id, lambda: stock_sentence(c, family_id, cls, kind))
