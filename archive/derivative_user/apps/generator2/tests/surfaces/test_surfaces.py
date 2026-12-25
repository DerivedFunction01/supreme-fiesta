"""The thin surfaces — falsepos, contexts, standards: each renders
its family's records through the one engine over an empty plan, so
a specimen carries text/trace but stands no position or obligation."""

from __future__ import annotations

from generator2.contracts import EraId
from generator2.surfaces import contexts, falsepos, standards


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
    # G-15 cure: 125 contexts slots (e.g. biz_market_cap, comp_metric_award)
    # bound to position facts never bind on an empty plan; now draw amounts.
    from generator2.stock import templates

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
    # The pronouncement filter selects the pronouncement's own family:
    # referencing SFAS 133 inside an amendment is not an SFAS 133 record.
    spec = standards.render_specimen(
        5, EraId.PRE2001, pronouncement="sfas-133", phase="announcement"
    )
    assert spec.text
    assert all(r.record_key.startswith("standards/fas133:") for r in spec.renders)
    assert "133" in spec.text
    assert spec.state.positions == ()
