"""The composition inventory (spec §4.3, Intent 2's one home).

Loads instrument entities through entities.py, enforces attestation
on every composition and compound cell, and serves composition draws.
The only module that may answer what instruments a persona may hold,
in a class, in an era. There is no crossing operation anywhere in the
package that combines a modifier and a head not joined by a cell.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

from generator2 import entities
from generator2.contracts import EraId, RiskClass
from generator2.records import Provenance, Refusal, UnattestedCrossing

# Exotic mechanisms (M12) are combination-only context values: they
# describe a complex and never ground a class alone.
MECHANISMS = frozenset(
    {
        "barrier",
        "lookback",
        "binary",
        "digital",
        "knock-in",
        "knock-out",
        "range accrual",
    }
)

# Excluded as instruments (census §3): a yield differential carried
# as a position has no fixture attestation. The spread *context* on
# an attested IR composition is a different, attested thing.
EXCLUDED_HEADS = frozenset({"interest rate spread"})

# The instrument naming grammar: a record declares the underlyings/
# axis that may name it and the prefix forms it realizes in. A
# prefixed name is a realization of the ONE record with fills drawn
# from the underlying entity records — never a separate record.
PREFIX_FORMS = frozenset({"single", "pair", "basket"})
BASKET_MIN = 3
_FORM_MIN_FILLS = {"single": 1, "pair": 2, "basket": BASKET_MIN}


@dataclass(frozen=True)
class CompoundCell:
    """An attested compound: modifier x head x class x era x
    attestation — a cell exists only with all five."""

    modifier: str
    head: str
    risk_class: RiskClass
    era: EraId
    attestation: Provenance

    @classmethod
    def from_dict(cls, raw: dict) -> CompoundCell:
        missing = [
            field
            for field in ("modifier", "head", "class", "era", "attestation")
            if not raw.get(field)
        ]
        if missing:
            raise UnattestedCrossing(
                f"compound cell lacks {missing}: a cell exists only "
                "with modifier, head, class, era, and attestation"
            )
        return cls(
            modifier=str(raw["modifier"]),
            head=str(raw["head"]),
            risk_class=RiskClass(raw["class"]),
            era=EraId(raw["era"]),
            attestation=Provenance.from_dict(raw["attestation"]),
        )


@dataclass(frozen=True)
class Composition:
    id: str
    # None for a generic record (instruments/generic.json): a bare
    # form carrying no class, classed at realization by surrounding
    # class context or grounding gen alone (R-B12).
    risk_class: RiskClass | None
    head: str
    surface_forms: tuple[str, ...]
    eras: tuple[EraId, ...]
    attestation: Provenance
    # The classes one realization grounds. Ordinarily just the
    # record's own class; a cross-class record (the CCIRS form)
    # declares its double-grounding on the record itself.
    grounds: tuple[RiskClass, ...] = ()
    # The naming grammar: the underlyings/ axis that may prefix this
    # record's name, and the prefix forms (single / pair / basket).
    prefix_axis: str | None = None
    prefix_forms: tuple[str, ...] = ()
    side_default: str | None = None
    may_alias: bool = False
    compounds: tuple[CompoundCell, ...] = ()
    mechanisms: tuple[str, ...] = ()
    underlying: str | None = None
    crypto: bool = False

    @classmethod
    def from_dict(cls, raw: dict, *, file_class: str) -> Composition:
        declared = str(raw.get("class", ""))
        grounds = tuple(RiskClass(g) for g in raw.get("grounds", ()))
        if file_class == "generic":
            if declared:
                raise Refusal(
                    f"generic composition {raw.get('id')!r} declares "
                    f"class {declared!r}: a generic record carries no "
                    "class — classing is proved at realization by "
                    "surrounding class context, or it grounds gen alone"
                )
        elif file_class == "cross-class":
            if len(grounds) < 2:
                raise Refusal(
                    f"composition {raw.get('id')!r} is filed as "
                    "cross-class but declares fewer than two grounded "
                    "classes on the record"
                )
            if RiskClass(declared) not in grounds:
                raise Refusal(
                    f"composition {raw.get('id')!r}: its primary class "
                    "must be one of its grounded classes"
                )
        elif declared != file_class:
            raise Refusal(
                f"composition {raw.get('id')!r} declares class "
                f"{declared!r} but is filed under {file_class!r}: "
                "classing is by underlying, and the record files "
                "under its own class"
            )
        head = str(raw.get("head", ""))
        if head in EXCLUDED_HEADS:
            raise Refusal(
                f"composition {raw.get('id')!r}: {head!r} is excluded "
                "as an instrument (census §3 nonsense class 2)"
            )
        eras = tuple(EraId(e) for e in raw.get("eras", ()))
        if not eras:
            raise UnattestedCrossing(
                f"composition {raw.get('id')!r} carries no era attestation"
            )
        prefix_forms = tuple(raw.get("prefix_forms", ()))
        if prefix_forms and not raw.get("prefix_axis"):
            raise Refusal(
                f"composition {raw.get('id')!r} declares prefix forms "
                "without a prefix axis"
            )
        unknown_forms = set(prefix_forms) - PREFIX_FORMS
        if unknown_forms:
            raise Refusal(
                f"composition {raw.get('id')!r} declares unknown "
                f"prefix forms {sorted(unknown_forms)}"
            )
        if head in MECHANISMS and not raw.get("underlying"):
            raise Refusal(
                f"composition {raw.get('id')!r}: a mechanism alone "
                "never grounds a class (M12)"
            )
        return cls(
            id=str(raw["id"]),
            risk_class=RiskClass(declared) if declared else None,
            grounds=grounds or ((RiskClass(declared),) if declared else ()),
            prefix_axis=raw.get("prefix_axis"),
            prefix_forms=prefix_forms,
            head=head,
            surface_forms=tuple(raw.get("surface_forms", ())),
            eras=eras,
            attestation=Provenance.from_dict(raw.get("attestation", {})),
            side_default=raw.get("side_default"),
            may_alias=bool(raw.get("may_alias", False)),
            compounds=tuple(
                CompoundCell.from_dict(c) for c in raw.get("compounds", [])
            ),
            mechanisms=tuple(raw.get("mechanisms", ())),
            underlying=raw.get("underlying"),
            crypto=bool(raw.get("crypto", False)),
        )


class Inventory:
    """The loaded, attestation-checked composition set."""

    def __init__(
        self,
        compositions: tuple[Composition, ...],
        underlyings: dict[str, tuple[entities.EntityRecord, ...]] | None = None,
    ) -> None:
        self._compositions = compositions
        self._by_id = {c.id: c for c in compositions}
        self._underlyings = underlyings or {}

    def prefix_fills(
        self, composition: Composition, era: EraId
    ) -> tuple[entities.EntityRecord, ...]:
        """The axis fills live in an era: every prefix fill resolves
        to an underlying entity live in the record's era (the axis
        fill set is era-gated)."""
        if composition.prefix_axis is None:
            return ()
        return tuple(
            record
            for record in self._underlyings.get(composition.prefix_axis, ())
            if record.live_in(era.value)
        )

    def draw_prefix(
        self,
        rng: random.Random,
        composition: Composition,
        era: EraId,
        form: str,
    ) -> tuple[entities.EntityRecord, ...]:
        """Draw a prefix realization: pair-form fills name two
        distinct fills of the axis; a basket names at least
        BASKET_MIN. An impossible draw is a refusal."""
        if form not in composition.prefix_forms:
            raise UnattestedCrossing(
                f"composition {composition.id!r} does not realize "
                f"the {form!r} prefix form"
            )
        fills = self.prefix_fills(composition, era)
        needed = _FORM_MIN_FILLS[form]
        if len(fills) < needed:
            raise UnattestedCrossing(
                f"composition {composition.id!r}: the {form!r} prefix "
                f"form needs {needed} live fills of "
                f"{composition.prefix_axis!r} in {era}, has {len(fills)}"
            )
        if form == "single":
            return (rng.choice(fills),)
        return tuple(rng.sample(fills, needed))

    def all(self) -> tuple[Composition, ...]:
        return self._compositions

    def get(self, composition_id: str) -> Composition:
        try:
            return self._by_id[composition_id]
        except KeyError:
            raise UnattestedCrossing(
                f"no composition {composition_id!r} in the inventory"
            ) from None

    def compositions_for(
        self, risk_class: RiskClass, era: EraId | None = None
    ) -> tuple[Composition, ...]:
        return tuple(
            c
            for c in self._compositions
            if c.risk_class is risk_class and (era is None or era in c.eras)
        )

    def generic_compositions(self, era: EraId | None = None) -> tuple[Composition, ...]:
        """The classless bare forms. A generic realization classes by
        its surrounding context at render, or grounds gen alone."""
        return tuple(
            c
            for c in self._compositions
            if c.risk_class is None and (era is None or era in c.eras)
        )

    def grounding_for(
        self, risk_class: RiskClass, era: EraId | None = None
    ) -> tuple[Composition, ...]:
        """Compositions whose realization grounds this class —
        includes cross-class records (the CCIRS form grounds fx + ir
        from one record)."""
        return tuple(
            c
            for c in self._compositions
            if risk_class in c.grounds and (era is None or era in c.eras)
        )

    def compound(
        self, modifier: str, head: str, risk_class: RiskClass, era: EraId
    ) -> CompoundCell:
        """The only compound seam: a modifier x head pair not joined
        by an attested cell for this class x era is refused."""
        for comp in self._compositions:
            for cell in comp.compounds:
                if (
                    cell.modifier == modifier
                    and cell.head == head
                    and cell.risk_class is risk_class
                    and cell.era is era
                ):
                    return cell
        raise UnattestedCrossing(
            f"no attested compound cell for {modifier!r} x {head!r} "
            f"in {risk_class} x {era}"
        )

    def draw(
        self, rng: random.Random, risk_class: RiskClass, era: EraId
    ) -> Composition:
        pool = self.compositions_for(risk_class, era)
        if not pool:
            raise UnattestedCrossing(
                f"no attested compositions for {risk_class} x {era}"
            )
        return rng.choice(pool)


def _check_prefix_grammar(
    compositions: list[Composition],
    underlyings: dict[str, tuple[entities.EntityRecord, ...]],
) -> None:
    """The naming grammar's load-time checks: (a) every declared
    prefix form has enough live fills in every era the record
    attests; (c) no record exists whose only distinction from
    another is a prefix fill."""
    fill_tokens: set[str] = set()
    for records in underlyings.values():
        for record in records:
            fill_tokens.add(record.name.lower())
            if record.code:
                fill_tokens.add(record.code.lower())
            fill_tokens.update(a.lower() for a in record.adjectives)
    heads = {c.head.lower(): c for c in compositions}
    for comp in compositions:
        if comp.prefix_axis is not None:
            if comp.prefix_axis not in underlyings:
                raise Refusal(
                    f"composition {comp.id!r} names prefix axis "
                    f"{comp.prefix_axis!r}, which is not an underlyings set"
                )
            probe = Inventory(tuple(compositions), underlyings)
            for era in comp.eras:
                live = probe.prefix_fills(comp, era)
                for form in comp.prefix_forms:
                    if len(live) < _FORM_MIN_FILLS[form]:
                        raise UnattestedCrossing(
                            f"composition {comp.id!r}: prefix form "
                            f"{form!r} has only {len(live)} live "
                            f"{comp.prefix_axis!r} fills in {era}"
                        )
        for form_text in (comp.head, *comp.surface_forms):
            lowered = form_text.lower()
            for token in fill_tokens:
                if lowered.startswith(token + " "):
                    remainder = lowered[len(token) + 1 :]
                    if remainder in heads and heads[remainder] is not comp:
                        raise Refusal(
                            f"composition {comp.id!r} ({form_text!r}) "
                            f"differs from {heads[remainder].id!r} only "
                            "by a prefix fill: a prefixed name is a "
                            "realization of the one record, never a "
                            "separate record"
                        )


def load_inventory(
    root: Path | None = None,
    underlyings_root: Path | None = None,
) -> Inventory:
    compositions: list[Composition] = []
    seen: set[str] = set()
    for file_class, raw_records in entities.instrument_records(root).items():
        for raw in raw_records:
            comp = Composition.from_dict(raw, file_class=file_class)
            if comp.id in seen:
                raise Refusal(f"duplicate composition {comp.id!r}")
            seen.add(comp.id)
            compositions.append(comp)
    underlyings = entities.load_underlyings(underlyings_root)
    _check_prefix_grammar(compositions, underlyings)
    return Inventory(tuple(sorted(compositions, key=lambda c: c.id)), underlyings)
