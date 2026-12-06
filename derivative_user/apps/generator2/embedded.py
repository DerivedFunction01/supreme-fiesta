"""Classed embedded-derivative families (plan step 6f, E2).

Bifurcation is the gate (register R-B7, matrix Intent 20): an
embedded feature's truth is decided by its bifurcation fact, not
by its prose family. The union build's embedded prose was a
generic assessment paragraph with no classed instrument behind it
(coverage F15: state a gap, prose partial). This module is the
classed realization, built on the step-6a contracts facts
(`InstrumentState.embedded` / `bifurcated`):

- bifurcated: the feature is recorded separately from its host
  and carries a position in its class — the state record proves
  it under `<class>.embedded`, the scenario naming the feature;
- unbifurcated: the feature is non-usage — the prose states the
  clearly-and-closely-related conclusion and no bifurcation, and
  the state record carries the feature as mention-only, proving
  no position (the contracts refuse a position kind on an
  unbifurcated feature by construction).

The generate() composer's document-level embedded family keeps
its generic assessment form: that family's specimens already
carry their positions, and its count proofs forbid a document
family placing instruments of its own. The classed narrative
with state lives here.

The feature composition keys (`EMBEDDED_KEYS`) are homed in this
module, deliberately outside the shared composition inventory:
the composer's per-class draw pool is that inventory, and a
feature record in it would be drawn as an ordinary holding. The
state record's composition string carries the key homed here.
"""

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
    """One classed embedded-derivative specimen.

    `bifurcated` is the specimen's governing fact, stated by the
    caller: the prose, the instrument state, and the scenario's
    embedded record all derive from it, so the three cannot
    diverge.
    """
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
