"""The composition inventory: attestation by construction (§4.3)."""

from __future__ import annotations

import pytest

from generator2 import inventory
from generator2.contracts import EraId, RiskClass
from generator2.records import Refusal, UnattestedCrossing
from generator2.tests.conftest import write_tree


def test_tail_true_forms_stand() -> None:
    inv = inventory.load_inventory()
    ir_pre = {c.id for c in inv.compositions_for(RiskClass.IR, EraId.PRE2001)}
    assert {"interest_rate_swap", "treasury_lock", "basis_swap", "fra"} <= ir_pre
    cp_fas133 = {c.id for c in inv.compositions_for(RiskClass.CP, EraId.FAS133)}
    assert "forward_freight_agreement" in cp_fas133
    eq = {c.id for c in inv.compositions_for(RiskClass.EQ, EraId.FAS133)}
    assert {"prides", "asr", "prepaid_forward"} <= eq


def test_era_impossible_forms_are_absent() -> None:
    inv = inventory.load_inventory()
    cp_133 = {c.id for c in inv.compositions_for(RiskClass.CP, EraId.FAS133)}
    cp_asu = {c.id for c in inv.compositions_for(RiskClass.CP, EraId.OFFSETTING_ASU)}
    assert "crypto_futures" not in cp_133
    assert "crypto_futures" in cp_asu


def test_excluded_instrument_is_unrepresentable() -> None:
    inv = inventory.load_inventory()
    with pytest.raises(UnattestedCrossing, match="no composition"):
        inv.get("interest_rate_spread")


def test_compound_cells_cross_only_where_attested() -> None:
    inv = inventory.load_inventory()
    # The forward-starting cell's attestation is the FY2019 mined
    # specimen (T18): the cell stands in the offsetting era.
    cell = inv.compound(
        "forward-starting", "interest rate swap", RiskClass.IR, EraId.OFFSETTING_ASU
    )
    assert cell.modifier == "forward-starting"
    with pytest.raises(UnattestedCrossing, match="no attested compound cell"):
        inv.compound("barrier", "interest rate swap", RiskClass.IR, EraId.FAS133)
    with pytest.raises(UnattestedCrossing, match="no attested compound cell"):
        # Era discipline: the cancelable crossing attests pre2001
        # only (R-3 census), so the fas133 crossing is refused. The
        # forward-starting crossing this pin once used was attested
        # for pre2001 by the R-3 census (two FY2000 specimens) and
        # now crosses in all four eras.
        inv.compound("cancelable", "interest rate swap", RiskClass.IR, EraId.FAS133)


def test_generic_records_carry_no_class() -> None:
    inv = inventory.load_inventory()
    generics = inv.generic_compositions()
    assert {c.head for c in generics} >= {"swap", "forward", "options"}
    assert all(c.risk_class is None for c in generics)
    ir = {c.id for c in inv.compositions_for(RiskClass.IR, EraId.FAS133)}
    assert not any(g.id in ir for g in generics)


def test_generic_record_declaring_a_class_is_refused(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "generic.json": {
                "records": [
                    {
                        "id": "swap",
                        "class": "ir",
                        "head": "swap",
                        "eras": ["fas133"],
                        "surface_forms": ["swap"],
                        "attestation": {"source": "S4", "evidence": "gen"},
                    }
                ]
            }
        },
    )
    with pytest.raises(Refusal, match="carries no class"):
        inventory.load_inventory(tmp_path)


def test_ccirs_double_grounding_is_on_the_record() -> None:
    inv = inventory.load_inventory()
    ccirs = inv.get("ccirs")
    assert ccirs.grounds == (RiskClass.FX, RiskClass.IR)
    assert ccirs in inv.grounding_for(RiskClass.IR)
    assert ccirs in inv.grounding_for(RiskClass.FX)


def test_unattested_composition_does_not_load(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "ir.json": {
                "records": [
                    {
                        "id": "mystery_swap",
                        "class": "ir",
                        "head": "mystery swap",
                        "eras": ["fas133"],
                        "surface_forms": ["mystery swap"],
                    }
                ]
            }
        },
    )
    with pytest.raises(UnattestedCrossing, match="provenance"):
        inventory.load_inventory(tmp_path)


def test_compound_cell_missing_a_field_is_refused(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "ir.json": {
                "records": [
                    {
                        "id": "interest_rate_swap",
                        "class": "ir",
                        "head": "interest rate swap",
                        "eras": ["fas133"],
                        "surface_forms": ["interest rate swap"],
                        "attestation": {"source": "S4", "evidence": "pools"},
                        "compounds": [
                            {
                                "modifier": "forward-starting",
                                "head": "interest rate swap",
                                "class": "ir",
                                "attestation": {
                                    "source": "S6",
                                    "evidence": "mined",
                                },
                            }
                        ],
                    }
                ]
            }
        },
    )
    with pytest.raises(UnattestedCrossing, match="compound cell lacks"):
        inventory.load_inventory(tmp_path)


def test_context_roles_are_not_prefix_fills() -> None:
    # A currency fill in a context role is not an instrument prefix:
    # the two uses of an underlying are distinct fields, and a
    # composition with no declared axis draws no fills at all.
    inv = inventory.load_inventory()
    collar = inv.get("commodity_collar")
    assert collar.prefix_axis == "commodities"
    weather = inv.get("weather_derivative")
    assert weather.prefix_axis is None
    assert inv.prefix_fills(weather, EraId.FAS133) == ()


def test_prefix_fills_are_era_gated() -> None:
    inv = inventory.load_inventory()
    swap = inv.get("interest_rate_swap")
    fas133 = {f.id for f in inv.prefix_fills(swap, EraId.FAS133)}
    offsetting = {f.id for f in inv.prefix_fills(swap, EraId.OFFSETTING_ASU)}
    assert "libor" in fas133 and "libor" not in offsetting
    assert "sofr" in offsetting and "sofr" not in fas133


def test_pair_form_draws_two_distinct_fills() -> None:
    import random

    inv = inventory.load_inventory()
    ccirs = inv.get("ccirs")
    pair = inv.draw_prefix(random.Random(7), ccirs, EraId.FAS133, "pair")
    assert len(pair) == 2 and pair[0].id != pair[1].id
    with pytest.raises(UnattestedCrossing, match="does not realize"):
        inv.draw_prefix(random.Random(7), ccirs, EraId.FAS133, "basket")


def test_prefix_only_distinction_is_refused(tmp_path) -> None:
    record = {
        "class": "ir",
        "eras": ["fas133"],
        "attestation": {"source": "S4", "evidence": "pools"},
    }
    write_tree(
        tmp_path,
        {
            "ir.json": {
                "records": [
                    {
                        **record,
                        "id": "interest_rate_swap",
                        "head": "interest rate swap",
                        "surface_forms": ["interest rate swap"],
                    },
                    {
                        **record,
                        "id": "libor_swap",
                        "head": "LIBOR interest rate swap",
                        "surface_forms": ["LIBOR interest rate swap"],
                    },
                ]
            }
        },
    )
    with pytest.raises(Refusal, match="only by a prefix fill"):
        inventory.load_inventory(tmp_path)


def test_prefix_form_without_live_fills_is_refused(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "eq.json": {
                "records": [
                    {
                        "id": "equity_basket_swap",
                        "class": "eq",
                        "head": "basket swap",
                        "eras": ["fas133"],
                        "surface_forms": ["basket swap"],
                        "attestation": {"source": "S6", "evidence": "mined"},
                        "prefix_axis": "equity",
                        "prefix_forms": ["basket"],
                    }
                ]
            }
        },
    )
    # The equity axis carries two fills; a basket needs three.
    with pytest.raises(UnattestedCrossing, match="prefix form"):
        inventory.load_inventory(tmp_path)


def test_class_by_label_is_refused(tmp_path) -> None:
    write_tree(
        tmp_path,
        {
            "cr.json": {
                "records": [
                    {
                        "id": "equity_trs",
                        "class": "eq",
                        "head": "total return swap",
                        "eras": ["fas133"],
                        "surface_forms": ["total return swap"],
                        "attestation": {"source": "S6", "evidence": "mined"},
                    }
                ]
            }
        },
    )
    with pytest.raises(Refusal, match="classing is by underlying"):
        inventory.load_inventory(tmp_path)
