"""Era-register tests for the generator2 revival (plan step 5).

The era-purity check is mechanical over the register data: a seeded
panel drawn from each era's register, and the register's full served
set, must contain no form another era's register declares exclusive,
and no language family the era's availability flags deny.
"""

import random

import pytest

from derivative_user.apps.generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StatementLocation,
    skeleton_state,
)
from derivative_user.apps.generator2.eras import (
    EraRegister,
    UnknownEraError,
    all_registers,
    load_register,
    register_for,
    register_version,
)

PANEL_SEED = 20261205

REGISTERS = {register.era: register for register in all_registers()}


def seeded_panel(register: EraRegister) -> tuple[str, ...]:
    """The panel the engine would serve from one era, drawn by seed."""
    era_index = list(Era).index(register.era)
    rng = random.Random(PANEL_SEED + era_index)
    vocabulary = rng.sample(
        list(register.vocabulary), k=min(4, len(register.vocabulary))
    )
    frames = rng.sample(list(register.frames), k=min(2, len(register.frames)))
    return tuple(register.standards) + tuple(vocabulary) + tuple(frames)


def foreign_exclusive_hits(register: EraRegister, items: tuple[str, ...]) -> list[str]:
    """Items that carry a form another era's register holds exclusive."""
    hits = []
    for other in REGISTERS.values():
        if other.era is register.era:
            continue
        for item in items:
            lowered = item.lower()
            for term in other.exclusive_vocabulary:
                if term.lower() in lowered:
                    hits.append(
                        f"{register.era.value} serves {term!r} "
                        f"(exclusive to {other.era.value}) in {item!r}"
                    )
            if item in other.exclusive_frames:
                hits.append(
                    f"{register.era.value} serves a frame exclusive "
                    f"to {other.era.value}: {item!r}"
                )
    return hits


def test_every_era_resolves_with_a_version():
    assert set(REGISTERS) == set(Era)
    versions = [register.version for register in REGISTERS.values()]
    assert all(version.strip() for version in versions)
    assert len(set(versions)) == len(versions)
    for era, register in REGISTERS.items():
        assert register.era is era
        assert register_version(era) == register.version


def test_load_register_accepts_id_strings():
    for era in Era:
        assert load_register(era.value) is register_for(era)


def test_unknown_era_fails_loudly():
    with pytest.raises(UnknownEraError, match="unknown era"):
        load_register("asu2017")
    with pytest.raises(UnknownEraError, match="unknown era"):
        load_register("early")


def test_register_serves_its_own_exclusive_forms():
    for register in REGISTERS.values():
        served_language = set(register.standards) | set(register.vocabulary)
        assert set(register.exclusive_vocabulary) <= served_language
        assert set(register.exclusive_frames) <= set(register.frames)


def test_seeded_panel_is_era_pure():
    for register in REGISTERS.values():
        panel = seeded_panel(register)
        assert panel, f"empty panel for {register.era.value}"
        assert foreign_exclusive_hits(register, panel) == []


def test_full_register_is_era_pure():
    for register in REGISTERS.values():
        assert foreign_exclusive_hits(register, register.served_items()) == []


def test_availability_rulings():
    # Designation language exists only from the FAS 133 regime on.
    assert not REGISTERS[Era.PRE2001].allows("designation")
    for era in (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU):
        assert REGISTERS[era].allows("designation")
    # Dedesignation and discontinuation are FAS 133-and-later forms.
    assert not REGISTERS[Era.PRE2001].allows("dedesignation")
    assert not REGISTERS[Era.PRE2001].allows("discontinuation")
    for era in (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU):
        assert REGISTERS[era].allows("dedesignation")
        assert REGISTERS[era].allows("discontinuation")
    # Tabular disclosure arrives with FAS 161 and is carried forward.
    assert not REGISTERS[Era.PRE2001].allows("tabular_disclosure")
    assert not REGISTERS[Era.FAS133].allows("tabular_disclosure")
    assert REGISTERS[Era.FAS161].allows("tabular_disclosure")
    assert REGISTERS[Era.OFFSETTING_ASU].allows("tabular_disclosure")
    # Offsetting presentation stands in the offsetting era alone.
    for era in (Era.PRE2001, Era.FAS133, Era.FAS161):
        assert not REGISTERS[era].allows("offsetting_presentation")
    assert REGISTERS[Era.OFFSETTING_ASU].allows("offsetting_presentation")


# Served-language tells for each denied language family: a register
# whose availability denies a family serves no item carrying its
# tell, checked mechanically over the register's full served set.
_FAMILY_TELLS = {
    "designation": ("designat",),
    "dedesignation": ("dedesignat", "de-designat"),
    "discontinuation": ("discontinu",),
    "tabular_disclosure": ("tabular", "table"),
    "offsetting_presentation": ("offset",),
}


def test_denied_language_families_are_absent_from_served_items():
    for register in REGISTERS.values():
        for form, tells in _FAMILY_TELLS.items():
            if register.allows(form):
                continue
            for item in register.served_items():
                lowered = item.lower()
                for tell in tells:
                    assert tell not in lowered, (
                        f"{register.era.value} denies {form} but serves {item!r}"
                    )


def test_placements_are_era_typical_statement_locations():
    for register in REGISTERS.values():
        assert register.placements
        assert all(
            isinstance(location, StatementLocation) for location in register.placements
        )
        # Every era's derivative disclosure stands in the notes first.
        assert register.placements[0] is StatementLocation.NOTES


def test_table_placement_is_marked_per_era():
    # Marked explicitly in each register's data, never inherited:
    # before FAS 161, tables ride as financial statement schedules;
    # the notes tabular placement arrives with the FAS 161 register.
    expected = {
        Era.PRE2001: StatementLocation.FINANCIAL_STATEMENTS,
        Era.FAS133: StatementLocation.FINANCIAL_STATEMENTS,
        Era.FAS161: StatementLocation.NOTES,
        Era.OFFSETTING_ASU: StatementLocation.NOTES,
    }
    for era, placement in expected.items():
        register = REGISTERS[era]
        assert register.table_placement is placement
        # A notes table placement exists only where the register
        # carries tabular disclosure.
        if placement is StatementLocation.NOTES:
            assert register.allows("tabular_disclosure")


def test_state_record_stamps_the_register_version():
    for era, register in REGISTERS.items():
        request = SpecimenRequest(
            seed=PANEL_SEED,
            era=era,
            positions={RiskClass.IR: PositionKind.HELD},
        )
        state = skeleton_state(request, register_version(era))
        assert state.era is era
        assert state.era_register_version == register.version
