"""table_engine.py: table realization (own module, spec §1.3) — a
table rendered from state: caption/header from the record, rows and
cells from placed pairs' facts; an unattested era refuses."""

from __future__ import annotations

import random
import re
from dataclasses import replace as dc_replace

import pytest
from generator2 import composer, engine, table_engine
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Persona,
    RiskClass,
)
from generator2.records import UnattestedCrossing
from generator2.stock import tables

_YEAR_PAIR_RE = re.compile(r"\byear\s+year\b", re.I)

FACTS = engine.PositionFacts(
    instrument="interest_rate_swap",
    surface_form="interest rate swap",
    position_form="interest rate swaps",
    notional="$312,843,000",
    maturity_year=2014,
    maturity_date="December 31, 2014",
)


@pytest.fixture(scope="module")
def data() -> composer.DataBundle:
    return composer.bundle()


def _ctx(data, persona: Persona):
    leg = ActionLeg(ActionKind.HOLD, RiskClass.IR, instrument="interest_rate_swap")
    ctx = composer.make_context(persona, data, ActionPlan(legs=(leg,)))
    return dc_replace(
        ctx,
        placed=(("ir", "interest_rate_swap"),),
        position_facts={("ir", "interest_rate_swap"): FACTS},
    )


def test_table_rendered_from_state(data, persona) -> None:
    record = tables.table_records()["pos_gross_net"]
    result = table_engine.render_table(
        record, data.templates, _ctx(data, persona), random.Random(6)
    )
    assert result.record_key == "tables/positions:pos_gross_net"
    # Caption and headers come from the table record itself.
    assert record.caption in result.text
    assert "Notional amount" in result.text
    # Rows are filled from the position facts: the placed pair's
    # one notional stands in the table.
    assert FACTS.notional in result.text
    assert result.fills[0].slot == "caption"
    assert any(f.slot == "headers" for f in result.fills)


def test_caption_header_seam_composes_once(data, persona) -> None:
    # Maturity caption ends "…by year", header array opens "Year": a naive
    # join doubles the token, so the caption takes a colon at the seam.
    record = tables.table_records()["mat_expected_maturity"]
    result = table_engine.render_table(
        record, data.templates, _ctx(data, persona), random.Random(6)
    )
    assert f"{record.caption}:" in result.text
    assert "Year | Notional amount | Fair value" in result.text
    assert not _YEAR_PAIR_RE.search(result.text)
    assert result.fills[0].value == record.caption


def test_cp_table_names_the_placed_position(data, persona) -> None:
    # N5 M2 cure: the canned CP caption line left the row pool (it fired
    # regardless of placement); grouped derivation emits unnamed classes' rows.
    assert not any(r.id == "tab-collar-open-caption" for r in data.templates.values())
    leg = ActionLeg(ActionKind.HOLD, RiskClass.CP, instrument="commodity_swap")
    ctx = composer.make_context(persona, data, ActionPlan(legs=(leg,)))
    facts = engine.PositionFacts(
        instrument="commodity_swap",
        surface_form="natural gas commodity swap",
        position_form="commodity swaps",
        notional="$75,772,000",
        maturity_year=2017,
        maturity_date="December 31, 2017",
    )
    ctx = dc_replace(
        ctx,
        placed=(("cp", "commodity_swap"),),
        position_facts={("cp", "commodity_swap"): facts},
    )
    record = tables.table_records()["pos_gross_net"]
    result = table_engine.render_table(record, data.templates, ctx, random.Random(5))
    assert "natural gas commodity swap | $75,772,000 | 2017" in result.text
    assert "costless price collars and basis swaps" not in result.text


def test_table_era_crossing_refused(data) -> None:
    record = tables.table_records()["pos_gross_net"]
    pre2001 = Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=1999,
        era=EraId.PRE2001,
    )
    with pytest.raises(UnattestedCrossing, match="pos_gross_net"):
        table_engine.render_table(
            record, data.templates, _ctx(data, pre2001), random.Random(6)
        )
