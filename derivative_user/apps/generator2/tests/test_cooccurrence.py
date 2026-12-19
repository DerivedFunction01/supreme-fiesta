"""CooccurrenceSpec: priced widths and state proofs (spec §3.5)."""

from __future__ import annotations

import pytest
from generator2 import engine
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    NonuseSemantics,
    RiskClass,
)
from generator2.cooccurrence import (
    AndExpr,
    CooccurrenceSpec,
    LegExpr,
    NearPair,
    NotExpr,
    describe_jobs,
    prove,
)
from generator2.fills import _near_pair_failures
from generator2.records import Provenance, Refusal
from generator2.state import build_state
from generator2.stock.templates import TemplateRecord


def test_near_widths_are_the_priced_set() -> None:
    for width in (6, 8, 10, 15, 20, 35):
        assert NearPair("notional", "fair value", width).width == width
    with pytest.raises(Refusal, match="not a priced width"):
        NearPair("notional", "fair value", 7)


def test_prove_conjunction_and_not(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.IR,
                instrument="interest_rate_swap",
            ),
        )
    )
    record = build_state(persona, plan)
    spec = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                NotExpr(LegExpr(RiskClass.CR, "position")),
            )
        ),
        near_pairs=(NearPair("notional", "fair value", 15),),
    )
    result = prove(spec, record)
    assert result.ok
    assert result.near_pair_obligations == spec.near_pairs

    failing = prove(CooccurrenceSpec(root=LegExpr(RiskClass.FX, "position")), record)
    assert not failing.ok and failing.failures


def test_prove_gen_position_reads_the_gen_truth(persona) -> None:
    # GEN presence is the gen truth (M6): a generic holding proves a gen
    # position leg and defeats a gen absence leg; no GEN position is placed.
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.GEN,
                instrument="generic_swap",
            ),
        )
    )
    record = build_state(persona, plan)
    assert record.gen_truth and not record.positions_for(RiskClass.GEN)
    assert prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "position")), record).ok
    assert not prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "absent")), record).ok

    nonuse = build_state(
        persona,
        ActionPlan(
            legs=(
                ActionLeg(
                    kind=ActionKind.NONUSE,
                    risk_class=RiskClass.GEN,
                    nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
                ),
            )
        ),
    )
    assert prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "absent")), nonuse).ok


def test_describe_jobs_flattens_required_legs() -> None:
    spec = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                NotExpr(LegExpr(RiskClass.CR, "position")),
            )
        )
    )
    jobs = {(j.risk_class, j.presence) for j in describe_jobs(spec)}
    assert jobs == {(RiskClass.IR, "position"), (RiskClass.CR, "absent")}


# -- ENear span width, band 7-10 (G2G-006): generation side ---------------
# Start-index distance 7-10 misses width 6, realizes at width 10.

_ENEAR_INSTRUMENT = "zorpswap"
_ENEAR_FILLERS = (
    "alpha",
    "bravo",
    "charlie",
    "delta",
    "echo",
    "foxtrot",
    "golf",
    "hotel",
    "india",
    "juliet",
    "kilo",
)
_ENEAR_PARTNERS = ("settled", "terminated", "novated")


def _enear_sentence(distance: int, partner: str) -> str:
    """One sentence with the instrument at token 0 and the exit partner
    at token ``distance`` (start-distance exactly ``distance``)."""
    fillers = " ".join(_ENEAR_FILLERS[: distance - 1])
    return f"{_ENEAR_INSTRUMENT} {fillers} {partner} thereafter."


def _enear_spec(partner: str, width: int) -> CooccurrenceSpec:
    return CooccurrenceSpec(
        root=LegExpr(RiskClass.IR, "position"),
        near_pairs=(NearPair(_ENEAR_INSTRUMENT, partner, width),),
    )


def _enear_render(distance: int, partner: str) -> engine.RenderResult:
    # The real RenderResult: _near_pair_failures reads only .text.
    return engine.RenderResult(
        text=_enear_sentence(distance, partner),
        record_key="ir/exits:t_enear_span",
    )


@pytest.mark.parametrize("distance", (7, 8, 9, 10))
def test_enear_exit_pair_band_7_to_10_misses_6_realizes_10(distance: int) -> None:
    partner = _ENEAR_PARTNERS[distance % len(_ENEAR_PARTNERS)]
    render = _enear_render(distance, partner)
    failures = _near_pair_failures(_enear_spec(partner, 6), (render,))
    assert len(failures) == 1
    assert "does not realize within width 6" in failures[0]
    assert _near_pair_failures(_enear_spec(partner, 10), (render,)) == ()


def test_enear_exit_pair_each_partner_at_distance_9() -> None:
    # Every settled exit partner form, not only the parametrized draw.
    for partner in _ENEAR_PARTNERS:
        render = _enear_render(9, partner)
        assert _near_pair_failures(_enear_spec(partner, 6), (render,))
        assert _near_pair_failures(_enear_spec(partner, 10), (render,)) == ()


def test_enear_boundary_distances_6_and_11() -> None:
    partner = "settled"
    at_six = _enear_render(6, partner)
    assert _near_pair_failures(_enear_spec(partner, 6), (at_six,)) == ()
    at_eleven = _enear_render(11, partner)
    assert _near_pair_failures(_enear_spec(partner, 10), (at_eleven,))
    assert _near_pair_failures(_enear_spec(partner, 15), (at_eleven,)) == ()


def _enear_bucket_width(distance: int, partner: str) -> int | None:
    """The width _leaf_shapes buckets one instrument/paradigm pair to:
    the smallest priced width >= the pair's start-distance."""
    record = TemplateRecord(
        id="t_enear_span",
        skeleton="",
        slots={},
        classes=("ir",),
        eras=("fas161",),
        realizes=(),
        grounds="",
        category="ir",
        provenance=Provenance(source="S6", evidence="enear span test record"),
    )
    fills = (
        engine.SlotFill(
            "instrument", "entity", "instruments", _ENEAR_INSTRUMENT, "zorpswap_comp"
        ),
        engine.SlotFill("exit", "paradigm", "settle:exit", partner, "settle:past"),
    )
    shapes = engine._leaf_shapes(
        record,
        "ir/exits:t_enear_span",
        _enear_sentence(distance, partner),
        fills,
    )
    near = [s for s in shapes if s.kind == "near"]
    assert len(near) == 1
    assert near[0].a == _ENEAR_INSTRUMENT and near[0].b == partner
    return near[0].width


@pytest.mark.parametrize(
    "distance,expected_width",
    ((6, 6), (7, 8), (8, 8), (9, 10), (10, 10), (11, 15)),
)
def test_enear_leaf_shapes_buckets_to_smallest_priced_width(
    distance: int, expected_width: int
) -> None:
    assert _enear_bucket_width(distance, "settled") == expected_width
