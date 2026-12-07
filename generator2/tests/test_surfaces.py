"""The thin surfaces — falsepos, contexts, standards: each renders
its family's records through the one engine over an empty plan, so
a surface specimen carries text and trace but stands no position
and discharges no obligation."""

from __future__ import annotations

from generator2 import contexts, falsepos, standards
from generator2.contracts import EraId


def test_falsepos_specimen_creates_nothing() -> None:
    spec = falsepos.render_specimen(5, EraId.FAS133)
    assert spec.text
    assert all(r.record_key.startswith("falsepos/") for r in spec.renders)
    assert spec.state.positions == ()
    assert spec.state.corroborations == ()


def test_contexts_specimen_renders_genre() -> None:
    spec = contexts.render_specimen(5, EraId.PRE2001, genre="genres-pre2001")
    assert spec.text
    assert all(r.record_key.startswith("contexts/") for r in spec.renders)
    assert spec.state.positions == ()


def test_contexts_records_carry_no_unbound_state_slots() -> None:
    # Step-6 fan-in cure (the contexts G-15 class): a contexts
    # record renders over an empty plan, so a state slot sourced
    # from a placed position's facts (notional / position_form /
    # maturity_date) can never bind — 125 such slots stood in the
    # contexts tree (biz_market_cap and comp_metric_award are the
    # named specimens) and every record carrying one raised
    # UnresolvedReference on the surface. They now draw from the
    # amounts array under a named context, and the whole surface
    # sweeps clean in every era.
    from generator2 import templates

    fact_sources = {"notional", "position_form", "maturity_date"}
    for key, record in templates.load_templates().items():
        if not record.scope.startswith("contexts"):
            continue
        for slot_name, slot in record.slots.items():
            assert not (slot.kind == "state" and slot.source in fact_sources), (
                f"{key}:{slot_name} still binds state field {slot.source!r}"
            )
    for era in EraId:
        for seed in range(10):
            specimen = contexts.render_specimen(seed, era)
            assert specimen.text


def test_standards_specimen_files_under_its_pronouncement() -> None:
    # The pronouncement filter selects the pronouncement's own
    # family: a record that merely references SFAS 133 inside an
    # amendment of it is not an SFAS 133 record.
    spec = standards.render_specimen(
        5, EraId.PRE2001, pronouncement="sfas-133", phase="announcement"
    )
    assert spec.text
    assert all(r.record_key.startswith("standards/fas133:") for r in spec.renders)
    assert "133" in spec.text
    assert spec.state.positions == ()
