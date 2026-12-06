"""Inventory classes for the generator2 revival.

The design names which inventories are classes and why: an
inventory is a class when per-item rules operate on its records.
Verb paradigms are a class in `derivative_user.apps.generator2.paradigms` (crossing
rules per lexeme). This module carries the other three:

- `Composition` — an instrument composition is a base crossed with
  class context under the tagger's inherited composition form.
  Its rules are suffix protection (the base is the trailing noun
  and is never rendered bare, without its context anchor) and
  class anchoring (a composition renders only under its own risk
  class's anchor). A record whose display drops the anchor or the
  protected base fails to load — the bare "foreign exchange
  future" form of the old2 defect account is unrepresentable here.
- `ExposureComposition` — a persona's exposure composition keys
  resolve to the hedged items a class can hold; each record
  carries the roles (position kinds) the exposure can pair with,
  so a forecasted-transaction exposure is never realized as a
  held-item frame.
- `FrameFamily` — a frame family carries era availability,
  statement-location placement, and role restrictions (the rev2
  modal-bare ban binds per role); the generation core checks the
  record before a family's builder may run, so a frame cannot
  leak into an era, location, or role its record excludes.

Closed reference lists (currencies, commodities and units,
months, subject forms) carry no per-item behavior and stay data,
in `data/slots.json`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    PositionKind,
    RiskClass,
    StatementLocation,
)

DATA_DIR = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Composition:
    """One instrument composition: base crossed with class context.

    CP records keyed to a commodity carry that commodity's units
    and cost types: the old2 lookup trio
    (`get_units_for_commodity`, `get_cost_types_for_commodity`)
    stated a real constraint — a commodity carries only its own
    units — and the matrix makes it a rule on this class rather
    than a lookup. A realization naming a unit outside the
    record's set fails through `check_unit`.
    """

    key: str
    risk_class: RiskClass
    base: str  # trailing noun, suffix-protected
    context: str  # class anchor the rendering must carry
    display: str
    display_plural: str
    commodity: str = ""
    units: tuple[str, ...] = ()
    cost_types: tuple[str, ...] = ()
    # Battery shape (port map): every record carries its attestation
    # provenance — the merged pools this record survived from.
    sources: tuple[str, ...] = ()
    crypto: bool = False  # CP crypto-instrument: classes via cp.crypto
    eras: tuple[Era, ...] = ()  # era restriction; empty = all eras

    def __post_init__(self) -> None:
        if not self.display.endswith(self.base):
            raise ValueError(
                f"composition {self.key!r}: display {self.display!r} does "
                f"not end with its protected base {self.base!r}"
            )
        if self.context and self.context not in self.display:
            raise ValueError(
                f"composition {self.key!r}: display {self.display!r} "
                f"drops its class anchor {self.context!r}"
            )
        if self.display == self.base:
            raise ValueError(
                f"composition {self.key!r}: a bare base is not a "
                "composition — the anchor is the composition"
            )

    def phrase(self) -> str:
        return self.display

    def plural(self) -> str:
        return self.display_plural

    def check_unit(self, unit: str) -> str:
        """Return `unit` if this composition may carry it, else raise."""
        if self.units and unit not in self.units:
            raise ValueError(
                f"composition {self.key!r} ({self.commodity}) does not "
                f"carry unit {unit!r}; its units are {list(self.units)}"
            )
        return unit


@dataclass(frozen=True)
class CompoundContext:
    """One compound/modifier context from the generator grid.

    Combination-only by construction (matrix M12, the FEATURES
    principle): a compound context describes a complex — barrier,
    lookback, zero-cost, a pay-leg prefix — and grounds no class
    alone. The record therefore carries no risk class and no
    standalone display; it can only combine with a composition
    whose base matches its head base, through `combine`.
    """

    cell: str
    family: str
    modifier: str
    head_base: str
    sources: tuple[str, ...] = ()

    def combine(self, composition: Composition) -> str:
        """The combined display for a matching-head composition."""
        if self.head_base not in composition.base:
            raise ValueError(
                f"compound context {self.cell!r} heads on "
                f"{self.head_base!r}; composition {composition.key!r} "
                f"is based on {composition.base!r}"
            )
        return f"{self.modifier} {composition.display}"


@dataclass(frozen=True)
class GenericComposition:
    """One bare generic instrument form — the gen seed inventory.

    A generic form states present use only generically (register
    GENERIC-CLASS.md), so the record carries no risk class by
    construction: there is no class for it to ground. It pairs
    with the contracts' gen state dimension, never with a class
    position.
    """

    key: str
    base: str
    display: str
    display_plural: str
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class CommodityEntry:
    """One name in the CP commodity catalog (matrix M20).

    The catalog generated by `pricing/commodity_name_generator.py`
    is the CP composition vocabulary's source of record; old2's
    7-name set folds in as a subset, never the boundary.
    """

    name: str
    category: str
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class ExposureComposition:
    """One exposure a persona can hold, and the roles it pairs with."""

    key: str
    risk_class: RiskClass
    phrase: str
    form: str  # forecasted_transaction | held_item | net_investment | balance
    roles: tuple[PositionKind, ...]
    sources: tuple[str, ...] = ()

    def pairs_with(self, kind: PositionKind) -> bool:
        return kind in self.roles


# The slot vocabulary the stock renderer (derivative_user.apps.generator2.stock) fills.
# A variant record may declare only these slots; a slot outside the
# set is named on the record as `pending_slot` instead of silently
# widening the renderer's contract.
STOCK_SLOTS = frozenset(
    {
        "article",
        "subject",
        "possessive",
        "company_other",
        "company_other2",
        "instrument",
        "instrument_plural",
        "generic_plural",
        "exposure",
        "purpose",
        "market_variable",
        "notional",
        "notional_prior",
        "percentage",
        "percentage2",
        "share_count",
        "shares_str",
        "date",
        "year",
        "year_prior",
        "month",
        "day",
        "industry",
        "counterparty",
        "sec_form",
        "time_prefix",
        "time_suffix",
        "verb",
        "fl_topic",
        "fl_word",
        "litigation_example",
        "risk_action_verb",
        "mitigation_verb",
        "mitigation_verb_ing",
        "financial_outcome_verb",
        "debt_type",
        "ir_term",
        "rate_term",
        "risk_term",
        "state_descriptor",
        "category_risk_phrase",
        "currency",
        "small_int",
        "commodity",
        "gain_loss",
        "amount_prefix",
        "amount_connector",
        "issuer",
        "frequency",
        "geography",
        "hedge_designation_clause",
        "result_clause",
        "composition_clause",
        "maturity_clause",
        "interest_rate_clause",
        "price_str",
        "price_str2",
        "maturity_year",
        "quarter",
        "next_year",
        "large_int",
        "short_int",
        "level_num",
        "unit",
        "standard",
        "prev2_year",
    }
)


@dataclass(frozen=True)
class StockVariant:
    """One recovered literal template carried on a frame family.

    The step-6h recovery form: the template text stands as written
    in the old2 source (filing-derived prose, its verbs baked in as
    attested text), with nominal and quantitative slots normalized
    to the renderer's vocabulary. A `{verb}` slot is the one
    crossing: the record names its lexemes and paradigm slot, and
    the renderer places the form through the paradigm engine. A
    variant whose template needs a slot the renderer does not
    carry names it in `pending_slot` — carried in the data, never
    drawn, never silently dropped.
    """

    text: str
    slots: tuple[str, ...]
    source: str
    verb_lexemes: tuple[str, ...] = ()
    verb_slot: str = ""
    classes: tuple[RiskClass, ...] = ()
    pending_slot: str = ""


@dataclass(frozen=True)
class FrameFamily:
    """One frame family with its placement and role restrictions."""

    id: str
    eras: tuple[Era, ...]
    locations: tuple[StatementLocation, ...]
    roles: tuple[str, ...]  # PositionKind values, or "document"
    classes: tuple[RiskClass, ...] = ()
    sources: tuple[str, ...] = ()
    variants: tuple[StockVariant, ...] = ()

    def allows(
        self,
        *,
        era: Era,
        location: StatementLocation,
        role: str,
        cls: RiskClass | None = None,
    ) -> bool:
        return (
            era in self.eras
            and location in self.locations
            and role in self.roles
            and (not self.classes or cls in self.classes)
        )


def _load(name: str) -> dict:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_compositions() -> dict[str, Composition]:
    """The one loader for the merged composition inventory.

    The merge (step 6d) collapsed the three historical copies —
    old2 `common_data` pools, the tagger's `derivatives_core`
    pools, and the tagger's `defs/old/` pools — into the records
    in `data/compositions.json`, each carrying every source it
    survived from in `sources`. Regex-shaped pool entries crossed
    through the `augment_data.clean_terms` bridge (regex syntax
    stripped to plain text) and name the bridge in their sources.
    """
    compositions: dict[str, Composition] = {}
    for record in _load("compositions.json")["compositions"]:
        composition = Composition(
            key=record["key"],
            risk_class=RiskClass(record["risk_class"]),
            base=record["base"],
            context=record["context"],
            display=record["display"],
            display_plural=record["display_plural"],
            commodity=record.get("commodity", ""),
            units=tuple(record.get("units", ())),
            cost_types=tuple(record.get("cost_types", ())),
            sources=tuple(record.get("sources", ())),
            crypto=bool(record.get("crypto", False)),
            eras=tuple(Era(era) for era in record.get("eras", ())),
        )
        if composition.key in compositions:
            raise ValueError(f"duplicate composition {composition.key!r}")
        compositions[composition.key] = composition
    return compositions


def stance_for(composition: Composition, ordinal: int) -> FuturesStance | None:
    """The stance a placement of `composition` carries (R-B11).

    A futures placement states the filer's side as a party; the
    side alternates by placement ordinal — a plan draw that
    consumes no RNG, so seeded panels elsewhere are unmoved by
    the stance fact's arrival. Non-futures placements carry none.
    """
    if composition.base != "futures contract":
        return None
    return FuturesStance.LONG if ordinal % 2 == 0 else FuturesStance.SHORT


INDEX_CLASS_BY_UNDERLYING = {
    "equity_index": RiskClass.EQ,
    "commodity_index": RiskClass.CP,
    "credit_index": RiskClass.CR,
    "interest_rate_index": RiskClass.IR,
    "currency_index": RiskClass.FX,
}


def class_for_index(underlying: str) -> RiskClass:
    """The class an index-referencing instrument grounds (M34).

    A market-index instrument is classed by its underlying, not
    by its form: an equity index future is EQ, a commodity index
    swap is CP. The rule generalizes the TRS-by-underlying
    classing (credit.trs_class) to index instruments, and the
    family builders that key an index instrument derive its
    class here rather than hardcoding it.
    """
    try:
        return INDEX_CLASS_BY_UNDERLYING[underlying]
    except KeyError:
        raise ValueError(
            f"no classing for index underlying {underlying!r}; "
            f"carried underlyings are {sorted(INDEX_CLASS_BY_UNDERLYING)}"
        ) from None


def compositions_for(
    compositions: dict[str, Composition], cls: RiskClass, era: Era
) -> list[Composition]:
    """The composition pool for a class in an era.

    Era-restricted records (the crypto compositions, attested
    only in the offsetting era) never enter another era's pool.
    """
    return [
        composition
        for composition in compositions.values()
        if composition.risk_class is cls
        and (not composition.eras or era in composition.eras)
    ]


def load_compound_contexts() -> dict[str, CompoundContext]:
    contexts: dict[str, CompoundContext] = {}
    for record in _load("compositions.json")["compound_contexts"]:
        context = CompoundContext(
            cell=record["cell"],
            family=record["family"],
            modifier=record["modifier"],
            head_base=record["head_base"],
            sources=tuple(record.get("sources", ())),
        )
        if context.cell in contexts:
            raise ValueError(f"duplicate compound context {context.cell!r}")
        contexts[context.cell] = context
    return contexts


def load_generic_compositions() -> dict[str, GenericComposition]:
    generics: dict[str, GenericComposition] = {}
    for record in _load("compositions.json")["generic_compositions"]:
        generic = GenericComposition(
            key=record["key"],
            base=record["base"],
            display=record["display"],
            display_plural=record["display_plural"],
            sources=tuple(record.get("sources", ())),
        )
        if generic.key in generics:
            raise ValueError(f"duplicate generic composition {generic.key!r}")
        generics[generic.key] = generic
    return generics


def load_commodity_catalog() -> dict[str, CommodityEntry]:
    catalog: dict[str, CommodityEntry] = {}
    for record in _load("commodities.json")["commodities"]:
        entry = CommodityEntry(
            name=record["name"],
            category=record.get("category", ""),
            sources=tuple(record.get("sources", ())),
        )
        if entry.name in catalog:
            raise ValueError(f"duplicate commodity {entry.name!r}")
        catalog[entry.name] = entry
    return catalog


def load_exposure_compositions() -> dict[str, ExposureComposition]:
    exposures: dict[str, ExposureComposition] = {}
    for record in _load("exposures.json")["exposures"]:
        exposure = ExposureComposition(
            key=record["key"],
            risk_class=RiskClass(record["risk_class"]),
            phrase=record["phrase"],
            form=record["form"],
            roles=tuple(PositionKind(role) for role in record["roles"]),
            sources=tuple(record.get("sources", ())),
        )
        if exposure.key in exposures:
            raise ValueError(f"duplicate exposure composition {exposure.key!r}")
        exposures[exposure.key] = exposure
    return exposures


@dataclass(frozen=True)
class PoolRecord:
    """One tagger pool carried as plain-text vocabulary (step 6i).

    The tagger's per-class regex pools are dynamically built, so
    step 6i materialized them on the venue by executing the
    builders in the source venv and crossed every phrase through
    the `augment_data.clean_terms` bridge (matrix M26) — the
    record carries plain text only, never regex syntax. The
    regex machinery itself stays classification-side (port map:
    no string-assembly builders, no glue lookbehinds); pool
    entries the bridge cannot clean stand in the data file's
    `not_carried` accounting with their counts, not in records.
    """

    module: str
    name: str
    risk_class: RiskClass | None
    values: tuple[str, ...]
    sources: tuple[str, ...] = ()
    gen: bool = False  # the gen dimension's pool (gen_regex)


def load_pool_records() -> tuple[PoolRecord, ...]:
    """The carried pool inventory, in data-file order."""
    records = []
    for record in _load("pools.json")["records"]:
        records.append(
            PoolRecord(
                module=record["module"],
                name=record["name"],
                risk_class=(
                    RiskClass(record["risk_class"]) if record["risk_class"] else None
                ),
                values=tuple(record["values"]),
                sources=tuple(record["sources"]),
                gen=bool(record.get("gen", False)),
            )
        )
    return tuple(records)


def pool_values(module: str, name: str) -> tuple[str, ...]:
    """The carried phrases of one named pool, or raise."""
    for record in load_pool_records():
        if record.module == module and record.name == name:
            return record.values
    raise ValueError(f"no carried pool {module}.{name}")


def _load_variant(record: dict) -> StockVariant:
    slots = tuple(record.get("slots", ()))
    unknown = [slot for slot in slots if slot not in STOCK_SLOTS]
    if unknown:
        raise ValueError(
            f"stock variant from {record.get('source')!r} declares "
            f"slots outside the renderer's vocabulary: {unknown}"
        )
    verb = record.get("verb") or {}
    return StockVariant(
        text=record["text"],
        slots=slots,
        source=record.get("source", ""),
        verb_lexemes=tuple(verb.get("lexemes", ())),
        verb_slot=verb.get("slot", ""),
        classes=tuple(RiskClass(cls) for cls in record.get("classes", ())),
        pending_slot=record.get("pending_slot", ""),
    )


def load_frame_families() -> dict[str, FrameFamily]:
    families: dict[str, FrameFamily] = {}
    for record in _load("frames.json")["families"]:
        family = FrameFamily(
            id=record["id"],
            eras=tuple(Era(era) for era in record["eras"]),
            locations=tuple(StatementLocation(loc) for loc in record["locations"]),
            roles=tuple(record["roles"]),
            classes=tuple(RiskClass(cls) for cls in record.get("classes", ())),
            sources=tuple(record.get("sources", ())),
            variants=tuple(
                _load_variant(variant) for variant in record.get("variants", ())
            ),
        )
        if family.id in families:
            raise ValueError(f"duplicate frame family {family.id!r}")
        families[family.id] = family
    return families
