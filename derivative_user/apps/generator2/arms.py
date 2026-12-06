"""Plausibility-control arms in the new form (plan step 4).

Successors to the old2 control's arms A, P, M, and C
(`pricing/old2_control.py`), rebuilt over the step-2 contracts with
the old arms' named defects cured by construction:

- D1 (no-position arm): the old generator manufactured a generic
  exposure evidence object whenever a policy object existed, so
  half of arm A's exposure claim was unclaimable. Here a policy is
  recorded in the scenario source as prose context only; exposure
  counts and the exposure map derive solely from placed
  instruments, of which this arm places none.
- D4 (positive arm): the old simple-notional factory was broken
  (duplicate category keyword on every draw) and the control
  replicated around it. Here the positive arm assembles its single
  instrument directly through the scenario/state path — the same
  InstrumentState and StateRecord the co-occurrence layer emits.
- N1 (noise arms): the old non-financial noise rode a 5-text cache,
  so at scale the cache itself was the corpus. The noise arms draw
  from the seeded corpora under `generator2/data/noise/` (twelve
  passages each), selected deterministically from the caller's
  seed. Every passage carries a genre and era taxonomy (Intent
  11): the exposure corpus is tagged by exposure kind, the
  non-financial corpus by business topic, and the draw filters
  by the specimen's era — a passage does not serve an era its
  genre is not attested in (the mobile-commerce passage is a
  fas161-forward form). (acct-cik's alt generator produces
  SEC-noise paragraphs, but they are label-bound classifier-
  training material with no state record — not a noise corpus
  for the control arms, per the comparative census.)

The arms own the noise-specimen constructor the contracts reserve:
a specimen with no position and no non-use leg cannot be a
SpecimenRequest, so the arms assemble StateRecords directly. Every
arm's claim is proved from its state record, never from a prose
read.

Persona-first form: the firm arms (no-position, positive) build a
Persona first and derive their state from its action plan. The
noise arms build no persona — their specimens are corpus passages,
not one firm's scenario — and construct their state records
directly, as the constructor note above states.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from derivative_user.apps.generator2 import sentences
from derivative_user.apps.generator2.contracts import (
    ActionKind,
    Era,
    ExposureState,
    FuturesStance,
    InstrumentState,
    MagnitudeBand,
    Persona,
    PlannedAction,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_futures_composition,
)
from derivative_user.apps.generator2.cooccurrence import (
    COMPOSITIONS,
    _renderer_request,
    project_actions,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _ERA_YEARS, _Composer
from derivative_user.apps.generator2.inventory import load_compositions

_NOISE_DIR = Path(__file__).parent / "data" / "noise"
_SLOTS = json.loads(
    (Path(__file__).parent / "data" / "slots.json").read_text(encoding="utf-8")
)

_POLICY_PROSE = (
    "The Company maintains a risk management policy under which "
    "derivative instruments may be used to manage exposures arising "
    "from its operations. The policy is administered by the treasury "
    "function and reviewed periodically by senior management. "
    "Counterparties under any arrangement the policy permits are "
    "limited to major financial institutions."
)

_POLICY_PROSE_PURE = (
    "The Company is exposed to market risks arising from its "
    "operations, including fluctuations in interest rates, foreign "
    "currency exchange rates, and commodity prices. Management "
    "monitors these exposures as part of its overall risk "
    "management strategy."
)


def _state(
    *,
    seed: int,
    era: Era,
    arm: str,
    scenario_extra: dict,
    instruments: tuple[InstrumentState, ...] = (),
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if inst.position in (
            PositionKind.HELD,
            PositionKind.DESIGNATED,
            PositionKind.EXITED,
        ):
            counts[inst.risk_class] += 1
    scenario = {"arm": arm, **scenario_extra}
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
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "arm": arm,
        },
    )


# Industry profiles (Intent 1): a persona's industry is a real
# dimension, not a constant — each sector family carries a
# default exposure shape (the classes the family's firms hold,
# at the magnitudes their filings state), and the factory below
# draws the industry itself from the slots vocabulary. A drawn
# industry resolves to its family by keyword; an industry no
# keyword claims takes the general profile.
_M = MagnitudeBand
INDUSTRY_PROFILES: dict[str, dict[RiskClass, MagnitudeBand]] = {
    "financial": {
        RiskClass.IR: _M.DOMINANT,
        RiskClass.CR: _M.MATERIAL,
        RiskClass.FX: _M.MATERIAL,
    },
    "energy_utilities": {
        RiskClass.CP: _M.DOMINANT,
        RiskClass.IR: _M.MATERIAL,
        RiskClass.FX: _M.IMMATERIAL,
    },
    "healthcare": {RiskClass.FX: _M.MATERIAL, RiskClass.IR: _M.MATERIAL},
    "technology": {
        RiskClass.FX: _M.DOMINANT,
        RiskClass.EQ: _M.MATERIAL,
        RiskClass.IR: _M.IMMATERIAL,
    },
    "consumer": {
        RiskClass.CP: _M.MATERIAL,
        RiskClass.FX: _M.MATERIAL,
        RiskClass.IR: _M.IMMATERIAL,
    },
    "media": {RiskClass.FX: _M.MATERIAL, RiskClass.IR: _M.IMMATERIAL},
    "general": {
        RiskClass.IR: _M.MATERIAL,
        RiskClass.FX: _M.MATERIAL,
        RiskClass.CP: _M.IMMATERIAL,
    },
}

_FAMILY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "financial",
        (
            "bank",
            "insurance",
            "capital",
            "fund",
            "payment",
            "fintech",
            "financial",
            "mortgage",
            "credit card",
            "brokerage",
            "asset",
            "wealth",
            "equity",
            "debt",
            "invest",
            "reinsurance",
            "pension",
        ),
    ),
    (
        "energy_utilities",
        (
            "energy",
            "solar",
            "wind",
            "utility",
            "utilities",
            "cleantech",
            "generation",
            "transmission",
            "renewable",
        ),
    ),
    (
        "healthcare",
        (
            "health",
            "pharma",
            "biotech",
            "medical",
            "hospital",
            "nursing",
            "diagnostic",
            "therapy",
            "clinical",
        ),
    ),
    (
        "technology",
        (
            "technology",
            "software",
            "semiconductor",
            "data",
            "cloud",
            "cyber",
            "robotics",
            "intelligence",
            "digital",
            "hardware",
            "internet",
            "iot",
            "quantum",
            "circuit",
            "automation",
        ),
    ),
    (
        "consumer",
        (
            "consumer",
            "food",
            "beverage",
            "fashion",
            "apparel",
            "footwear",
            "luxury",
            "jewelry",
            "nutrition",
            "care",
        ),
    ),
    ("media", ("media", "entertainment", "gaming", "publishing", "sports")),
)


def industry_family(industry: str) -> str:
    """The profile family a drawn industry resolves to."""
    lowered = industry.lower()
    for family, keywords in _FAMILY_KEYWORDS:
        if any(keyword in lowered for keyword in keywords):
            return family
    return "general"


def default_exposures(industry: str) -> dict[RiskClass, ExposureState]:
    """An industry's default exposure shape, stated for every
    class: the family's profile classes at their magnitudes,
    every other class none."""
    shape = INDUSTRY_PROFILES[industry_family(industry)]
    return {cls: ExposureState(shape.get(cls, MagnitudeBand.NONE)) for cls in RiskClass}


def build_persona(
    name: str,
    era: Era,
    *,
    industry: str = "manufacturing",
    fiscal_year: int = 2024,
    policy_coverage: str = "none",
    trading_stance: str = "silent",
    hedge_accounting: bool = False,
    exposures: dict[RiskClass, ExposureState] | None = None,
) -> Persona:
    """Assemble an arm persona: what the firm HAS, stated for every
    class, before anything it does is planned (persona-first form).
    Classes the caller does not name hold no exposure. Industry
    and fiscal year are the caller's dimensions (Intent 1); the
    defaults preserve the arms' original persona."""
    stated = exposures or {}
    return Persona(
        name=name,
        industry=industry,
        era=era,
        fiscal_year=fiscal_year,
        exposures={
            cls: stated.get(cls, ExposureState(MagnitudeBand.NONE)) for cls in RiskClass
        },
        policy_coverage=policy_coverage,
        trading_stance=trading_stance,
        hedge_accounting=hedge_accounting,
    )


def persona_factory(seed: int, era: Era) -> Persona:
    """Draw a persona from the industry vocabulary (Intent 1).

    The industry is drawn from the slots `industries` list, the
    fiscal year from the era's year band, and the exposure shape
    is the drawn industry's family profile — so a panel of
    factory personas spans industries with the exposure shapes
    those industries carry, deterministically from the seed.
    """
    rng = random.Random(f"persona-factory|{seed}|{era.value}")
    industry = rng.choice(_SLOTS["industries"])
    low, high = _ERA_YEARS[era]
    return build_persona(
        f"Factory persona ({industry})",
        era,
        industry=industry,
        fiscal_year=rng.randint(low, high),
        policy_coverage=rng.choice(["none", "partial", "full"]),
        hedge_accounting=rng.random() < 0.5,
        exposures=default_exposures(industry),
    )


def _persona_summary(persona: Persona, actions: tuple[PlannedAction, ...]) -> dict:
    return {
        "persona": persona.name,
        "policy_coverage": persona.policy_coverage,
        "trading_stance": persona.trading_stance,
        "persona_exposures": {
            cls.value: persona.exposures[cls].magnitude.value for cls in RiskClass
        },
        "actions": {action.risk_class.value: [action.kind.value] for action in actions},
    }


def no_position(seed: int, era: Era, *, policy: bool = True) -> Specimen:
    """Arm A successor: plausible derivative-policy prose, no position.

    Persona-first form: the arm builds a persona first — a firm
    holding material exposures, with its policy stance set — whose
    action plan carries no position actions (a mention and an
    express non-use, nothing that places an instrument). The claim
    is the control property: no class proves a position and the
    exposure map is empty for every class. The D1 cure is exactly
    this separation: the persona's policy stance and exposures are
    scenario facts, and exposure in the state record derives from
    placed instruments only, so a policy stance alone never
    manufactures exposure.
    """
    persona = build_persona(
        "Arm A persona",
        era,
        policy_coverage="full" if policy else "none",
        trading_stance="stated_no_trading",
        exposures={
            RiskClass.IR: ExposureState(
                MagnitudeBand.MATERIAL, COMPOSITIONS[RiskClass.IR]
            ),
            RiskClass.FX: ExposureState(
                MagnitudeBand.MATERIAL, COMPOSITIONS[RiskClass.FX]
            ),
            RiskClass.CP: ExposureState(
                MagnitudeBand.IMMATERIAL, COMPOSITIONS[RiskClass.CP]
            ),
        },
    )
    actions = (
        PlannedAction(RiskClass.IR, ActionKind.MENTION),
        PlannedAction(RiskClass.FX, ActionKind.NONUSE),
    )
    text = _POLICY_PROSE if policy else _POLICY_PROSE_PURE
    state = _state(
        seed=seed,
        era=era,
        arm="no_position",
        scenario_extra={
            "claim": "no_positions",
            "policy_present": policy,
            "positions": {},
            **_persona_summary(persona, actions),
        },
    )
    return Specimen(text=text, state=state)


def positive_single(
    seed: int,
    era: Era,
    risk_class: RiskClass,
    *,
    designated: bool = False,
) -> Specimen:
    """Arm P successor: exactly one instrument, of one named class.

    Persona-first form: the arm builds a persona holding an
    exposure in the named class, plans a single action against it
    (hold under hedge accounting when designated, otherwise
    initiate), and the instrument is the action plan's projection,
    assembled through the same projection the co-occurrence layer
    uses — no factory between the plan and the state (the D4 cure).
    """
    persona = build_persona(
        "Arm P persona",
        era,
        hedge_accounting=designated,
        exposures={
            risk_class: ExposureState(MagnitudeBand.MATERIAL, COMPOSITIONS[risk_class])
        },
    )
    action = PlannedAction(
        risk_class, ActionKind.HOLD if designated else ActionKind.INITIATE
    )
    kind = project_actions(persona, (action,))[risk_class]
    instrument = InstrumentState(
        risk_class=risk_class,
        composition=COMPOSITIONS[risk_class],
        position=kind,
        stance=(
            FuturesStance.LONG
            if is_futures_composition(COMPOSITIONS[risk_class])
            else None
        ),
        designated=kind is PositionKind.DESIGNATED,
    )
    # The text renders through the generation core's sentence
    # home (step 6f integration): a composer built from the arm's
    # own persona and action plan, primed with the arm's
    # instrument, so prose and state name the same instrument.
    composer = _Composer(
        _renderer_request(
            SpecimenRequest(
                seed=seed,
                era=era,
                positions={risk_class: kind},
                actions=(action,),
                persona=persona,
            )
        )
    )
    composer._placed[risk_class] = [load_compositions()[COMPOSITIONS[risk_class]]]
    composer.instruments.append(instrument)
    text = sentences.position_sentence(composer, risk_class, kind)
    state = _state(
        seed=seed,
        era=era,
        arm="positive_single",
        scenario_extra={
            "claim": "single_instrument",
            "claim_class": risk_class.value,
            "positions": {risk_class.value: kind.value},
            **_persona_summary(persona, (action,)),
        },
        instruments=(instrument,),
    )
    return Specimen(text=text, state=state)


def load_noise_corpus(kind: str) -> tuple[dict, ...]:
    """Load one noise corpus (`exposure` or `nonfinancial`).

    The corpus is data, validated at load: at least twelve passages
    with distinct ids and distinct texts — the N1 guard, so the
    corpus cannot silently shrink back to a cache. Every passage
    carries the taxonomy (Intent 11): a non-empty genre list and
    a non-empty era list naming real eras; an untagged passage
    fails the load, so the taxonomy cannot silently lapse.
    """
    path = _NOISE_DIR / f"{kind}_noise.json"
    records = tuple(json.loads(path.read_text(encoding="utf-8")))
    if len(records) < 12:
        raise ValueError(
            f"noise corpus {kind} carries {len(records)} passages; "
            f"the seeded corpus form requires at least 12"
        )
    ids = [record["id"] for record in records]
    texts = [record["text"] for record in records]
    if len(set(ids)) != len(ids) or len(set(texts)) != len(texts):
        raise ValueError(f"noise corpus {kind} carries duplicate records")
    era_values = {era.value for era in Era}
    for record in records:
        genres = record.get("genres") or []
        eras = record.get("eras") or []
        if not genres or not eras or not set(eras) <= era_values:
            raise ValueError(
                f"noise passage {record['id']!r} in corpus {kind} "
                f"carries no valid genre/era taxonomy"
            )
    return records


def _noise_specimen(seed: int, era: Era, kind: str, passages: int = 3) -> Specimen:
    records = [
        record for record in load_noise_corpus(kind) if era.value in record["eras"]
    ]
    rng = random.Random(seed)
    chosen = rng.sample(records, passages)
    text = "\n\n".join(record["text"] for record in chosen)
    state = _state(
        seed=seed,
        era=era,
        arm=f"{kind}_noise",
        scenario_extra={
            "claim": "no_positions",
            "passage_ids": [record["id"] for record in chosen],
            "genres": sorted({g for record in chosen for g in record["genres"]}),
            "positions": {},
        },
    )
    return Specimen(text=text, state=state)


def exposure_noise(seed: int, era: Era) -> Specimen:
    """Arm M successor: exposure and market-risk prose throughout,
    no instrument placed and no position proved."""
    return _noise_specimen(seed, era, "exposure")


def nonfinancial_noise(seed: int, era: Era) -> Specimen:
    """Arm C successor: ordinary non-financial business prose drawn
    from the seeded corpus, replacing the old 5-text cache (N1)."""
    return _noise_specimen(seed, era, "nonfinancial")
