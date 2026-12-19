"""The per-kind loaders over the package's own data tree."""

from __future__ import annotations

from generator2.contracts import ActionKind, EraId, RiskClass
from generator2.stock import arrays, entities, eras, intents, templates


def test_era_registers_are_four_and_resolve_by_year() -> None:
    records = eras.era_records()
    assert set(records) == {
        EraId.PRE2001,
        EraId.FAS133,
        EraId.FAS161,
        EraId.OFFSETTING_ASU,
    }
    assert eras.era_for_fiscal_year(1999, records) is EraId.PRE2001
    assert eras.era_for_fiscal_year(2005, records) is EraId.FAS133
    assert eras.era_for_fiscal_year(2010, records) is EraId.FAS161
    assert eras.era_for_fiscal_year(2020, records) is EraId.OFFSETTING_ASU
    assert records[EraId.PRE2001].designation_language is False
    assert records[EraId.OFFSETTING_ASU].availability["crypto"] is True
    # Era-conditional spans slot from the registers, never era folders.
    for record in records.values():
        assert record.citation_forms and record.effective_date_forms


def test_arrays_load_by_name_with_roles() -> None:
    index = arrays.load_arrays()
    for name in ("subjects", "counterparties", "methods", "amounts", "tenors"):
        assert name in index
    assert index["headers_positions"].role == "header"
    amounts = index["amounts"]
    assert amounts.entries and amounts.entries[0].params is not None
    registrant = next(
        e for e in index["subjects"].entries if e.value == "the registrant"
    )
    assert registrant.eras == ("pre2001",)
    # The filer's referring expressions are their own array file
    # (register SELF-REFERENCE rules), roles disjoint from subjects.
    assert "self_reference_possessive" in index
    assert "self_reference_object" in index


def test_intents_load_the_four_kinds() -> None:
    loaded = intents.load_intents()
    assert set(loaded.actions) == set(ActionKind)
    nonuse = loaded.actions[ActionKind.NONUSE]
    assert nonuse.sub_semantics == ("absence", "did_not_hold", "denial")
    assert "regional_bank" in loaded.archetypes
    assert "near-pair-priced" in loaded.patterns
    assert loaded.patterns["near-pair-priced"].near_pairs[0]["width"] == 15
    assert "recurrence-panel" in loaded.panels


def test_entities_load_and_class_by_underlying() -> None:
    underlyings = entities.load_underlyings()
    assert {"rates", "currencies", "commodities", "credit", "equity"} <= set(
        underlyings
    )
    corn = next(r for r in underlyings["commodities"] if r.id == "corn")
    assert corn.units == ("bushels",) and corn.cost_types == ("per bushel",)
    cdx = next(r for r in underlyings["credit"] if r.id == "cdx-ig")
    assert entities.class_for_index(cdx) is RiskClass.CR
    # Context roles: the roles in which an underlying appears with
    # no derivative claimed — a distinct field from prefix fills.
    eur = next(r for r in underlyings["currencies"] if r.id == "eur")
    assert set(eur.context_roles) == {"denomination", "translation", "operations"}
    own = next(r for r in underlyings["equity"] if r.id == "own-shares")
    assert "issuance" in own.context_roles
    wti = next(r for r in underlyings["commodities"] if r.id == "wti-crude")
    assert "input cost" in wti.context_roles
    pronouncements = entities.load_pronouncements()
    sfas133 = next(p for p in pronouncements if p.id == "sfas-133")
    assert sfas133.era_first_citable == "fas133"
    # The phase axis reads the windows: announcement from issuance,
    # adoption at effectiveness (SFAS 133: issued 1998, effective 2001).
    assert sfas133.phase_windows == {"announcement_from": 1998, "adoption_at": 2001}
    assert sfas133.effective_window == (2001, None)
    assert len(entities.load_institutions()) >= 3
    assert "currencies" in entities.entity_set_names()


def test_templates_tree_carries_the_step_4_stock() -> None:
    # Pin history: 542 at step 4 (21 table records load elsewhere), +144 step-6
    # top-ups, +188 build-out, -1 N5 M2, +7 R-1, +240 G-17, +5 Step 2, +3 cap = 1128.
    loaded = templates.load_templates()
    assert len(loaded) == 1128
    assert {key.split("/")[0] for key in loaded} == {
        "contexts",
        "cp",
        "cr",
        "eq",
        "falsepos",
        "fx",
        "gen",
        "ir",
        "shared",
        "standards",
    }
