"""R-3: combinations — a modifier crosses a head only where a cell
attests it for class/era (census/r3-combination-census.md): 25 cells
(9 standing + 16 filled), era discipline, refusals, R-2 rendering."""

from __future__ import annotations

import random
from dataclasses import replace as dc_replace

import pytest
from generator2 import composer, engine, sections
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Persona,
    RiskClass,
)
from generator2.records import UnattestedCrossing
from generator2.stock import inventory

CLASSES = {
    "ir": RiskClass.IR,
    "fx": RiskClass.FX,
    "cp": RiskClass.CP,
    "cr": RiskClass.CR,
    "eq": RiskClass.EQ,
}


@pytest.fixture(scope="module")
def inv() -> inventory.Inventory:
    return inventory.load_inventory()


def test_every_compound_cell_crosses_at_the_seam(inv: inventory.Inventory) -> None:
    for comp in inv.all():
        for cell in comp.compounds:
            crossed = inv.compound(
                cell.modifier, cell.head, RiskClass(cell.risk_class), EraId(cell.era)
            )
            assert crossed is cell


def test_compound_breadth_counts(inv: inventory.Inventory) -> None:
    # 25 cells (9 standing + 16 filled): swap 7 (2+5), cap 1, collar 1, options 3,
    # commodity collar 6 (3+3), currency 3 (1+2), equity 3 (2+1), asr 1; credit none.
    by_record = {comp.id: len(comp.compounds) for comp in inv.all() if comp.compounds}
    assert by_record == {
        "interest_rate_swap": 7,
        "interest_rate_cap": 1,
        "interest_rate_collar": 1,
        "generic_options": 3,
        "commodity_collar": 6,
        "currency_collar": 3,
        "equity_collar": 3,
        "asr": 1,
    }
    assert sum(by_record.values()) == 25


# The 16 census-filled cells, each with its specimen (evidence on the
# cells/in census; specifics: ir99-research/r3-combination-specifics.md).
NEW_CELLS = [
    # S7 fixture stores (FY2000), two specimens.
    ("forward-starting", "interest rate swap", "ir", "pre2001"),
    # S7 fixture stores (FY2003 held table; second specimen FY2002).
    ("forward-starting", "interest rate swap", "ir", "fas133"),
    # S7 fixture stores (FY2012; second specimen FY2010).
    ("forward-starting", "interest rate swap", "ir", "fas161"),
    # S7 fixture stores (FY2000): entered, options exercised.
    ("cancelable", "interest rate swap", "ir", "pre2001"),
    # S7 fixture stores (FY1999 + FY2000, one registrant): settlement gain.
    ("leveraged", "interest rate swap", "ir", "pre2001"),
    # S7 fixture stores (FY1996): three written agreements held.
    ("index-amortizing", "interest rate cap", "ir", "pre2001"),
    # S7 fixture stores (FY1996): percentage ceiling/floor rates.
    ("zero-cost", "interest rate collar", "ir", "pre2001"),
    # S7 fixture stores (FY2003): embedded-derivative table line.
    ("forward-starting", "options", "ir", "fas133"),
    # S7 fixture stores (FY2010): the same embedded line.
    ("forward-starting", "options", "ir", "fas161"),
    # S7 fixture stores (FY1996): held cross-currency position.
    ("cross-currency", "options", "fx", "pre2001"),
    # S6 mined-templates-cp T12 (FY2012).
    ("three-way", "commodity collar", "cp", "fas161"),
    # S7 fixture stores (FY1996 metals; FY2000 oil/gas).
    ("zero-cost", "commodity collar", "cp", "pre2001"),
    # S7 fixture stores (FY2016): commodity zero-cost collars.
    ("zero-cost", "commodity collar", "cp", "offsetting_asu"),
    # S7 fixture stores (FY2012): the FX programme menu.
    ("zero-cost", "currency collar", "fx", "fas161"),
    # S7 fixture stores (FY2019): zero-cost collar options used.
    ("zero-cost", "currency collar", "fx", "offsetting_asu"),
    # S7 fixture stores (FY2007): collar over the share holding.
    ("zero-cost", "equity collar", "eq", "fas133"),
]


@pytest.mark.parametrize("modifier,head,cls,era", NEW_CELLS)
def test_census_cells_cross(
    inv: inventory.Inventory, modifier: str, head: str, cls: str, era: str
) -> None:
    cell = inv.compound(modifier, head, CLASSES[cls], EraId(era))
    assert cell.modifier == modifier
    assert cell.head == head
    assert cell.attestation.source in {"S6", "S7"}
    assert cell.attestation.evidence


ERA_REFUSALS = [
    # Three-way commodity: attests fas133 (standing) and fas161 (T12);
    # no pre2001 specimen; offsetting_asu claim carries none in corpus.
    ("three-way", "commodity collar", "cp", "pre2001"),
    ("three-way", "commodity collar", "cp", "offsetting_asu"),
    # Cancelable swaps attest pre2001 only in the corpus.
    ("cancelable", "interest rate swap", "ir", "fas133"),
    # Zero-cost currency collars attest fas161 and offsetting_asu.
    ("zero-cost", "currency collar", "fx", "pre2001"),
    # Zero-cost equity collars attest fas133 (the Sprint holding).
    ("zero-cost", "equity collar", "eq", "fas161"),
    # Leveraged swaps attest pre2001 only (one registrant, two years).
    ("leveraged", "interest rate swap", "ir", "offsetting_asu"),
    # Index-amortizing caps attest pre2001 only.
    ("index-amortizing", "interest rate cap", "ir", "fas133"),
]


@pytest.mark.parametrize("modifier,head,cls,era", ERA_REFUSALS)
def test_unattested_eras_refuse(
    inv: inventory.Inventory, modifier: str, head: str, cls: str, era: str
) -> None:
    with pytest.raises(UnattestedCrossing):
        inv.compound(modifier, head, CLASSES[cls], EraId(era))


NAMED_NON_CELLS = [
    # A mechanism value, never a compound: barrier combinations ride
    # generic_options.mechanisms as context, not a name cell.
    ("barrier", "options", "ir", "fas133"),
    # Index CDS is a composition gap (mined-templates-cr T19), not a
    # compound of the single-name record; the seam refuses it.
    ("index", "credit default swap", "cr", "fas161"),
    # Cross-class bleed: costless attests on commodity collars only;
    # the equity collar takes zero-cost / zero-premium / no-cost.
    ("costless", "equity collar", "eq", "fas133"),
    # Zero-cost attests on collar heads, never on the swap head.
    ("zero-cost", "interest rate swap", "ir", "fas133"),
    # Variable-to-variable is carried by the basis_swap composition
    # (a conversion statement), not by a compound cell.
    ("variable-to-variable", "interest rate swap", "ir", "pre2001"),
    # The Floor Income Contracts specimen is one issuer's product
    # name; it does not attest the general floor pairing.
    ("forward-starting", "interest rate floor", "ir", "fas133"),
    # "Plain vanilla" is a descriptor, never an attested name form.
    ("vanilla", "interest rate swap", "ir", "fas133"),
    # Payer/receiver are side descriptors of a swap position, not
    # name compounds.
    ("payer", "swaption", "ir", "fas133"),
    # The overnight index swap attests in the corpus as a rate index
    # and a glossary term, never as a held position: no cell.
    ("overnight index", "interest rate swap", "ir", "offsetting_asu"),
]


@pytest.mark.parametrize("modifier,head,cls,era", NAMED_NON_CELLS)
def test_named_non_cells_refuse(
    inv: inventory.Inventory, modifier: str, head: str, cls: str, era: str
) -> None:
    with pytest.raises(UnattestedCrossing):
        inv.compound(modifier, head, CLASSES[cls], EraId(era))


def _persona(subject: str, era: EraId, fiscal_year: int) -> Persona:
    return Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=fiscal_year,
        era=era,
        subject_form=subject,
    )


def test_costless_collar_carrier_renders_placed_and_agreeing() -> None:
    # Pre2001 costless carrier (mined-templates-cp T4): members render
    # adjacent; entry verb is R-2-selected for the frame, both subjects.
    data = composer.bundle()
    key = "cp/activity:act-costless-collar-basis-pair"
    for subject in ("we", "the Company"):
        persona = _persona(subject, EraId.PRE2001, 2000)
        ctx = composer.make_context(persona, data, ActionPlan())
        result = engine.render(data.templates[key], key, ctx, random.Random(4))
        assert "costless collars" in result.text
        assert f"{subject} entered into several" in result.text


def test_forward_starting_options_carrier_renders_placed() -> None:
    # Embedded forward-starting options record (S8 register specimen):
    # the compound renders with members placed, under both subjects.
    data = composer.bundle()
    key = "ir/positions:pos_embedded_forward_starting_options"
    for subject in ("we", "the Company"):
        persona = _persona(subject, EraId.FAS161, 2010)
        ctx = composer.make_context(persona, data, ActionPlan())
        result = engine.render(data.templates[key], key, ctx, random.Random(4))
        assert "forward-starting options embedded in" in result.text


def test_collared_asr_carrier_state_carriage() -> None:
    # Collared ASR carrier: leg render, state carried by the placed
    # leg's position facts (notional); compound form in its fixed span.
    data = composer.bundle()
    key = "eq/programs:eq-prog-asr-collared"
    pair = ("eq", "asr")
    leg = ActionLeg(ActionKind.INITIATE, RiskClass.EQ, instrument=pair[1])
    plan = ActionPlan(legs=(leg,))
    persona = _persona("we", EraId.FAS161, 2012)
    ctx = composer.make_context(persona, data, plan)
    facts = {
        pair: engine.PositionFacts(
            instrument=pair[1],
            surface_form="accelerated share repurchase agreement",
            position_form="accelerated share repurchase agreement",
            notional="$50 million",
            maturity_year=2013,
            maturity_date="December 31, 2013",
        )
    }
    ctx = dc_replace(ctx, placed=(pair,), position_facts=facts)
    result = sections.render_leg(
        {key: data.templates[key]}, leg, ctx, random.Random(4), standing_pairs=0
    )
    assert "collared transaction" in result.text
    assert "$50 million" in result.text
