"""Table realization: one kind-parameterized engine with state.

The census matrix (Intent 10) prices the inherited table stock as
one engine, not eleven-plus builders: old2's
`template_definitions.py` carried eleven table builder classes,
`noise_definitions.py` three statement-table builders,
`table_definitions.py` a rendering substrate that the tagger's
`defs/` then duplicated, and the alt generator realized tables as
raw text. Here the builders' distinct structures are the values of
one parameter — `TableKind` — over a single realization path, and
the duplicate substrate copies collapse into this module's one
renderer. The tagger's header vocabularies
(`table_processor.py`: the notional, net, gross, level, value,
location, and maturity header sets) are the engine's column data in
`data/tables.json` — the surviving carrier for what real filing
tables carry in their headers — and the alt's table-text forms are
the lead-ins the tables ride under, in the same data file.

Era placement is register discipline, not a caller choice
(coverage record F25): a derivative table is placed where the era
register places tables — financial statements before FAS 161, the
notes from FAS 161 forward — and a kind an era's register denies
is refused by construction. The tabular kinds (fair-value
hierarchy, derivative impact) require the register's tabular
disclosure; the AOCI kinds require the designation regime whose
other-comprehensive-income accounting they report; the offsetting
table requires offsetting presentation, which only the
offsetting era's register carries. Statement tables (the noise
builders' stock) are the financial statements themselves and
carry that placement by kind.

Every realized table returns its state beside its text: kind,
era, placement, columns, and one row record per row, each row
naming the instrument it carries. Proof about a table reads the
state, never the rendered text — the same state-proof discipline
the rest of the package carries.

Port map binding: the finalized tree's one `load_table` is a
Parquet data loader registered to `tools/convert_oracle.py` in
the one-home scanner; this module defines no function of that
name, and no builder or loader here reuses a registered home's
name.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    StatementLocation,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_for
from derivative_user.apps.generator2.formats import money
from derivative_user.apps.generator2.tablerows import (
    _DATA,
    TableKind,
    TableRow,
    TableUnavailableError,
    _class_rows,
    _format,
    _instrument_rows,
    _leg_schedule_rows,
    _production_rows,
    _stance_rows,
    _statement_rows,
    _totals,
)

_STATEMENT_KINDS = (
    TableKind.BALANCE_SHEET,
    TableKind.INCOME_STATEMENT,
    TableKind.CASH_FLOW,
)

_CLASS_KINDS = (
    TableKind.AOCI_RECONCILIATION,
    TableKind.AOCI_RECLASSIFICATION,
    TableKind.DERIVATIVE_IMPACT,
)

_REQUIREMENTS: dict[TableKind, str] = {
    TableKind.FV_HIERARCHY: "tabular_disclosure",
    TableKind.DERIVATIVE_IMPACT: "tabular_disclosure",
    TableKind.AOCI_RECONCILIATION: "designation",
    TableKind.AOCI_RECLASSIFICATION: "designation",
    TableKind.OFFSETTING: "offsetting_presentation",
    TableKind.LOCATION_FV: "tabular_disclosure",
    TableKind.SWAP_DETAIL: "tabular_disclosure",
    TableKind.GROSS_NETTING: "offsetting_presentation",
}


@dataclass(frozen=True)
class TableState:
    """A realized table's state record.

    Names the table's kind, the era it was realized under, its
    placement, its columns, and the rows it carries — the proof
    surface for everything the table claims.
    """

    kind: TableKind
    era: Era
    placement: StatementLocation
    lead_in: str
    columns: tuple[str, ...]
    rows: tuple[TableRow, ...]
    total: tuple[tuple[str, int | str], ...] | None = None
    total_label: str = ""

    def instrument_rows(self) -> tuple[TableRow, ...]:
        """The rows that carry instruments (statement and class
        rows carry none)."""
        return tuple(row for row in self.rows if row.composition)

    def as_scenario(self) -> dict:
        """The state record's serializable form of this table."""
        return {
            "kind": self.kind.value,
            "era": self.era.value,
            "placement": self.placement.value,
            "columns": list(self.columns),
            "rows": [
                {
                    "label": row.label,
                    "class": row.risk_class.value if row.risk_class else None,
                    "composition": row.composition,
                    "values": dict(row.values),
                    **({"stance": row.stance} if row.stance else {}),
                }
                for row in self.rows
            ],
            "total": dict(self.total) if self.total is not None else None,
        }


_POSITION_KINDS = (
    PositionKind.HELD,
    PositionKind.DESIGNATED,
    PositionKind.EXITED,
)

_ERA_RESTRICTED: dict[TableKind, tuple[Era, ...]] = {
    TableKind.FX_LEG_SCHEDULE: (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU),
}


def available_kinds(era: Era) -> tuple[TableKind, ...]:
    """The kinds an era's register allows, before instruments are
    consulted."""
    register = register_for(era)
    return tuple(
        kind
        for kind in TableKind
        if kind not in _REQUIREMENTS or register.allows(_REQUIREMENTS[kind])
    )


def realize_table(
    kind: TableKind,
    *,
    era: Era,
    rng: random.Random,
    instruments: tuple[InstrumentState, ...] = (),
    date: str = "",
    year: int = 0,
    possessive: str = "the Company's",
    placement: StatementLocation | None = None,
) -> tuple[str, TableState]:
    """Realize one table of `kind` under `era`'s register.

    Returns the table's text and its state record. Refuses by
    construction (`TableUnavailableError`): a kind the era's
    register denies, an explicit placement the register does not
    carry for the kind, and a derivative kind with no instruments
    to carry (an FX exposure table with no FX position, an AOCI
    kind with no designated class).
    """
    register = register_for(era)
    requirement = _REQUIREMENTS.get(kind)
    if requirement is not None and not register.allows(requirement):
        raise TableUnavailableError(
            f"table kind {kind.value} requires {requirement}, which "
            f"the {era.value} register does not carry"
        )
    restricted = _ERA_RESTRICTED.get(kind)
    if restricted is not None and era not in restricted:
        raise TableUnavailableError(
            f"table kind {kind.value} is attested only in "
            f"{', '.join(e.value for e in restricted)}, not {era.value}"
        )
    if kind in _STATEMENT_KINDS:
        home = StatementLocation.FINANCIAL_STATEMENTS
    else:
        home = register.table_placement
    if placement is not None and placement is not home:
        raise TableUnavailableError(
            f"table kind {kind.value} in era {era.value} is placed "
            f"at {home.value}, not {placement.value}"
        )
    spec = _DATA["kinds"][kind.value]
    lead_in = _format(
        rng.choice(spec["lead_ins"]), date=date, year=year, possessive=possessive
    )
    columns = tuple(
        _format(column, date=date, year=year, possessive=possessive)
        for column in spec["columns"][1:]
    )
    header = (spec["columns"][0],) + columns
    if kind in _STATEMENT_KINDS:
        rows = _statement_rows(kind, rng, columns)
    elif kind in _CLASS_KINDS:
        if kind is TableKind.DERIVATIVE_IMPACT:
            classes = [
                cls
                for cls in RiskClass
                if any(
                    inst.risk_class is cls and is_position_instrument(inst)
                    for inst in instruments
                )
            ]
        else:
            classes = [
                cls
                for cls in RiskClass
                if any(
                    inst.risk_class is cls
                    and is_position_instrument(inst)
                    and (inst.designated or inst.position is PositionKind.DESIGNATED)
                    for inst in instruments
                )
            ]
        if not classes:
            raise TableUnavailableError(
                f"table kind {kind.value} has no class to carry: "
                "it reports designated positions and none are placed"
            )
        rows = _class_rows(kind, classes, rng, columns)
    else:
        placed = [inst for inst in instruments if is_position_instrument(inst)]
        if kind in (TableKind.FX_EXPOSURE, TableKind.FX_LEG_SCHEDULE):
            placed = [inst for inst in placed if inst.risk_class is RiskClass.FX]
        if kind is TableKind.SWAP_DETAIL:
            placed = [inst for inst in placed if inst.risk_class is RiskClass.IR]
        if not placed:
            raise TableUnavailableError(
                f"table kind {kind.value} has no instruments to carry"
            )
        if kind is TableKind.FX_LEG_SCHEDULE:
            rows = _leg_schedule_rows(placed, rng, columns)
        elif kind is TableKind.NOTIONAL_STANCE:
            rows = _stance_rows(placed, rng, columns)
        elif kind is TableKind.PRODUCTION_SHARE:
            rows = _production_rows(placed, rng, columns, year)
        else:
            rows = _instrument_rows(kind, placed, rng, columns, year)
    total_label = spec["total_label"]
    total = _totals(rows, columns) if total_label else None
    state = TableState(
        kind=kind,
        era=era,
        placement=home,
        lead_in=lead_in,
        columns=header,
        rows=tuple(rows),
        total=total,
        total_label=total_label,
    )
    return _render(state), state


def _money(value: int | str) -> str:
    # The cell form lives in the one formatting home (Intent 15).
    return money(value)


def _render(state: TableState) -> str:
    lead_in = state.lead_in
    if lead_in and lead_in[0].islower():
        lead_in = lead_in[0].upper() + lead_in[1:]
    lines = [lead_in, " | ".join(state.columns)]
    for row in state.rows:
        cells = [row.label] + [_money(value) for _, value in row.values]
        lines.append(" | ".join(cells))
    if state.total is not None:
        cells = [state.total_label] + [_money(value) for _, value in state.total]
        lines.append(" | ".join(cells))
    return "\n".join(lines)


def row_locations() -> tuple[str, ...]:
    """The balance-sheet location vocabulary, as state facts.

    The location list is the table data's carried set (the
    location table's row locations); the composer's instrument
    state draws the same list, so a position's stated location
    and a location table's rows read one home.
    """
    locations = _DATA["row_locations"]
    return tuple(locations["assets"]) + tuple(locations["liabilities"])


def alt_table_stock() -> dict:
    """The alt generator's literal table stock (step 6i).

    `bert/tabular.py`'s five lists — derivative and noise table
    headers, line templates, and totals — carried literally
    under `alt_stock` in the data. The engine's kinds keep their
    own headers and lead-ins (the step 6c disposition: the alt's
    table text is lead-in/title data, not builders); this is the
    draw surface for the literal lists themselves.
    """
    return _DATA["alt_stock"]


def table_block(
    c, kind: TableKind = TableKind.FAIR_VALUE_GRID
) -> tuple[str, TableState]:
    """The composer-facing realization: the table family of the
    generation core, moved here from `derivative_user.apps.generator2.sentences` at
    step 6c.

    Side effects on the composer, as the sentence-home form
    carried the placement half: every class the plan holds a
    position in is placed first, so the table's rows are the
    specimen's placed instruments, read from the composer's
    state — the table carries state because its rows are state
    records, not text inventions — and the realized state is
    appended to the composer's table list, which the state
    record serializes.
    """
    for cls in RiskClass:
        if c.plan.get(cls) in _POSITION_KINDS:
            c.place_instruments(cls, c.plan[cls])
    subject = c.subj()
    text, state = realize_table(
        kind,
        era=c.request.era,
        rng=c.rng,
        instruments=tuple(c.instruments),
        date=c.date,
        year=c.year,
        possessive=c.possessive(subject),
    )
    c.tables.append(state)
    return text, state
