"""Shared contracts for the generator2 revival.

Every build lane imports these shapes and no other lane amends them
without amending the plan. The contracts carry the revival's rulings
in mechanical form:

- The request names everything a specimen must realize: seed, era,
  per-class position semantics, a co-occurrence pattern, a length
  band, and statement locations. A pattern is realized by
  construction and proved from generator state, never from a prose
  read.
- The state record is the four-source proof form: scenario state,
  exposure counts, exposure map, and the JSON summary — with the
  JSON summary never used as proof of a count.
- Verb paradigms carry attested inflections only: a paradigm is
  incomplete, and therefore invalid, without every inflected form
  and a named attestation source.
- A cross-currency swap projects one instrument onto two class
  rows under R-B1, each row proved from its own class state; an
  instrument's truth is decided by its side, classification, and
  bifurcation facts, never by its prose family; gen is a state
  dimension of its own (present use stated only generically,
  register GENERIC-CLASS.md); and position truth at the fiscal
  year-end anchor follows `position_at_anchor`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class RiskClass(str, Enum):
    IR = "IR"
    FX = "FX"
    CP = "CP"
    CR = "CR"
    EQ = "EQ"


class Era(str, Enum):
    """Era registers, carried as data by the era step.

    Four registers, no fifth (step 6a ruling, port map §5): each
    boundary is a standards regime change that changes disclosure
    language (SFAS 133 adoption, FAS 161 tabular disclosure,
    ASU 2011-11 offsetting presentation). The classifier's
    five-way split and the delta lineage's `asu2017_locked` /
    `live_open` scopes are leaf-model axes, not prose registers.
    The ruling re-opens only on an attested construction family
    that post-2018 prose alone carries.
    """

    PRE2001 = "pre2001"
    FAS133 = "fas133"
    FAS161 = "fas161"
    OFFSETTING_ASU = "offsetting_asu"


class PositionKind(str, Enum):
    """Position semantics for one risk class in one specimen."""

    HELD = "held"  # position carried at the statement date
    DESIGNATED = "designated"  # held and hedge-designated
    EXITED = "exited"  # position held and exited within the period
    MENTION_ONLY = "mention_only"  # class named, no position taken
    NONUSE = "nonuse"  # express non-use prose for the class
    ABSENT = "absent"  # class does not appear in the specimen


class MagnitudeBand(str, Enum):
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
    """The seed firm a specimen is generated from.

    Persona-first generation: what the firm HAS — its exposure
    profile across the five classes, its policy stance, its era —
    is established before anything the firm DOES is planned.
    Document content, co-occurrence, and position semantics derive
    from the persona and its action plan, never from assembling
    leaves. Era is a first-class dimension of the persona: the
    standards in force govern what the firm discloses and how.
    """

    name: str
    industry: str
    era: Era
    fiscal_year: int
    exposures: dict[RiskClass, ExposureState]
    policy_coverage: str = "none"  # none | partial | full
    trading_stance: str = "silent"  # stated_no_trading | trading | silent
    hedge_accounting: bool = False
    # NPNS election (register R-B9): a persona electing the
    # normal purchases / normal sales scope exception holds its
    # physical contracts as non-usage; the election is a persona
    # policy fact, and NPNS specimens carry non-use state for them.
    npns_election: bool = False

    def __post_init__(self) -> None:
        missing = set(RiskClass) - set(self.exposures)
        if missing:
            raise ValueError(
                "persona exposure profile must state every class; "
                f"missing: {sorted(cls.value for cls in missing)}"
            )


class ActionKind(str, Enum):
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


class CcirsForm(str, Enum):
    """The priced cross-currency swap configurations (R-B1 v1–v3)."""

    FLOATING_LEG = "floating_leg"  # (a) floating-leg CCIRS
    PLAIN_CURRENCY_SWAP = "plain_currency_swap"  # (b) "currency swap" only
    FIXED_TO_FIXED = "fixed_to_fixed"  # (c) framing decides the ir leg
    PRE133_COMBINED = "pre133_combined"  # (d) pre-133 combined surface form


@dataclass(frozen=True)
class CrossCurrencySwap:
    """A cross-currency interest rate swap specification (Intent 18).

    One instrument, projected onto the class rows register rule
    R-B1 grounds: a CCIRS grounds fx and ir both, each row carrying
    its ccirs flag, with three priced exceptions. A swap named only
    "currency swap" beside an express no-interest-rate-swaps
    statement grounds fx alone (v2). A fixed-to-fixed CCIRS grounds
    ir only where the filer frames it in interest-rate terms —
    designation language counts as rate framing (v3). The pre-133
    combined surface form double-grounds under its era.
    """

    form: CcirsForm
    rate_framing: bool = False  # the filer's interest-rate framing
    no_ir_swaps_statement: bool = False  # express no-IR-swaps statement
    # Designated as a hedge of a net investment in foreign
    # subsidiaries (step 6m, mined FX T20): the fixed-to-fixed
    # debt-conversion configuration. Designation language counts
    # as the filer's rate framing under R-B1 v3, so the flag
    # grounds the ir row exactly as `rate_framing` does; its prose
    # is the conversion form, not the program form.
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


class StatementLocation(str, Enum):
    MDNA = "mdna"
    NOTES = "notes"
    RISK_FACTORS = "risk_factors"
    FINANCIAL_STATEMENTS = "financial_statements"


class LengthBand(str, Enum):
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
    """The document-level conjunction pattern a specimen must realize.

    `positions` in the request already fixes which classes are held,
    mention-only, non-use, or absent; this spec adds the relational
    structure on top: NEAR pairs to realize at priced widths. A class
    named here must not be ABSENT in the request's positions. The
    spec mirrors the finalized tree's expression grammar (port
    map §7): positions and NOT legs are its AND / NOT structure
    over class leaves, and a `NearPair` at width n is its NEAR(n)
    node, whose operands must be leaves.
    """

    near_pairs: tuple[NearPair, ...] = ()

    def validate_against(self, positions: dict[RiskClass, PositionKind]) -> None:
        for pair in self.near_pairs:
            for cls in (pair.left, pair.right):
                if positions.get(cls, PositionKind.ABSENT) is PositionKind.ABSENT:
                    raise ValueError(
                        f"NEAR pair names class {cls.value} marked ABSENT"
                    )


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
                if (
                    exposure.magnitude is MagnitudeBand.NONE
                    and action.kind not in (ActionKind.NONUSE, ActionKind.MENTION)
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
            held.extend(
                cls
                for cls in self.ccirs.grounded_classes()
                if cls not in held
            )
        if (
            not held
            and not self.gen_use
            and not any(
                kind is PositionKind.NONUSE for kind in self.positions.values()
            )
        ):
            # A specimen with no position, no generic present-use
            # statement, and no express non-use leg is the noise
            # arms' shape, which the arms module requests through
            # its own constructor, not this one. A gen statement
            # stands as position truth on its own (M6).
            raise ValueError(
                "request carries no held position and no non-use leg; "
                "use the arms module for noise specimens"
            )
        self.cooccurrence.validate_against(self.positions)


class InstrumentSide(str, Enum):
    """The side of an instrument the firm stands on (Intent 20)."""

    ENTERED = "entered"  # a contract the firm entered into
    ISSUED = "issued"  # an instrument the firm issued


class InstrumentClassification(str, Enum):
    """Accounting classification of an instrument (Intent 20)."""

    DERIVATIVE = "derivative"  # liability-classified as a derivative
    LIABILITY = "liability"  # liability-classified, not as a derivative
    EQUITY = "equity"  # equity-classified


class FuturesStance(str, Enum):
    """The filer's side as a party to a futures contract (R-B11)."""

    LONG = "long"  # bought, held long
    SHORT = "short"  # sold short


def is_futures_composition(composition: str) -> bool:
    """Whether a key names a futures composition: the merged inventory
    keys them with a `_futures` suffix, and the stance rules read it."""
    return composition.endswith("_futures")


@dataclass(frozen=True)
class InstrumentState:
    """One instrument as generator state records it.

    Beyond its class row and position kind, an instrument carries
    the facts its truth is decided by (Intent 20, register R-B2 /
    R-B7): the side the firm stands on (entered vs issued), its
    accounting classification, whether it is written on the firm's
    own shares, and — for an embedded feature — whether it is
    bifurcated. A cross-currency swap's two class rows share a
    `link_id` and each carries the `ccirs` flag (Intent 18).
    `entry_year` / `maturity_year` carry the anchor dating (M10);
    the evidence facts (amount, location, valuation, crypto)
    carry Intents 13/15 and R-B14.
    """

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
    """The `eq.issuer` truth (R-B2 v4 / R-B10).

    Own-share instruments class by the side the firm stands on:
    an instrument the firm issued and equity-classifies is an
    issuer instrument, not a position. The priced exception: a
    freestanding own-share instrument the filing liability-
    classifies as a derivative is a position, so the issuer truth
    requires the equity classification.
    """
    return (
        inst.own_share
        and inst.side is InstrumentSide.ISSUED
        and inst.classification is InstrumentClassification.EQUITY
    )


def is_position_instrument(inst: InstrumentState) -> bool:
    """Whether an instrument state carries a class position.

    The projection Intent 20 prices: issuer instruments and
    unbifurcated embedded features are not positions, whatever
    their prose family; every other instrument's kind decides.
    """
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


def position_at_anchor(
    inst: InstrumentState, fiscal_year: int
) -> PositionKind:
    """An instrument's state at the fiscal year-end anchor (M10).

    The anchor semantics of register R-A1 / R-D1 / R-D2: the
    fiscal year-end anchor decides. A stated maturity after the
    anchor, with no termination stated, is held at the anchor; an
    entry date before the anchor decides nothing on its own; an
    exited instrument is exited at the anchor whatever its dates.
    """
    if inst.position is PositionKind.EXITED:
        return PositionKind.EXITED
    if inst.position not in (PositionKind.HELD, PositionKind.DESIGNATED):
        return inst.position
    # Held or designated: a maturity after the anchor confirms the
    # position; an entry before it is not evidence against it.
    return inst.position


@dataclass(frozen=True)
class GenUse:
    """Present use stated only generically — the gen truth (M6).

    Gen is a sixth register class (register GENERIC-CLASS.md):
    derivative use attested in present-use form but stated only
    generically, class unspecified — a state dimension of its
    own, distinct from every class row.
    """

    present_use: bool = True


@dataclass(frozen=True)
class StateRecord:
    """The four-source proof form for one specimen.

    `scenario` is the request-side state (era, positions as
    requested, realized pattern); `exposure_counts` and
    `exposure_map` derive from the instruments actually placed;
    `json_summary` is the serializable summary and is never proof
    of a count (old2 account defect D5).
    """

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
        """Position proof reads instruments, never the JSON summary.

        An instrument counts toward its class row only if
        `is_position_instrument` carries it there — an issuer
        instrument or an unbifurcated embedded feature proves no
        position (Intent 20).
        """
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
        """CCIRS proof for one class row of the double grounding.

        Each row is proved from its own class state: the class's
        linked instrument must carry the ccirs flag and a position.
        A defeated class (R-B1 v2) carries its linked row as
        defeating evidence in non-use form and proves nothing here.
        """
        return any(
            inst.risk_class is cls
            and inst.ccirs
            and is_position_instrument(inst)
            for inst in self.instruments
        )

    def linked_instruments(self, link_id: str) -> tuple[InstrumentState, ...]:
        """Every class row of one projected instrument, by its link."""
        return tuple(
            inst for inst in self.instruments if inst.link_id == link_id
        )

    def proves_gen_use(self) -> bool:
        """The gen proof: generic present use, resolving to no class."""
        return self.gen_use is not None and self.gen_use.present_use

    def proves_crypto(self) -> bool:
        """The `cp.crypto` proof (R-B14, final-pass M7): the flag
        lives on the state record's instrument, not only in the
        composition data — a placed position instrument carrying
        the crypto fact proves it."""
        return any(
            inst.crypto and is_position_instrument(inst)
            for inst in self.instruments
        )


@dataclass(frozen=True)
class Specimen:
    text: str
    state: StateRecord


def skeleton_state(request: SpecimenRequest, era_register_version: str) -> StateRecord:
    """Validate a request, return its state skeleton.

    No instruments are placed and no prose is generated; the
    skeleton carries the request's own positions as the scenario
    source and empty derived sources.
    """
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
    """One verb lexeme with its attested inflections.

    Every form is required and the attestation source must be named;
    the generation engine crosses only forms carried here, and the
    inflection validator rejects an unattested crossing (the cure
    for the old2 collapsed-form defect class).
    """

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
