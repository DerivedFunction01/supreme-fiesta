"""Table kinds and row construction.

Split from tables.py by responsibility under the module-size
rule: this module owns the kind vocabulary, the row record, and
how each kind's rows are built from placed instruments; tables.py
owns era placement, realization, state, and rendering. Row state
is the proof surface — a row records the instrument it carries
and, for the stance kind, the side it presents.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from derivative_user.apps.generator2.contracts import (
    InstrumentState,
    RiskClass,
)
from derivative_user.apps.generator2.inventory import load_compositions


def _load(name: str) -> dict:
    return json.loads((Path(__file__).parent / "data" / name).read_text())


_DATA = json.loads(
    (Path(__file__).parent / "data" / "tables.json").read_text(encoding="utf-8")
)

_SLOTS = json.loads(
    (Path(__file__).parent / "data" / "slots.json").read_text(encoding="utf-8")
)

_COMPOSITIONS = load_compositions()


class TableKind(StrEnum):
    """The table kinds the engine realizes — the inherited
    builders' structures, as parameter values."""

    FAIR_VALUE_GRID = "fair_value_grid"  # old2 derivative table
    NOTIONAL_VS_FV = "notional_vs_fv"  # old2 notional-vs-FV table
    MATURITY = "maturity"  # old2 maturity table
    AOCI_RECONCILIATION = "aoci_reconciliation"  # old2 AOCI table
    AOCI_RECLASSIFICATION = "aoci_reclassification"  # old2 AOCI reclass
    COMPARATIVE = "comparative"  # old2 YoY / three-year comparative
    FX_EXPOSURE = "fx_exposure"  # old2 FX exposure table
    ASSET_LIABILITY_FV = "asset_liability_fv"  # old2 asset/liability FV
    FV_HIERARCHY = "fv_hierarchy"  # old2 FV hierarchy table
    DERIVATIVE_IMPACT = "derivative_impact"  # old2 derivative impact
    OFFSETTING = "offsetting"  # gross/net table, offsetting era only
    FX_LEG_SCHEDULE = "fx_leg_schedule"  # mined FX T9 leg schedule
    LOCATION_FV = "location_fair_value"  # FAS 161 location table (T12)
    SWAP_DETAIL = "swap_detail"  # per-swap detail rows (T16)
    GROSS_NETTING = "gross_netting"  # gross, not offset, by netting (T17)
    NOTIONAL_STANCE = "notional_stance"  # stance rows (step 6m, mined T2)
    PRODUCTION_SHARE = "production_share"  # collar periods (step 6m, T4)
    BALANCE_SHEET = "balance_sheet"  # noise statement builder
    INCOME_STATEMENT = "income_statement"  # noise statement builder
    CASH_FLOW = "cash_flow"  # noise statement builder


class TableUnavailableError(ValueError):
    """A table kind an era's register denies, a placement the
    register does not carry, or a kind with nothing to carry."""


@dataclass(frozen=True)
class TableRow:
    """One row of a realized table, as state records it."""

    label: str
    risk_class: RiskClass | None
    composition: str  # instrument composition key; "" for non-instrument rows
    values: tuple[tuple[str, int | str], ...]  # (column, value) per value column
    # The side the row presents, for the stance kind: "purchased"
    # or "sold" (R-B11 in tabular form, mined T2). A futures row's
    # side is its instrument state's stance fact; the row records
    # it so the table's state proves the side it presents.
    stance: str = ""


_SWAP_INDEXES = (
    "three-month LIBOR",
    "one-month LIBOR",
    "SOFR",
    "the prime rate",
)


def _format(template: str, *, date: str, year: int, possessive: str) -> str:
    out = template
    for token, value in (
        ("{year+1}", str(year + 1)),
        ("{year+2}", str(year + 2)),
        ("{year+3}", str(year + 3)),
        ("{year+4}", str(year + 4)),
        ("{year-1}", str(year - 1)),
        ("{year-2}", str(year - 2)),
        ("{year}", str(year)),
        ("{date}", date),
        ("{possessive}", possessive),
    ):
        out = out.replace(token, value)
    return out


def _instrument_label(inst: InstrumentState) -> str:
    record = _COMPOSITIONS.get(inst.composition)
    phrase = record.phrase() if record is not None else inst.composition
    return phrase.capitalize()


def _totals(
    rows: list[TableRow], columns: tuple[str, ...]
) -> tuple[tuple[str, int | str], ...]:
    totals = []
    for column in columns:
        values = [dict(row.values)[column] for row in rows]
        if values and all(isinstance(value, int) for value in values):
            totals.append((column, sum(values)))
    return tuple(totals)


def _instrument_rows(
    kind: TableKind,
    instruments: list[InstrumentState],
    rng: random.Random,
    columns: tuple[str, ...],
    year: int,
) -> list[TableRow]:
    rows: list[TableRow] = []
    for inst in instruments:
        label = _instrument_label(inst)
        if kind is TableKind.FAIR_VALUE_GRID:
            values = (
                (columns[0], rng.randint(5, 950)),
                (columns[1], rng.randint(0, 120)),
                (columns[2], rng.randint(0, 120)),
            )
        elif kind is TableKind.NOTIONAL_VS_FV:
            values = (
                (columns[0], rng.randint(5, 950)),
                (columns[1], rng.randint(-120, 120)),
            )
        elif kind is TableKind.MATURITY:
            notional = rng.randint(5, 950)
            if inst.maturity_year is not None:
                offset = inst.maturity_year - year
            else:
                offset = rng.randint(1, 6)
            bucket = min(max(offset, 1), 5) - 1
            values = tuple(
                (column, notional if index == bucket else 0)
                for index, column in enumerate(columns)
            )
        elif kind is TableKind.COMPARATIVE:
            current = rng.randint(5, 950)
            values = (
                (columns[0], current),
                (columns[1], max(0, current + rng.randint(-200, 200))),
                (columns[2], max(0, current + rng.randint(-250, 250))),
            )
        elif kind is TableKind.FX_EXPOSURE:
            values = (
                (columns[0], rng.randint(5, 950)),
                (columns[1], rng.randint(-120, 120)),
            )
        elif kind is TableKind.ASSET_LIABILITY_FV:
            if rng.random() < 0.5:
                values = ((columns[0], rng.randint(1, 120)), (columns[1], 0))
            else:
                values = ((columns[0], 0), (columns[1], rng.randint(1, 120)))
        elif kind is TableKind.FV_HIERARCHY:
            total = rng.randint(5, 120)
            level3 = total // 8 if rng.random() < 0.25 else 0
            level1 = total // 12 if rng.random() < 0.2 else 0
            values = (
                (columns[0], level1),
                (columns[1], total - level1 - level3),
                (columns[2], level3),
                (columns[3], total),
            )
        elif kind is TableKind.OFFSETTING:
            gross = rng.randint(10, 150)
            offset = rng.randint(0, gross // 2)
            presented = gross - offset
            not_offset = rng.randint(0, presented)
            values = (
                (columns[0], gross),
                (columns[1], offset),
                (columns[2], presented),
                (columns[3], not_offset),
                (columns[4], presented - not_offset),
            )
        elif kind is TableKind.LOCATION_FV:
            # The FAS 161 location column (mined T12): the row's
            # fair value and the balance-sheet line it sits on,
            # the side drawn with the value so the state proves
            # which line carries the row.
            if rng.random() < 0.5:
                location = rng.choice(_DATA["row_locations"]["assets"])
            else:
                location = rng.choice(_DATA["row_locations"]["liabilities"])
            values = (
                (columns[0], rng.randint(1, 120)),
                (columns[1], location),
            )
        elif kind is TableKind.SWAP_DETAIL:
            # One row per swap (mined T16): the floating index,
            # the fixed rate, both fair-value sides, the row's
            # own balance-sheet location, and its maturity.
            asset = rng.randint(0, 120)
            liability = 0 if asset else rng.randint(1, 120)
            locations = (
                _DATA["row_locations"]["assets"]
                if asset
                else _DATA["row_locations"]["liabilities"]
            )
            maturity = (
                inst.maturity_year
                if inst.maturity_year is not None
                else year + rng.randint(1, 8)
            )
            values = (
                (columns[0], rng.randint(25, 950)),
                (columns[1], rng.choice(_SWAP_INDEXES)),
                (columns[2], f"{rng.uniform(1.0, 7.5):.2f}%"),
                (columns[3], asset),
                (columns[4], liability),
                (columns[5], rng.choice(locations)),
                (columns[6], str(maturity)),
            )
        elif kind is TableKind.GROSS_NETTING:
            # Gross amounts, not offset (mined T17): designation
            # and master-netting status are row facts, carried as
            # values so the state proves the subject / not-subject
            # split the presentation is built on.
            values = (
                (columns[0], rng.randint(25, 950)),
                (columns[1], rng.randint(0, 120)),
                (columns[2], rng.randint(0, 120)),
                (
                    columns[3],
                    "Designated as hedging instruments"
                    if inst.designated
                    else "Not designated",
                ),
                (
                    columns[4],
                    "Subject to master netting arrangements"
                    if rng.random() < 0.7
                    else "Not subject to master netting arrangements",
                ),
            )
        else:  # pragma: no cover - dispatch guards the kinds
            raise TableUnavailableError(f"kind {kind.value} takes no instruments")
        rows.append(
            TableRow(
                label=label,
                risk_class=inst.risk_class,
                composition=inst.composition,
                values=values,
            )
        )
    return rows


def _stance_rows(
    instruments: list[InstrumentState],
    rng: random.Random,
    columns: tuple[str, ...],
) -> list[TableRow]:
    """Stance rows (mined T2): the filer's side is the row label.

    A futures row's side is the instrument state's stance fact
    (long presents as purchased, short as sold — R-B11 in tabular
    form, where the side is never a sentence). Forward rows carry
    their presented side in the row's own state, alternating by
    placement order; any other composition presents as one plain
    row. Values are the comparative notionals, current and prior.
    """
    rows: list[TableRow] = []
    forward_ordinal = 0
    seen: set[tuple[str, str]] = set()
    for inst in instruments:
        record = _COMPOSITIONS.get(inst.composition)
        base = record.base if record is not None else ""
        if inst.stance is not None:
            side = "purchased" if inst.stance.value == "long" else "sold"
        elif base == "forward contract":
            side = "purchased" if forward_ordinal % 2 == 0 else "sold"
            forward_ordinal += 1
        else:
            side = ""
        key = (inst.composition, side)
        if key in seen:
            continue
        seen.add(key)
        label = _instrument_label(inst)
        if side:
            label = f"{label} {side}"
        current = rng.randint(5, 950)
        values = (
            (columns[0], current),
            (columns[1], max(0, current + rng.randint(-200, 200))),
        )
        rows.append(
            TableRow(
                label=label,
                risk_class=inst.risk_class,
                composition=inst.composition,
                values=values,
                stance=side,
            )
        )
    return rows


def _production_rows(
    instruments: list[InstrumentState],
    rng: random.Random,
    columns: tuple[str, ...],
    year: int,
) -> list[TableRow]:
    """Production-share rows (mined T4): open collar positions by
    quarter, with floor/ceiling pairs and the basis-swap volume
    that re-points the collar's index to the delivery points.

    The kind carries a collar construction: with no collar-base
    instrument placed it has nothing to carry and refuses.
    """
    collars = [
        inst
        for inst in instruments
        if (_COMPOSITIONS.get(inst.composition) is not None)
        and _COMPOSITIONS[inst.composition].base == "collar"
    ]
    if not collars:
        raise TableUnavailableError(
            "table kind production_share has no collar to carry: "
            "it tables open collar positions by period"
        )
    collar = collars[0]
    rows: list[TableRow] = []
    for _index, quarter in enumerate(
        ("First quarter", "Second quarter", "Third quarter", "Fourth quarter")
    ):
        floor = rng.randint(2, 6)
        # Volumes are quantities, not money: they ride as strings
        # so the renderer leaves them bare; floor/ceiling are
        # prices and keep the money form.
        values = (
            (columns[0], str(rng.randint(1, 900))),
            (columns[1], floor),
            (columns[2], floor + rng.randint(1, 5)),
            (columns[3], str(rng.randint(0, 400))),
        )
        rows.append(
            TableRow(
                label=f"{quarter} {year + 1}",
                risk_class=collar.risk_class,
                composition=collar.composition,
                values=values,
            )
        )
    return rows


def _leg_schedule_rows(
    instruments: list[InstrumentState],
    rng: random.Random,
    columns: tuple[str, ...],
) -> list[TableRow]:
    """Rows of the FX leg schedule (mined FX T9).

    One row per agreement, keyed by the functional currency of
    the subsidiary that entered it; the receive/pay leg direction
    is carried in the row's state values, not in a class label —
    the leg direction is the state the schedule proves. Currency
    names ride the slots inventory's carried currency list.
    """
    names = [name.removeprefix("the ") for name in _SLOTS["currencies"]]
    rows: list[TableRow] = []
    for inst in instruments:
        functional, receive, pay = rng.sample(names, 3)
        rate = f"{rng.uniform(0.6, 1.9):.4f}".rstrip("0").rstrip(".")
        rows.append(
            TableRow(
                label=functional.capitalize(),
                risk_class=inst.risk_class,
                composition=inst.composition,
                values=(
                    (columns[0], receive.capitalize()),
                    (columns[1], pay.capitalize()),
                    (columns[2], rng.randint(5, 950)),
                    (columns[3], rate),
                    (columns[4], rng.randint(-120, 120)),
                ),
            )
        )
    return rows


def _class_rows(
    kind: TableKind,
    classes: list[RiskClass],
    rng: random.Random,
    columns: tuple[str, ...],
) -> list[TableRow]:
    rows: list[TableRow] = []
    for cls in classes:
        label = _SLOTS["classes"][cls.value]["generic_plural"].capitalize()
        if kind is TableKind.AOCI_RECONCILIATION:
            beginning = rng.randint(-80, 80)
            recognized = rng.randint(-60, 60)
            reclassified = rng.randint(-40, 40)
            # The ending balance is arithmetic on the row's own
            # state values, so the state proves the column.
            values = (
                (columns[0], beginning),
                (columns[1], recognized),
                (columns[2], reclassified),
                (columns[3], beginning + recognized - reclassified),
            )
        elif kind is TableKind.AOCI_RECLASSIFICATION:
            values = (
                (columns[0], rng.randint(1, 60)),
                (columns[1], rng.choice(_DATA["income_locations"])),
            )
        else:  # DERIVATIVE_IMPACT
            values = (
                (columns[0], rng.randint(-90, 90)),
                (columns[1], rng.randint(-60, 60)),
            )
        rows.append(
            TableRow(label=label, risk_class=cls, composition="", values=values)
        )
    return rows


def _statement_rows(
    kind: TableKind, rng: random.Random, columns: tuple[str, ...]
) -> list[TableRow]:
    scale = {
        TableKind.BALANCE_SHEET: 9000,
        TableKind.INCOME_STATEMENT: 6000,
        TableKind.CASH_FLOW: 3000,
    }[kind]
    rows = []
    for line in _DATA["statement_lines"][kind.value]:
        values = (
            (columns[0], rng.randint(10, scale)),
            (columns[1], rng.randint(10, scale)),
        )
        rows.append(
            TableRow(label=line, risk_class=None, composition="", values=values)
        )
    return rows
