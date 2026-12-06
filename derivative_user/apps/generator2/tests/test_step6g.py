"""Step-6g tests: the futures stance fact (register R-B11).

A commodity futures position grounds CP on the filer's stance as
a party to the contract — long or short — not on the CFTC frame.
The contracts carry the stance on the instrument state; the
grounding read is `is_position_instrument` / `proves_position`,
never a prose read. The frame-only form (registration, clearing,
exchange membership, no stance) is the `fp_cftc_frame`
false-positive family and grounds nothing.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    InstrumentState,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StateRecord,
    is_futures_composition,
    is_position_instrument,
)
from derivative_user.apps.generator2.falsepos import fp_specimen
from derivative_user.apps.generator2.generate import generate


def _record(instruments) -> StateRecord:
    return StateRecord(
        seed=1,
        era=Era.FAS161,
        era_register_version="fas161-1",
        scenario={},
        instruments=tuple(instruments),
        exposure_counts={cls: 0 for cls in RiskClass},
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={},
    )


def _futures(**overrides) -> InstrumentState:
    kwargs = {
        "risk_class": RiskClass.CP,
        "composition": "commodity_futures",
        "position": PositionKind.HELD,
    }
    kwargs.update(overrides)
    return InstrumentState(**kwargs)


# -- the stance fact and its construction rules -----------------------


def test_futures_composition_keys_are_the_inventory_suffix():
    assert is_futures_composition("commodity_futures")
    assert is_futures_composition("fx_futures")
    assert is_futures_composition("crypto_futures")
    assert not is_futures_composition("commodity_forward")
    assert not is_futures_composition("interest_rate_swap")


def test_long_stance_grounds_cp():
    inst = _futures(stance=FuturesStance.LONG)
    assert is_position_instrument(inst)
    assert _record([inst]).proves_position(RiskClass.CP)


def test_short_stance_grounds_cp():
    inst = _futures(stance=FuturesStance.SHORT)
    assert is_position_instrument(inst)
    assert _record([inst]).proves_position(RiskClass.CP)


def test_designated_and_exited_futures_carry_a_stance():
    designated = _futures(position=PositionKind.DESIGNATED, stance=FuturesStance.LONG)
    exited = _futures(position=PositionKind.EXITED, stance=FuturesStance.SHORT)
    assert is_position_instrument(designated)
    assert is_position_instrument(exited)


def test_futures_without_stance_grounds_nothing():
    # The state-level frame-only form: a futures row in a position
    # kind but with no party stance is the regulatory frame only.
    inst = _futures()
    assert inst.stance is None
    assert not is_position_instrument(inst)
    assert not _record([inst]).proves_position(RiskClass.CP)


def test_stance_on_a_non_futures_instrument_is_refused():
    with pytest.raises(ValueError, match="stance"):
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
            stance=FuturesStance.LONG,
        )


def test_stance_on_a_mention_or_nonuse_leg_is_refused():
    with pytest.raises(ValueError, match="stance"):
        _futures(position=PositionKind.MENTION_ONLY, stance=FuturesStance.LONG)
    with pytest.raises(ValueError, match="stance"):
        _futures(position=PositionKind.NONUSE, stance=FuturesStance.SHORT)


# -- generation: stance in state, the filer's side in prose -----------


def _futures_specimen():
    """The first seeded CP specimen whose placement holds futures."""
    for seed in range(20261300, 20261400):
        specimen = generate(
            SpecimenRequest(
                seed=seed,
                era=Era.FAS161,
                positions={RiskClass.CP: PositionKind.HELD},
            )
        )
        placed = [
            i
            for i in specimen.state.instruments
            if is_futures_composition(i.composition)
        ]
        if placed:
            return specimen, placed
    raise AssertionError("no seeded CP specimen placed a futures instrument")


def test_generated_futures_carry_stance_and_ground_cp():
    specimen, placed = _futures_specimen()
    assert all(i.stance is not None for i in placed)
    assert specimen.state.proves_position(RiskClass.CP)
    assert specimen.state.exposure_map[RiskClass.CP]


def test_generated_stance_is_stated_in_prose_from_state():
    specimen, placed = _futures_specimen()
    sides = {i.stance for i in placed}
    if sides == {FuturesStance.LONG, FuturesStance.SHORT}:
        assert "long and short positions" in specimen.text
        assert "contracts bought and sold" in specimen.text
    elif FuturesStance.LONG in sides:
        assert "long positions" in specimen.text
        assert "contracts bought" in specimen.text
    else:
        assert "short positions" in specimen.text
        assert "contracts sold" in specimen.text
    # The register's party markers ride with the stance: the
    # filer's own margin and its own gains and losses.
    assert "margin of $" in specimen.text
    assert "gains and losses on them were recognized in earnings" in specimen.text


def test_generated_stance_specimen_is_deterministic():
    first, _ = _futures_specimen()
    second = generate(
        SpecimenRequest(
            seed=first.state.seed,
            era=Era.FAS161,
            positions={RiskClass.CP: PositionKind.HELD},
        )
    )
    assert second.text == first.text
    assert second.state.instruments == first.state.instruments


# -- the frame-only variant: an FP family, grounding nothing ----------


def test_cftc_frame_specimen_names_futures_and_grounds_nothing():
    specimen = fp_specimen("fp_cftc_frame", seed=7, era=Era.FAS161)
    assert "Commodity Futures Trading Commission" in specimen.text
    assert "commodity futures" in specimen.text
    assert specimen.state.instruments == ()
    assert not specimen.state.proves_position(RiskClass.CP)
    assert specimen.state.scenario["truth"] == "no_position"
    assert specimen.state.scenario["fp_family"] == "fp_cftc_frame"
