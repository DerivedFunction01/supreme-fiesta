"""Step 6d: the one-home composition merge.

The three historical composition copies (old2 `common_data`,
the tagger's `derivatives_core`, the tagger's `defs/old/`) stand
merged in `data/compositions.json` under the one loader, in
battery shape: id + payload + provenance on every record. These
tests pin the merge's claims: provenance on every record, no
duplicate displays, the grid's compound space carried as
combination-only contexts, the plain-inventory additions, the
commodity catalog, and the completed self-reference inventory.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2.contracts import Era, RiskClass
from derivative_user.apps.generator2.inventory import (
    compositions_for,
    load_commodity_catalog,
    load_compositions,
    load_compound_contexts,
    load_generic_compositions,
)


def test_every_merged_record_carries_provenance():
    for composition in load_compositions().values():
        assert composition.sources, composition.key
    for context in load_compound_contexts().values():
        assert context.sources, context.cell
    for generic in load_generic_compositions().values():
        assert generic.sources, generic.key
    for entry in load_commodity_catalog().values():
        assert entry.sources, entry.name


def test_merge_collapsed_duplicates_to_one_record():
    compositions = load_compositions()
    displays = [c.display for c in compositions.values()]
    assert len(displays) == len(set(displays))
    # The forms all three copies carried stand once, multi-sourced.
    assert len(compositions["interest_rate_swap"].sources) >= 3
    assert len(compositions["total_return_swap"].sources) >= 2


def test_plain_inventory_additions():
    compositions = load_compositions()
    for key in (
        "interest_rate_floor",
        "interest_rate_swaption",
        "interest_rate_spread",
    ):
        assert key in compositions, key
    # Old2's dependent types are dependent: floor and swaption
    # render only with their class anchor, never bare.
    assert compositions["interest_rate_floor"].display == "interest rate floor"
    assert compositions["interest_rate_swaption"].display == ("interest rate swaption")


def test_crypto_compositions_class_cp_with_flag_and_era():
    compositions = load_compositions()
    crypto = [c for c in compositions.values() if c.crypto]
    assert crypto, "no crypto compositions in the merged inventory"
    for composition in crypto:
        assert composition.risk_class is RiskClass.CP
        assert composition.eras == (Era.OFFSETTING_ASU,)
    # The era restriction binds the pool: no crypto before its era.
    for era in (Era.PRE2001, Era.FAS133, Era.FAS161):
        pool = compositions_for(compositions, RiskClass.CP, era)
        assert not any(c.crypto for c in pool)
    pool = compositions_for(compositions, RiskClass.CP, Era.OFFSETTING_ASU)
    assert any(c.crypto for c in pool)


def test_compound_contexts_are_combination_only():
    contexts = load_compound_contexts()
    # The grid's compound families (92 cells) plus the old2 prefix
    # sets (4 swap prefixes, 1 global prefix).
    assert len(contexts) >= 97
    families = {c.family for c in contexts.values()}
    assert {
        "TRADING_OPTION",
        "TRADING_COLLAR",
        "SPECIAL_SWAP",
        "SPECIAL_FUTURES",
        "SPECIAL_SPREAD",
        "SPECIAL_OTHER",
    } <= families
    for context in contexts.values():
        # Combination-only by construction: no class, no display.
        assert not hasattr(context, "risk_class")
        assert not hasattr(context, "display")


def test_compound_context_combines_only_on_matching_head():
    compositions = load_compositions()
    contexts = load_compound_contexts()
    barrier = next(c for c in contexts.values() if c.modifier == "barrier")
    combined = barrier.combine(compositions["fx_option"])
    assert combined == "barrier foreign currency option contract"
    with pytest.raises(ValueError, match="heads on"):
        barrier.combine(compositions["interest_rate_swap"])


def test_generic_compositions_carry_no_class():
    generics = load_generic_compositions()
    assert len(generics) >= 3
    for generic in generics.values():
        assert not hasattr(generic, "risk_class")
    assert generics["generic_derivative_instruments"].display == (
        "derivative instruments"
    )


def test_commodity_catalog_is_the_cp_vocabulary_source():
    catalog = load_commodity_catalog()
    # The generated catalog (384 names) is the boundary; old2's
    # 7-name set is a subset folded in, never the boundary.
    assert len(catalog) >= 380
    for name in ("crude oil", "natural gas", "gold", "corn"):
        assert name in catalog, name
    assert any(
        "commodity_name_generator" in source
        for entry in catalog.values()
        for source in entry.sources
    )


def test_self_reference_inventory_complete():
    import json
    from pathlib import Path

    slots = json.loads(
        (Path(__file__).parent.parent / "data" / "slots.json").read_text(
            encoding="utf-8"
        )
    )
    forms = {s["text"] for s in slots["subjects"]}
    # register/SELF-REFERENCE.md's tracked list, all eight forms.
    assert {
        "We",
        "The Company",
        "The Registrant",
        "The Partnership",
        "The Bank",
        "The Fund",
        "The Trust",
        "The Corporation",
    } <= forms
