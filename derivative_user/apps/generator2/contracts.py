"""Shared contracts for the generator2 revival; every lane imports these
shapes and amends them only by amending the plan. A request names all a
specimen must realize; proof is the four-source state record, paradigms
carry attested forms only, and truth follows instrument facts, not prose."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class RiskClass(StrEnum):
    IR = "IR"
    FX = "FX"
    CP = "CP"
    CR = "CR"
    EQ = "EQ"


class Era(StrEnum):
    """Era registers, carried as data by the era step: four, no fifth;
    each boundary is a standards regime change altering disclosure
    language. Leaf-model axes are not registers."""

    PRE2001 = "pre2001"
    FAS133 = "fas133"
    FAS161 = "fas161"
    OFFSETTING_ASU = "offsetting_asu"


class PositionKind(StrEnum):
    """Position semantics for one risk class in one specimen."""

    HELD = "held"  # position carried at the statement date
    DESIGNATED = "designated"  # held and hedge-designated
    EXITED = "exited"  # position held and exited within the period
    MENTION_ONLY = "mention_only"  # class named, no position taken
    NONUSE = "nonuse"  # express non-use prose for the class
    ABSENT = "absent"  # class does not appear in the specimen


class MagnitudeBand(StrEnum):
    """Exposure magnitude, as a persona states it."""

    NONE = "none"
    IMMATERIAL = "immaterial"
    MATERIAL = "material"
    DOMINANT = "dominant"


@dataclass(frozen=True)
class ExposureState:
    """What a firm HAS in one risk class, before any action is taken."""

    magnitude: MagnitudeBand
    composition: str = ""  # exposure composition key from the slot inventory

    def __post_init__(self) -> None:
        if self.magnitude is MagnitudeBand.NONE and self.composition:
            raise ValueError("an absent exposure carries no composition")


@dataclass(frozen=True)
class Persona:
    """The seed firm a specimen is generated from: persona-first — what
    the firm HAS (exposures, policy, era) is fixed before anything it
    DOES; content, co-occurrence, and positions derive from it."""

    name: str
    industry: str
    era: Era
    fiscal_year: int
    exposures: dict[RiskClass, ExposureState]
    policy_coverage: str = "none"  # none | partial | full
    trading_stance: str = "silent"  # stated_no_trading | trading | silent
    hedge_accounting: bool = False
    # NPNS election: a persona electing the normal purchases / normal
    # sales scope exception holds its physical contracts as non-usage;
    # NPNS specimens carry non-use state for them.
    npns_election: bool = False

    def __post_init__(self) -> None:
        missing = set(RiskClass) - set(self.exposures)
        if missing:
            raise ValueError(
                "persona exposure profile must state every class; "
                f"missing: {sorted(cls.value for cls in missing)}"
            )


class ActionKind(StrEnum):
    """What a firm DOES with an exposure, across its scenarios."""

    INITIATE = "initiate"  # enter a position in the period
    HOLD = "hold"  # carry a position through the period
    INCREASE = "increase"
    DECREASE = "decrease"
    DEDESIGNATE = "dedesignate"  # remove hedge designation, position held
    DISCONTINUE = "discontinue"  # discontinue hedge accounting
    EXIT = "exit"  # terminate or settle a position in the period
    NONUSE = "nonuse"  # expressly state non-use for the class
    MENTION = "mention"  # name the exposure, take no action


@dataclass(frozen=True)
class PlannedAction:
    risk_class: RiskClass
    kind: ActionKind


class CcirsForm(StrEnum):
    """The priced cross-currency swap configurations (R-B1 v1–v3)."""

    FLOATING_LEG = "floating_leg"  # (a) floating-leg CCIRS
    PLAIN_CURRENCY_SWAP = "plain_currency_swap"  # (b) "currency swap" only
    FIXED_TO_FIXED = "fixed_to_fixed"  # (c) framing decides the ir leg
    PRE133_COMBINED = "pre133_combined"  # (d) pre-133 combined surface form


@dataclass(frozen=True)
class CrossCurrencySwap:
    """A cross-currency interest rate swap specification: one instrument
    projected onto the fx and ir class rows (R-B1), each proved from its
    own class state; priced variants cover fx-only and ir-only groundings."""

    form: CcirsForm
    rate_framing: bool = False  # the filer's interest-rate framing
    no_ir_swaps_statement: bool = False  # express no-IR-swaps statement
    # Designated as a hedge of a net investment in foreign subsidiaries:
    # designation counts as the filer's rate framing under R-B1 v3, so
    # the flag grounds the ir row exactly as rate_framing does.
    net_investment_hedge: bool = False

    def __post_init__(self) -> None:
        if self.net_investment_hedge:
            if self.form is not CcirsForm.FIXED_TO_FIXED:
                raise ValueError(
                    "the net investment hedge configuration is the "
                    "fixed-to-fixed debt-conversion form (mined FX "
                    "T20); no other configuration carries it"
                )
            if self.no_ir_swaps_statement:
                raise ValueError(
                    "an express no-IR-swaps statement defeats the "
                    "ir leg the net investment hedge's designation "
                    "language grounds (R-B1 v2 against v3)"
                )
        if self.form is CcirsForm.PLAIN_CURRENCY_SWAP:
            if not self.no_ir_swaps_statement:
                raise ValueError(
                    "the plain currency swap configuration is defined "
                    "by its pairing with an express no-IR-swaps "
                    "statement (R-B1 v2)"
                )
            if self.rate_framing:
                raise ValueError(
                    "a swap named only 'currency swap' carries no "
                    "interest-rate framing by construction"
                )
        if self.no_ir_swaps_statement and self.form in (
            CcirsForm.FLOATING_LEG,
            CcirsForm.PRE133_COMBINED,
        ):
            raise ValueError(
                "an express no-IR-swaps statement defeats the ir leg "
                "this form grounds; that pairing is the plain "
                "currency swap configuration (R-B1 v2)"
            )

    def grounded_classes(self) -> tuple[RiskClass, ...]:
        """The class rows this configuration projects a position onto."""
        if self.form is CcirsForm.PLAIN_CURRENCY_SWAP:
            return (RiskClass.FX,)
        if self.form is CcirsForm.FIXED_TO_FIXED and not (
            self.rate_framing or self.net_investment_hedge
        ):
            # Unframed fixed-to-fixed grounds fx alone (R-B1 v3); a net
            # investment hedge designation counts as framing (v3).
            return (RiskClass.FX,)
        return (RiskClass.FX, RiskClass.IR)

    def defeated_class(self) -> RiskClass | None:
        """The class an express statement defeats, where priced."""
        if self.form is CcirsForm.PLAIN_CURRENCY_SWAP:
            return RiskClass.IR
        return None


class StatementLocation(StrEnum):
    MDNA = "mdna"
    NOTES = "notes"
    RISK_FACTORS = "risk_factors"
    FINANCIAL_STATEMENTS = "financial_statements"


class LengthBand(StrEnum):
    SHORT = "short"  # a single disclosure passage
    MEDIUM = "medium"  # a full derivative note
    LONG = "long"  # note plus MD&A and risk-factor material


# NEAR widths the cascade prices; a NearPair naming any other width
# is invalid by construction.
NEAR_WIDTHS = (6, 8, 10, 15, 20, 35)


@dataclass(frozen=True)
class NearPair:
    """A NEAR realization between two classes' anchor phrases."""

    left: RiskClass
    right: RiskClass
    width: int

    def __post_init__(self) -> None:
        if self.width not in NEAR_WIDTHS:
            raise ValueError(
                f"NEAR width {self.width} is not a priced width {NEAR_WIDTHS}"
            )
        if self.left is self.right:
            raise ValueError("a NEAR pair names two distinct classes")


@dataclass(frozen=True)
class CooccurrenceSpec:
    """The document-level conjunction pattern a specimen must realize:
    relational structure (NEAR pairs at priced widths) over the request's
    positions; a class named here must not be ABSENT in the request."""

    near_pairs: tuple[NearPair, ...] = ()

    def validate_against(self, positions: dict[RiskClass, PositionKind]) -> None:
        for pair in self.near_pairs:
            for cls in (pair.left, pair.right):
                if positions.get(cls, PositionKind.ABSENT) is PositionKind.ABSENT:
                    raise ValueError(f"NEAR pair names class {cls.value} marked ABSENT")


@dataclass(frozen=True)
class SpecimenRequest:
    """Everything a specimen must realize, named by the caller."""

    seed: int
    era: Era
    positions: dict[RiskClass, PositionKind]
    cooccurrence: CooccurrenceSpec = field(default_factory=CooccurrenceSpec)
    length_band: LengthBand = LengthBand.MEDIUM
    locations: tuple[StatementLocation, ...] = (StatementLocation.NOTES,)
    fiscal_year: int | None = None
    persona: Persona | None = None
    actions: tuple[PlannedAction, ...] = ()
    ccirs: CrossCurrencySwap | None = None
    gen_use: bool = False  # a generic present-use statement (gen class)

    def __post_init__(self) -> None:
        if self.ccirs is not None:
            if (
                self.ccirs.form is CcirsForm.PRE133_COMBINED
                and self.era is not Era.PRE2001
            ):
                raise ValueError(
                    "the pre-133 combined form stands only under the "
                    "pre2001 era register"
                )
            for cls in self.ccirs.grounded_classes():
                stated = self.positions.get(cls)
                if stated in (
                    PositionKind.ABSENT,
                    PositionKind.MENTION_ONLY,
                    PositionKind.NONUSE,
                ):
                    raise ValueError(
                        f"the cross-currency swap grounds class "
                        f"{cls.value}; the request cannot also mark "
                        f"it {stated.value}"
                    )
        if self.persona is not None:
            if self.persona.era is not self.era:
                raise ValueError("request era must equal the persona's era")
            for action in self.actions:
                exposure = self.persona.exposures[action.risk_class]
                if exposure.magnitude is MagnitudeBand.NONE and action.kind not in (
                    ActionKind.NONUSE,
                    ActionKind.MENTION,
                ):
                    raise ValueError(
                        f"action {action.kind.value} names class "
                        f"{action.risk_class.value}, which the persona "
                        "does not hold an exposure in"
                    )
        held = [
            cls
            for cls, kind in self.positions.items()
            if kind in (PositionKind.HELD, PositionKind.DESIGNATED, PositionKind.EXITED)
        ]
        if self.ccirs is not None:
            # The swap's grounded classes are held positions of the
            # request even where the positions dict omits them.
            held.extend(cls for cls in self.ccirs.grounded_classes() if cls not in held)
        if (
            not held
            and not self.gen_use
            and not any(kind is PositionKind.NONUSE for kind in self.positions.values())
        ):
            # No position, no generic present-use statement, and no express
            # non-use leg: the noise arms' shape, requested through the arms
            # module's own constructor; a gen statement stands alone (M6).
            raise ValueError(
                "request carries no held position and no non-use leg; "
                "use the arms module for noise specimens"
            )
        self.cooccurrence.validate_against(self.positions)


class InstrumentSide(StrEnum):
    """The side of an instrument the firm stands on (Intent 20)."""

    ENTERED = "entered"  # a contract the firm entered into
    ISSUED = "issued"  # an instrument the firm issued


class InstrumentClassification(StrEnum):
    """Accounting classification of an instrument (Intent 20)."""

    DERIVATIVE = "derivative"  # liability-classified as a derivative
    LIABILITY = "liability"  # liability-classified, not as a derivative
    EQUITY = "equity"  # equity-classified


class FuturesStance(StrEnum):
    """The filer's side as a party to a futures contract (R-B11)."""

    LONG = "long"  # bought, held long
    SHORT = "short"  # sold short


def is_futures_composition(composition: str) -> bool:
    """Whether a key names a futures composition: the merged inventory
    keys them with a `_futures` suffix, and the stance rules read it."""
    return composition.endswith("_futures")


@dataclass(frozen=True)
class InstrumentState:
    """One instrument as generator state records it: class row, position
    kind, plus the facts its truth is decided by — side, classification,
    own-share and bifurcation facts, link and dating, evidence facts."""

    risk_class: RiskClass
    composition: str  # instrument composition key from the slot inventory
    position: PositionKind
    designated: bool = False
    dedesignated: bool = False
    side: InstrumentSide = InstrumentSide.ENTERED
    classification: InstrumentClassification = InstrumentClassification.DERIVATIVE
    own_share: bool = False  # written on the firm's own shares
    embedded: bool = False  # an embedded feature of a host contract
    bifurcated: bool = False  # bifurcated from its host (embedded only)
    stance: FuturesStance | None = None  # futures only: the party side
    link_id: str = ""  # shared identity across a projection's rows
    ccirs: bool = False  # this row is a cross-currency swap projection
    entry_year: int | None = None
    maturity_year: int | None = None
    # The evidence facts (Intents 13/15): the stated amount, the
    # balance-sheet location, and the valuation context — proof
    # obligations the check functions price, carried as state.
    notional_amount: int | None = None  # stated notional, $ millions
    bs_location: str | None = None  # balance-sheet location phrase
    valuation_context: str | None = None  # how fair value is read
    crypto: bool = False  # a crypto instrument (R-B14): classes CP

    def __post_init__(self) -> None:
        if (
            self.entry_year is not None
            and self.maturity_year is not None
            and self.maturity_year < self.entry_year
        ):
            raise ValueError(
                f"instrument {self.composition!r} matures in "
                f"{self.maturity_year}, before its entry in "
                f"{self.entry_year}"
            )
        if self.stance is not None:
            held = (PositionKind.HELD, PositionKind.DESIGNATED, PositionKind.EXITED)
            if not is_futures_composition(self.composition) or (
                self.position not in held
            ):
                raise ValueError(
                    "a stance is the side of a held futures position "
                    "only (R-B11); no other leg carries one"
                )
        if (
            self.embedded
            and not self.bifurcated
            and self.position
            in (PositionKind.HELD, PositionKind.DESIGNATED, PositionKind.EXITED)
        ):
            # R-B7: bifurcation is the gate — an unbifurcated
            # feature is non-usage and cannot carry a position.
            raise ValueError(
                f"embedded feature {self.composition!r} is not "
                "bifurcated; an unbifurcated feature carries no position"
            )


def is_issuer_instrument(inst: InstrumentState) -> bool:
    """The eq.issuer truth: an instrument the firm issued and equity-
    classifies is an issuer instrument, not a position — unless a
    freestanding own-share instrument is liability-classified."""
    return (
        inst.own_share
        and inst.side is InstrumentSide.ISSUED
        and inst.classification is InstrumentClassification.EQUITY
    )


def is_position_instrument(inst: InstrumentState) -> bool:
    """Whether an instrument state carries a class position: issuer
    instruments and unbifurcated embedded features are not positions;
    every other instrument's kind decides."""
    if is_issuer_instrument(inst):
        return False
    if inst.embedded and not inst.bifurcated:
        return False
    if is_futures_composition(inst.composition) and inst.stance is None:
        # R-B11: a futures state with no stance is the regulatory
        # frame only (registration, clearing, membership): no position.
        return False
    return inst.position in (
        PositionKind.HELD,
        PositionKind.DESIGNATED,
        PositionKind.EXITED,
    )


def position_at_anchor(inst: InstrumentState, fiscal_year: int) -> PositionKind:
    """An instrument's state at the fiscal year-end anchor: a maturity
    after the anchor with no termination stated is held at the anchor;
    an exited instrument is exited at the anchor whatever its dates."""
    if inst.position is PositionKind.EXITED:
        return PositionKind.EXITED
    if inst.position not in (PositionKind.HELD, PositionKind.DESIGNATED):
        return inst.position
    # Held or designated: a maturity after the anchor confirms the
    # position; an entry before it is not evidence against it.
    return inst.position


@dataclass(frozen=True)
class GenUse:
    """Present use stated only generically — the gen truth: derivative
    use attested in present-use form but class unspecified, a state
    dimension of its own, distinct from every class row."""

    present_use: bool = True


@dataclass(frozen=True)
class StateRecord:
    """The four-source proof form for one specimen: scenario (request-
    side state), exposure counts and map derived from placed instruments,
    and the JSON summary, which is never proof of a count."""

    seed: int
    era: Era
    era_register_version: str
    scenario: dict
    instruments: tuple[InstrumentState, ...]
    exposure_counts: dict[RiskClass, int]
    exposure_map: dict[RiskClass, bool]
    realized_near_pairs: tuple[NearPair, ...]
    json_summary: dict
    gen_use: GenUse | None = None

    def proves_position(self, cls: RiskClass) -> bool:
        """Position proof reads instruments, never the JSON summary: an
        instrument counts toward its class row only if it is a position
        instrument — issuer and unbifurcated embedded forms prove none."""
        return any(
            inst.risk_class is cls and is_position_instrument(inst)
            for inst in self.instruments
        )

    def proves_issuer(self, cls: RiskClass) -> bool:
        """The `eq.issuer` proof: an issuer instrument in the class."""
        return any(
            inst.risk_class is cls and is_issuer_instrument(inst)
            for inst in self.instruments
        )

    def proves_ccirs(self, cls: RiskClass) -> bool:
        """CCIRS proof for one class row: the class's linked instrument
        must carry the ccirs flag and a position; a defeated class proves
        nothing here, its linked row standing as non-use evidence."""
        return any(
            inst.risk_class is cls and inst.ccirs and is_position_instrument(inst)
            for inst in self.instruments
        )

    def linked_instruments(self, link_id: str) -> tuple[InstrumentState, ...]:
        """Every class row of one projected instrument, by its link."""
        return tuple(inst for inst in self.instruments if inst.link_id == link_id)

    def proves_gen_use(self) -> bool:
        """The gen proof: generic present use, resolving to no class."""
        return self.gen_use is not None and self.gen_use.present_use

    def proves_crypto(self) -> bool:
        """The cp.crypto proof: the flag lives on the state record's
        instrument, not only in composition data — a placed position
        instrument carrying the crypto fact proves it."""
        return any(
            inst.crypto and is_position_instrument(inst) for inst in self.instruments
        )


@dataclass(frozen=True)
class Specimen:
    text: str
    state: StateRecord


def skeleton_state(request: SpecimenRequest, era_register_version: str) -> StateRecord:
    """Validate a request, return its state skeleton: no instruments
    placed and no prose generated; the skeleton carries the request's
    positions as scenario and empty derived sources."""
    return StateRecord(
        seed=request.seed,
        era=request.era,
        era_register_version=era_register_version,
        scenario={
            "positions": {
                cls.value: kind.value for cls, kind in request.positions.items()
            },
            "length_band": request.length_band.value,
            "locations": [loc.value for loc in request.locations],
        },
        instruments=(),
        exposure_counts={},
        exposure_map={},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "stub": True},
    )


@dataclass(frozen=True)
class VerbParadigm:
    """One verb lexeme with its attested inflections: every form is
    required and the attestation source named; the engine crosses only
    forms carried here, and unattested crossings are rejected."""

    lexeme: str
    base: str
    third_singular: str
    past: str
    past_participle: str
    present_participle: str
    attestation: str  # corpus or register source the forms are attested in

    def __post_init__(self) -> None:
        forms = (
            self.base,
            self.third_singular,
            self.past,
            self.past_participle,
            self.present_participle,
        )
        if any(not form.strip() for form in forms):
            raise ValueError(f"paradigm for {self.lexeme!r} carries an empty form")
        if not self.attestation.strip():
            raise ValueError(
                f"paradigm for {self.lexeme!r} names no attestation source"
            )

    def form(self, slot: str) -> str:
        return getattr(self, slot)
