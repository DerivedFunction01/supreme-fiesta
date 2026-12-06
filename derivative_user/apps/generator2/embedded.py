"""Classed embedded-derivative families (plan step 6f, E2). Bifurcation is the gate
(register R-B7, matrix Intent 20): an embedded feature's truth is decided by its
bifurcation fact, not by its prose family."""

from __future__ import annotations

import json

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))

EMBEDDED_KEYS = {cls: f"{cls.value.lower()}_embedded_feature" for cls in RiskClass}


def embedded_specimen(
    seed: int, era: Era, cls: RiskClass, *, bifurcated: bool
) -> Specimen:
    """One embedded-derivative specimen. `bifurcated` is the specimen's governing
    fact, stated by the caller: the prose, the instrument state, and the scenario's
    embedded record all derive from it, so the three cannot diverge."""
    request = SpecimenRequest(
        seed=seed,
        era=era,
        positions={cls: PositionKind.HELD if bifurcated else PositionKind.NONUSE},
    )
    composer = _Composer(request)
    subject = composer.subj()
    hosts = composer.rng.choice(_SLOTS["host_contracts"])
    key = EMBEDDED_KEYS[cls]
    if bifurcated:
        recorded = composer.engine.place("record", "past_participle")
        text = (
            f"Certain of {composer.possessive(subject)} {hosts} "
            f"contain an embedded derivative feature that is not "
            f"clearly and closely related to the host contract. "
            f"The feature is bifurcated from the host contract "
            f"and is {recorded} separately as a derivative "
            f"instrument at fair value, with changes in fair value "
            f"recognized in earnings."
        )
        instrument = InstrumentState(
            risk_class=cls,
            composition=key,
            position=PositionKind.HELD,
            embedded=True,
            bifurcated=True,
        )
    else:
        text = (
            f"Certain of {composer.possessive(subject)} {hosts} "
            f"contain embedded features whose economic "
            f"characteristics and risks are clearly and closely "
            f"related to those of the host contracts. The "
            f"features are not bifurcated and are not recorded "
            f"separately from the host contracts."
        )
        instrument = InstrumentState(
            risk_class=cls,
            composition=key,
            position=PositionKind.MENTION_ONLY,
            embedded=True,
            bifurcated=False,
        )
    counts = {c: 0 for c in RiskClass}
    if is_position_instrument(instrument):
        counts[cls] = 1
    state = StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario={
            "family": "embedded_classed",
            "embedded": {
                "class": cls.value,
                "feature": f"{cls.value.lower()}.embedded",
                "bifurcated": bifurcated,
            },
            "positions": {cls.value: instrument.position.value},
        },
        instruments=(instrument,),
        exposure_counts=counts,
        exposure_map={c: counts[c] > 0 for c in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {
                    "class": cls.value,
                    "composition": key,
                    "position": instrument.position.value,
                }
            ],
            "stub": False,
        },
    )
    return Specimen(text=text, state=state)
