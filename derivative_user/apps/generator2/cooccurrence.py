"""Deliberate co-occurrence composition (plan step 4).
A request pattern is laid out as a placement plan in state, then
rendered, then proved from the plan; the proof never reads prose.
Persona patterns project via `project_actions`; NEAR pairs are exact.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from derivative_user.apps.generator2 import designation, sentences
from derivative_user.apps.generator2.contracts import (
    ActionKind,
    ExposureState,
    InstrumentState,
    LengthBand,
    NearPair,
    Persona,
    PlannedAction,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StatementLocation,
    StateRecord,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.inventory import (
    load_compositions,
    load_exposure_compositions,
    load_frame_families,
    stance_for,
)

# The named pattern inventory this layer realizes on demand. The
# step's tests iterate this inventory; a pattern named here and not
# realized is a build defect, not a coverage gap.
PATTERN_INVENTORY = (
    "multi_class_conjunction",
    "mention_only_class",
    "absent_class_guarantee",
    "nonuse_not_leg",
    "near_width_6",
    "near_width_8",
    "near_width_10",
    "near_width_15",
    "near_width_20",
    "near_width_35",
    "cross_class_split",
    "cross_class_action_pattern",
)

_POSITION_KINDS = (
    PositionKind.HELD,
    PositionKind.DESIGNATED,
    PositionKind.EXITED,
)

# Per-class instrument: a real composition key, so state and prose
# name the same instrument. Anchors are the NEAR phrases.
COMPOSITIONS: dict[RiskClass, str] = {
    RiskClass.IR: "interest_rate_swap",
    RiskClass.FX: "fx_forward",
    RiskClass.CP: "commodity_futures",
    RiskClass.CR: "credit_default_swap",
    RiskClass.EQ: "equity_option",
}

_COMPOSITIONS_BY_KEY = load_compositions()

_STANCES = {
    cls: stance_for(_COMPOSITIONS_BY_KEY[key], 0) for cls, key in COMPOSITIONS.items()
}
_EXPOSURE_KEYS = set(load_exposure_compositions())
_NOT_DESIGNATED = load_frame_families()["not_designated"]

ANCHORS: dict[RiskClass, str] = {
    RiskClass.IR: "interest rate swaps",
    RiskClass.FX: "foreign currency forwards",
    RiskClass.CP: "commodity futures contracts",
    RiskClass.CR: "credit default swaps",
    RiskClass.EQ: "equity options",
}

EXPOSURE_PHRASES: dict[RiskClass, str] = {
    RiskClass.IR: "interest rate risk",
    RiskClass.FX: "foreign currency risk",
    RiskClass.CP: "commodity price risk",
    RiskClass.CR: "counterparty credit risk",
    RiskClass.EQ: "equity market risk",
}

_FILLER = (
    "under one coordinated risk management program with documented "
    "objectives limits and oversight across the treasury function and "
    "the business segments it serves in the ordinary course of "
    "operations during the period under review and reporting"
).split()


_POSITION_ACTIONS = (
    ActionKind.INITIATE,
    ActionKind.HOLD,
    ActionKind.INCREASE,
    ActionKind.DECREASE,
    ActionKind.DEDESIGNATE,
    ActionKind.DISCONTINUE,
)


def project_actions(
    persona: Persona, actions: tuple[PlannedAction, ...]
) -> dict[RiskClass, PositionKind]:
    """Project an action plan onto position semantics.
    Semantics are the plan projection, class by class, never inferred
    from prose; non-use plus a position action for one class raises."""
    by_class: dict[RiskClass, list[ActionKind]] = {cls: [] for cls in RiskClass}
    for action in actions:
        by_class[action.risk_class].append(action.kind)
    projected: dict[RiskClass, PositionKind] = {}
    for cls, kinds in by_class.items():
        if not kinds:
            projected[cls] = PositionKind.ABSENT
            continue
        has_position = any(kind in _POSITION_ACTIONS for kind in kinds)
        if ActionKind.NONUSE in kinds:
            if has_position or ActionKind.EXIT in kinds:
                raise ValueError(
                    f"action plan contradicts itself for class "
                    f"{cls.value}: nonuse beside a position action"
                )
            projected[cls] = PositionKind.NONUSE
        elif ActionKind.EXIT in kinds:
            projected[cls] = PositionKind.EXITED
        elif has_position:
            if ActionKind.DEDESIGNATE in kinds or ActionKind.DISCONTINUE in kinds:
                projected[cls] = PositionKind.HELD
            elif persona.hedge_accounting:
                projected[cls] = PositionKind.DESIGNATED
            else:
                projected[cls] = PositionKind.HELD
        elif ActionKind.MENTION in kinds:
            projected[cls] = PositionKind.MENTION_ONLY
        else:  # pragma: no cover - every ActionKind is handled above
            projected[cls] = PositionKind.ABSENT
    return projected


def _dedesignated_classes(
    actions: tuple[PlannedAction, ...],
) -> set[RiskClass]:
    """Classes whose plan removes or discontinues a designation.

    The position is held; the DEDESIGNATED flag is what the plan's
    dedesignate / discontinue actions produce.
    """
    return {
        action.risk_class
        for action in actions
        if action.kind in (ActionKind.DEDESIGNATE, ActionKind.DISCONTINUE)
    }


@dataclass
class _Plan:
    """The placement plan: generator state the proof is read from."""

    instruments: list[InstrumentState] = field(default_factory=list)
    blocks: list[str] = field(default_factory=list)
    conjoined: list[RiskClass] = field(default_factory=list)
    split: list[RiskClass] = field(default_factory=list)
    mention_only: list[RiskClass] = field(default_factory=list)
    nonuse: list[RiskClass] = field(default_factory=list)
    absent: list[RiskClass] = field(default_factory=list)
    not_designated: list[RiskClass] = field(default_factory=list)
    near: list[tuple[NearPair, int]] = field(default_factory=list)


def _instrument(
    cls: RiskClass,
    kind: PositionKind,
    dedesignated: set[RiskClass],
    entry_year: int | None = None,
    maturity_year: int | None = None,
) -> InstrumentState:
    return InstrumentState(
        risk_class=cls,
        composition=COMPOSITIONS[cls],
        position=kind,
        stance=_STANCES[cls],  # R-B11: futures anchors are party rows
        designated=kind is PositionKind.DESIGNATED,
        dedesignated=cls in dedesignated,
        entry_year=entry_year,
        maturity_year=maturity_year,
    )


def _renderer_request(request: SpecimenRequest) -> SpecimenRequest:
    """The request the rendering composer is built from.
    Composer renders text only; state assembles from the plan, so an
    unpinned persona key renders here rather than being refused."""
    if request.persona is None:
        return request
    exposures: dict[RiskClass, ExposureState] = {}
    changed = False
    for cls, state in request.persona.exposures.items():
        if state.composition and state.composition not in _EXPOSURE_KEYS:
            exposures[cls] = ExposureState(state.magnitude, "")
            changed = True
        else:
            exposures[cls] = state
    if not changed:
        return request
    return replace(request, persona=replace(request.persona, exposures=exposures))


def _near_sentence(pair: NearPair, rng: random.Random) -> tuple[str, int]:
    """Render one NEAR pair with exactly `pair.width` filler tokens
    between the two anchor phrases, by construction."""
    left = ANCHORS[pair.left].split()
    right = ANCHORS[pair.right].split()
    offset = rng.randrange(len(_FILLER))
    filler = [_FILLER[(offset + i) % len(_FILLER)] for i in range(pair.width)]
    tokens = (
        ["The", "Company", "manages"]
        + left
        + filler
        + right
        + ["as", "part", "of", "its", "hedging", "program."]
    )
    return " ".join(tokens), pair.width


def _plan(request: SpecimenRequest) -> _Plan:
    rng = random.Random(request.seed)
    plan = _Plan()
    positions = request.positions
    dedesignated = _dedesignated_classes(request.actions)
    composer = _Composer(_renderer_request(request))
    action_kinds = {a.risk_class: a.kind for a in request.actions}

    def kind_of(cls: RiskClass) -> PositionKind:
        return positions.get(cls, PositionKind.ABSENT)

    def prime(cls: RiskClass) -> None:
        """Prime the composer with the plan placement for a class.
        Sentence families then render that instrument, the same
        composition the state record carries."""
        composer._placed[cls] = [_COMPOSITIONS_BY_KEY[COMPOSITIONS[cls]]]
        composer.instruments.append(_instrument(cls, kind_of(cls), dedesignated))

    def render_held(cls: RiskClass) -> str:
        kind = kind_of(cls)
        prime(cls)
        if cls in dedesignated:
            text = sentences.dedesignate_sentence(composer, cls)
        elif action_kinds.get(cls) is ActionKind.INITIATE:
            text = sentences.initiate_sentence(composer, cls, kind)
        elif kind is PositionKind.EXITED:
            text = sentences.exit_sentence(composer, cls)
        else:
            text = sentences.position_sentence(composer, cls, kind)
        if (
            kind is PositionKind.HELD
            and cls not in dedesignated
            and _NOT_DESIGNATED.allows(
                era=request.era,
                location=StatementLocation.NOTES,
                role="held",
                cls=cls,
            )
        ):
            # Not-designated family (step 6f): held class, no designation, in a
            # designation-regime era; distinct from dedesignation (R-B6).
            text += " " + designation.not_designated_sentence(composer, cls)
            plan.not_designated.append(cls)
        return text

    near_classes: set[RiskClass] = set()
    for pair in request.cooccurrence.near_pairs:
        near_classes.add(pair.left)
        near_classes.add(pair.right)
        sentence, gap = _near_sentence(pair, rng)
        plan.blocks.append(sentence)
        plan.near.append((pair, gap))
        for cls in (pair.left, pair.right):
            plan.instruments.append(_instrument(cls, kind_of(cls), dedesignated))

    held = [
        cls
        for cls in RiskClass
        if kind_of(cls) in _POSITION_KINDS and cls not in near_classes
    ]
    if len(held) >= 2:
        first, second, rest = held[0], held[1], held[2:]
        plan.blocks.append(render_held(first) + " " + render_held(second))
        plan.conjoined = [first, second]
        for cls in (first, second):
            plan.instruments.append(_instrument(cls, kind_of(cls), dedesignated))
        for cls in rest:
            plan.blocks.append(render_held(cls))
            plan.split.append(cls)
            plan.instruments.append(_instrument(cls, kind_of(cls), dedesignated))
    elif len(held) == 1:
        cls = held[0]
        plan.blocks.append(render_held(cls))
        plan.split.append(cls)
        plan.instruments.append(_instrument(cls, kind_of(cls), dedesignated))

    mentions = [cls for cls in RiskClass if kind_of(cls) is PositionKind.MENTION_ONLY]
    if mentions:
        plan.blocks.append(
            " ".join(sentences.mention_sentence(composer, cls) for cls in mentions)
        )
        plan.mention_only = mentions

    nonuse = [cls for cls in RiskClass if kind_of(cls) is PositionKind.NONUSE]
    if nonuse:
        plan.blocks.append(
            " ".join(sentences.nonuse_sentence(composer, cls) for cls in nonuse)
        )
        plan.nonuse = nonuse

    plan.absent = [cls for cls in RiskClass if kind_of(cls) is PositionKind.ABSENT]
    return plan


def _render(plan: _Plan, request: SpecimenRequest) -> str:
    blocks = list(plan.blocks)
    if request.length_band is LengthBand.LONG:
        blocks.append(
            "The Company's risk management policies are reviewed by "
            "the treasury function and are described together with "
            "the positions they govern."
        )
    if request.length_band is LengthBand.SHORT:
        return " ".join(blocks)
    return "\n\n".join(blocks)


def compose(
    request: SpecimenRequest, *, era_register_version: str | None = None
) -> Specimen:
    """Realize a request co-occurrence pattern by construction.
    State assembles from the placement plan alone; with a persona, the
    request positions must equal the `project_actions` projection."""
    actions_by_class: dict[str, list[str]] = {}
    if request.persona is not None and request.actions:
        projected = project_actions(request.persona, request.actions)
        for cls in RiskClass:
            stated = request.positions.get(cls, PositionKind.ABSENT)
            if projected[cls] is not stated:
                raise ValueError(
                    f"request positions diverge from the action plan's "
                    f"projection for class {cls.value}: positions say "
                    f"{stated.value}, the plan projects "
                    f"{projected[cls].value}"
                )
        for action in request.actions:
            actions_by_class.setdefault(action.risk_class.value, []).append(
                action.kind.value
            )
    plan = _plan(request)
    text = _render(plan, request)
    counts = {cls: 0 for cls in RiskClass}
    for inst in plan.instruments:
        if inst.position in _POSITION_KINDS:
            counts[inst.risk_class] += 1
    state = StateRecord(
        seed=request.seed,
        era=request.era,
        era_register_version=(
            era_register_version
            if era_register_version is not None
            else register_version(request.era)
        ),
        scenario={
            "arm": None,
            "persona": request.persona.name if request.persona else None,
            "policy_coverage": (
                request.persona.policy_coverage if request.persona else None
            ),
            "trading_stance": (
                request.persona.trading_stance if request.persona else None
            ),
            "positions": {
                cls.value: kind.value for cls, kind in request.positions.items()
            },
            "length_band": request.length_band.value,
            "locations": [loc.value for loc in request.locations],
            "pattern": {
                "actions": actions_by_class,
                "conjoined": [cls.value for cls in plan.conjoined],
                "split": [cls.value for cls in plan.split],
                "mention_only": [cls.value for cls in plan.mention_only],
                "nonuse": [cls.value for cls in plan.nonuse],
                "not_designated": [cls.value for cls in plan.not_designated],
                "absent": [cls.value for cls in plan.absent],
                "near": [
                    {
                        "left": pair.left.value,
                        "right": pair.right.value,
                        "width": pair.width,
                        "gap_tokens": gap,
                    }
                    for pair, gap in plan.near
                ],
            },
        },
        instruments=tuple(plan.instruments),
        exposure_counts=counts,
        exposure_map={cls: counts[cls] > 0 for cls in RiskClass},
        realized_near_pairs=tuple(pair for pair, _gap in plan.near),
        json_summary={
            "derivatives": [
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in plan.instruments
            ],
            "arm": None,
        },
    )
    return Specimen(text=text, state=state)


# Evidence-tag patterns (M22) and risk-phrase glue (M23): each tag
# is an instrument beside a value, date, maturity, or transaction
# anchor at sentence width; state records prove the shape.
EVIDENCE_TAGS = (
    "AS_YEAR",  # instrument + "outstanding at" + date
    "FVY",  # instrument + "fair value" + quantity + year
    "NVY",  # instrument + "notional" + quantity + year
    "MAT_FUT",  # instrument + maturity verb + future year
    "ACT_YEAR",  # transaction verb + instrument + year
    "CONT_USE",  # use-verb + instrument, no date
)


def _simple_state(
    seed: int,
    era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...],
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if inst.position in _POSITION_KINDS:
            counts[inst.risk_class] += 1
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=instruments,
        exposure_counts=counts,
        exposure_map={cls: counts[cls] > 0 for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {"class": i.risk_class.value, "composition": i.composition}
                for i in instruments
            ],
            "arm": None,
        },
    )


def evidence_specimen(seed: int, era, cls: RiskClass, tag: str) -> Specimen:
    """One evidence-tag specimen, proved from state.
    The record names the tag and anchor components and carries the
    instrument with the dating the tag reads."""
    if tag not in EVIDENCE_TAGS:
        raise ValueError(
            f"unknown evidence tag {tag!r}; the taxonomy is {EVIDENCE_TAGS}"
        )
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    anchor = ANCHORS[cls]
    subject = composer.subj()
    year = composer.year
    amount = composer.rng.randint(5, 950)
    entry_year = None
    maturity_year = None
    if tag == "AS_YEAR":
        text = (
            f"{anchor.capitalize()} outstanding at {composer.date} had "
            f"an aggregate notional amount of ${amount} million."
        )
        shape = {"instrument": True, "outstanding_at": True, "date": year}
    elif tag == "FVY":
        text = (
            f"The fair value of {composer.possessive(subject)} {anchor} "
            f"was ${amount} million at {composer.date}."
        )
        shape = {
            "instrument": True,
            "fair_value": True,
            "quantity": amount,
            "year": year,
        }
    elif tag == "NVY":
        text = (
            f"The notional amount of {composer.possessive(subject)} "
            f"{anchor} was ${amount} million at {composer.date}."
        )
        shape = {"instrument": True, "notional": True, "quantity": amount, "year": year}
    elif tag == "MAT_FUT":
        maturity_year = year + composer.rng.randint(2, 12)
        text = (
            f"{composer.possessive(subject).capitalize()} {anchor} "
            f"mature at various dates through {maturity_year}."
        )
        shape = {"instrument": True, "maturity": True, "future_year": maturity_year}
    elif tag == "ACT_YEAR":
        entry_year = year
        entered = composer.verb("enter", "past", subject)
        text = (
            f"During {year}, {subject} {entered} into {anchor} under "
            f"its risk management program."
        )
        shape = {"instrument": True, "transaction": True, "year": year}
    else:  # CONT_USE
        use = composer.verb("use", "present", subject)
        text = (
            f"{subject} {use} {anchor} to manage its exposure to "
            f"{EXPOSURE_PHRASES[cls]}."
        )
        shape = {"instrument": True, "use_verb": True, "date": None}
    instrument = _instrument(cls, PositionKind.HELD, set(), entry_year, maturity_year)
    state = _simple_state(
        seed,
        era,
        {
            "family": "evidence_tag",
            "evidence_tag": tag,
            "class": cls.value,
            "anchor_shape": shape,
        },
        (instrument,),
    )
    return Specimen(text=text, state=state)


# Risk-phrase glue sets (M23), from the tagger shared_context
# builder: generic risk glue crossed with class-specific glue.
_GLUE_VERBS = ("manage", "mitigate", "reduce", "hedge")
_CLASS_GLUE: dict[RiskClass, tuple[str, ...]] = {
    RiskClass.IR: (
        "interest rate risk",
        "fluctuations in benchmark interest rates",
        "movements in the yield curve",
        "interest rate exposure on its variable-rate debt",
    ),
    RiskClass.FX: (
        "foreign currency risk",
        "fluctuations in foreign currency exchange rates",
        "the effect of currency movements on its foreign operations",
    ),
    RiskClass.CP: (
        "commodity price risk",
        "fluctuations in natural gas and crude oil prices",
        "the cost of its forecasted commodity purchases",
    ),
    RiskClass.CR: (
        "counterparty credit risk",
        "credit exposure to its counterparties",
        "the credit risk inherent in its loan portfolio",
    ),
    RiskClass.EQ: (
        "equity market risk",
        "fluctuations in the market price of its common stock",
        "exposure to changes in equity prices",
    ),
}

GLUE_CONFIGURATIONS = ("true_class", "elsewhere", "absent")


def glue_specimen(seed: int, era, cls: RiskClass, configuration: str) -> Specimen:
    """A generic-term specimen in a glue configuration (M23).
    Risk phrase assigns the true class, points elsewhere, or is absent;
    state proves the caller class whatever the glue says."""
    if configuration not in GLUE_CONFIGURATIONS:
        raise ValueError(
            f"unknown glue configuration {configuration!r}; "
            f"the configurations are {GLUE_CONFIGURATIONS}"
        )
    rng = random.Random(seed)
    composer = _Composer(
        SpecimenRequest(seed=seed, era=era, positions={cls: PositionKind.HELD})
    )
    subject = composer.subj()
    use = composer.verb("use", "present", subject)
    glue_cls: RiskClass | None
    if configuration == "true_class":
        glue_cls = cls
    elif configuration == "elsewhere":
        glue_cls = rng.choice([c for c in RiskClass if c is not cls])
    else:
        glue_cls = None
    if glue_cls is None:
        text = (
            f"{subject} {use} derivative contracts in the ordinary "
            f"course of its business."
        )
    else:
        verb = rng.choice(_GLUE_VERBS)
        phrase = rng.choice(_CLASS_GLUE[glue_cls])
        text = (
            f"{subject} {use} derivative contracts to {verb} its exposure to {phrase}."
        )
    instrument = InstrumentState(
        risk_class=cls,
        composition="generic_derivative",
        position=PositionKind.HELD,
    )
    state = _simple_state(
        seed,
        era,
        {
            "family": "risk_phrase_glue",
            "glue": {
                "instrument_class": cls.value,
                "glue_class": glue_cls.value if glue_cls is not None else None,
                "configuration": configuration,
            },
        },
        (instrument,),
    )
    return Specimen(text=text, state=state)
