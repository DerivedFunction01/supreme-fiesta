"""Mined IR construction families (plan step 6m, mined IR pass).

The fixture-mined IR record (`census/mined-templates-ir.md`)
priced the constructions old2's IR stock could not reach: its
instruments and exposures carried, the constructions absent.
This module builds the mined PARTIAL and LACKS constructions as
specimen families, each proved from generator state in the
package's standing form — the scenario names the construction's
priced facts, the instruments carry the positions, and no proof
reads the prose:

- T4, two-way debt-mix management with a variable-to-variable
  (basis) swap under a stated target mix.
- T14, bank customer-accommodation swaps: the intermediary
  form — two linked swaps, neither designated, the bank's
  persona an intermediary, not old2's end user.
- T15, the non-designated IR swap + cross-currency swap pair
  re-denominating one loan, each leg's earnings line stated.
- T18, forward-starting swaps: settled at the issuance they
  hedged, the result amortized over the issued notes' life.
- T19, layered percentage-of-notional coverage, stepping up
  mid-life under blended fixed rates.
- T12 / T16 / T17, the tabular forms, through the table
  engine's new kinds.

Era availability follows the mined specimens: a construction
generates only in the eras its specimens attest, under the
register discipline the rest of the package carries.
"""

from __future__ import annotations

import random

from generator2 import tables
from generator2.contracts import (
    Era,
    ExposureState,
    InstrumentState,
    MagnitudeBand,
    Persona,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from generator2.eras import register_version
from generator2.generate import _Composer

_DESIGNATION_ERAS = (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU)
_TABULAR_ERAS = (Era.FAS161, Era.OFFSETTING_ASU)

# Loan re-denomination targets (mined T15): the currency the
# loan is converted into and the index that currency's leg
# floats on.
_REDENOMINATION_TARGETS = (
    ("the Brazilian real", "CDI"),
    ("the Mexican peso", "TIIE"),
    ("the euro", "EURIBOR"),
)


def _services(seed: int, era: Era, kind: PositionKind) -> _Composer:
    """A composer borrowed for its services (subject, date,
    seeded draw); the families here assemble their own text and
    state, as the AOCI families do."""
    return _Composer(
        SpecimenRequest(
            seed=seed, era=era, positions={RiskClass.IR: kind}
        )
    )


def _state(
    seed: int,
    era: Era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...],
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if is_position_instrument(inst):
            counts[inst.risk_class] += 1
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=instruments,
        exposure_counts=counts,
        exposure_map={cls: counts[cls] > 0 for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={
            "derivatives": [
                {"class": inst.risk_class.value, "composition": inst.composition}
                for inst in instruments
            ],
            "stub": False,
        },
    )


def _refuse(family: str, era: Era, eras: tuple[Era, ...], reason: str) -> None:
    if era not in eras:
        raise ValueError(
            f"the {family} construction is attested in "
            f"{', '.join(e.value for e in eras)}; era {era.value} "
            f"is refused: {reason}"
        )


# ---------------------------------------------------------------
# T4 — two-way debt-mix management with a basis swap
# ---------------------------------------------------------------


def basis_swap_specimen(seed: int, era: Era) -> Specimen:
    """Two-way conversions under a stated target mix, plus a
    variable-to-variable basis swap (mined T4, FY1999). The
    state carries the priced facts: the target mix, both
    conversion directions, and the basis swap's instrument."""
    _refuse(
        "debt-mix basis swap",
        era,
        (Era.PRE2001, Era.FAS133),
        "the mined construction is pre-tabular prose; the "
        "tabular-era stock does not carry it",
    )
    composer = _services(seed, era, PositionKind.HELD)
    rng = composer.rng
    subject = composer.subj()
    fixed_pct = rng.choice((40, 50, 60))
    notional = rng.randint(100, 900)
    instruments = (
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
        ),
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
        ),
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_basis_swap",
            position=PositionKind.HELD,
        ),
    )
    text = " ".join(
        [
            (
                f"{subject} maintains a percentage of fixed- and "
                f"variable-rate debt within parameters set by "
                f"management, targeting {fixed_pct}% fixed-rate "
                f"and {100 - fixed_pct}% variable-rate debt."
            ),
            (
                f"Accordingly, {subject} enters into agreements "
                f"to effectively convert variable-rate debt to "
                f"fixed-rate debt and to effectively convert "
                f"fixed-rate debt to variable-rate debt, "
                f"principally indexed to LIBOR."
            ),
            (
                f"{subject} has also entered into "
                f"variable-to-variable interest rate swap "
                f"contracts to convert the stated variable rates "
                f"on ${notional} million of its senior notes to "
                f"an average rate slightly above LIBOR."
            ),
        ]
    )
    state = _state(
        seed,
        era,
        {
            "family": "debt_mix_basis_swap",
            "target_mix": {
                "fixed_pct": fixed_pct,
                "variable_pct": 100 - fixed_pct,
            },
            "conversions": ["variable_to_fixed", "fixed_to_variable"],
            "basis_swap": {
                "composition": "interest_rate_basis_swap",
                "notional": notional,
                "hedged_item": "senior notes",
                "target_index": "LIBOR",
            },
        },
        instruments,
    )
    return Specimen(text=text, state=state)


# ---------------------------------------------------------------
# T14 — bank customer-accommodation swaps
# ---------------------------------------------------------------


def accommodation_specimen(seed: int, era: Era) -> Specimen:
    """The bank intermediary form (mined T14, FY2009). The
    persona is a commercial bank whose IR position exists
    because a customer wanted one: a swap written for a loan
    borrower, offset by a dealer swap. The pair shares a link,
    neither is designated, and the scenario names the residual
    exposure as counterparty credit — a real position, proved,
    that is not a debt hedge."""
    _refuse(
        "customer accommodation",
        era,
        _DESIGNATION_ERAS,
        "the form's not-designated earnings language is "
        "designation-regime prose",
    )
    composer = _services(seed, era, PositionKind.HELD)
    subject = composer.subj()
    persona = Persona(
        name=composer.company,
        industry="commercial banking",
        era=era,
        fiscal_year=composer.year,
        exposures={
            cls: ExposureState(
                MagnitudeBand.MATERIAL
                if cls is RiskClass.IR
                else MagnitudeBand.NONE
            )
            for cls in RiskClass
        },
    )
    instruments = (
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
            link_id="accommodation",
        ),
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
            link_id="accommodation",
        ),
    )
    text = " ".join(
        [
            (
                f"{subject} utilizes interest rate swap contracts "
                f"to help commercial loan borrowers manage their "
                f"interest rate risk."
            ),
            (
                "The swap contracts with commercial loan "
                "borrowers allow them to convert floating rate "
                "loan payments to fixed rate loan payments."
            ),
            (
                f"When {subject} enters into a swap with a "
                f"borrower, it enters into an offsetting swap "
                f"with a dealer counterparty."
            ),
            (
                "For derivatives not designated as hedges, "
                "changes in fair value are recognized in "
                "earnings, in noninterest income."
            ),
        ]
    )
    state = _state(
        seed,
        era,
        {
            "family": "customer_accommodation",
            "persona": {
                "industry": persona.industry,
                "role": "bank_intermediary",
            },
            "legs": ["customer_facing", "offsetting_dealer"],
            "residual_exposure": "counterparty credit exposure",
        },
        instruments,
    )
    return Specimen(text=text, state=state)


# ---------------------------------------------------------------
# T15 — non-designated IR swap + CCIRS pair on one loan
# ---------------------------------------------------------------


def redenomination_specimen(seed: int, era: Era) -> Specimen:
    """One loan re-denominated by a swap pair (mined T15,
    FY2011). An interest rate swap and a cross-currency swap
    jointly convert a U.S. dollar LIBOR loan into a
    foreign-currency loan on that currency's index, expressly
    not designated; the scenario states each leg's earnings
    line separately, and the shared link proves the pair as
    one construction over two class rows."""
    _refuse(
        "loan redenomination pair",
        era,
        _DESIGNATION_ERAS,
        "the pair is expressly not designated; that language "
        "requires the designation regime",
    )
    composer = _services(seed, era, PositionKind.HELD)
    rng = composer.rng
    subject = composer.subj()
    currency, index = rng.choice(_REDENOMINATION_TARGETS)
    amount = rng.randint(50, 600)
    instruments = (
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
            link_id="redenomination",
        ),
        InstrumentState(
            risk_class=RiskClass.FX,
            composition="cross_currency_swap",
            position=PositionKind.HELD,
            link_id="redenomination",
            ccirs=True,
        ),
    )
    text = " ".join(
        [
            (
                f"To hedge the currency risk on its term loan, "
                f"{subject} entered into an interest rate swap "
                f"agreement and a cross currency swap transaction "
                f"designed to convert the outstanding ${amount} "
                f"million US dollar LIBOR loan to a {currency} "
                f"{index}-based loan."
            ),
            (
                f"{subject} has not designated this agreement as "
                f"a hedging instrument; changes in the fair value "
                f"of the cross currency swap are recorded in "
                f"other income (expense) and changes in the fair "
                f"value of the interest rate swap are recorded as "
                f"interest expense."
            ),
        ]
    )
    state = _state(
        seed,
        era,
        {
            "family": "loan_redenomination",
            "loan": {
                "amount": amount,
                "currency_from": "U.S. dollar",
                "index_from": "LIBOR",
                "currency_to": currency,
                "index_to": index,
            },
            "designated": False,
            "earnings_lines": {
                "IR": "interest expense",
                "FX": "other income (expense)",
            },
        },
        instruments,
    )
    return Specimen(text=text, state=state)


# ---------------------------------------------------------------
# T18 — forward-starting swaps hedging an anticipated issuance
# ---------------------------------------------------------------


def forward_starting_specimen(seed: int, era: Era) -> Specimen:
    """The hedge complete before the hedged item exists
    (mined T18, FY2019). The swap stands exited in the state:
    it settled at the issuance it hedged, inside the specimen's
    own year, and its settlement result is amortized over the
    issued notes' life — the scenario carries both facts."""
    _refuse(
        "forward-starting swap",
        era,
        _DESIGNATION_ERAS,
        "the settlement-amortization form is designation-"
        "regime hedge accounting",
    )
    composer = _services(seed, era, PositionKind.HELD)
    rng = composer.rng
    subject = composer.subj()
    notional = rng.randint(100, 1500)
    result = rng.choice(("gain", "loss"))
    month = rng.choice(
        ("January", "March", "May", "June", "September", "November")
    )
    instruments = (
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="forward_starting_swap",
            position=PositionKind.EXITED,
            designated=True,
            entry_year=composer.year - 1,
            maturity_year=composer.year,
        ),
    )
    text = " ".join(
        [
            (
                f"Prior to the {month} {composer.year} debt "
                f"issuance, {subject} entered into "
                f"forward-starting interest rate swap agreements "
                f"with a total notional value of ${notional} "
                f"million to hedge the anticipated underlying "
                f"U.S. Treasury interest rate."
            ),
            (
                "These swaps were matched to the expected "
                "issuance and settled at issuance; the resulting "
                f"{result} is amortized over the life of the "
                "issued notes as an adjustment to interest "
                "expense."
            ),
        ]
    )
    state = _state(
        seed,
        era,
        {
            "family": "forward_starting",
            "hedged_item": "the forecasted issuance of fixed-rate debt",
            "settled_at": "issuance",
            "settlement_result": result,
            "amortization": (
                "over the life of the issued notes as an "
                "adjustment to interest expense"
            ),
        },
        instruments,
    )
    return Specimen(text=text, state=state)


# ---------------------------------------------------------------
# T19 — layered percentage-of-notional coverage
# ---------------------------------------------------------------


def layered_coverage_specimen(seed: int, era: Era) -> Specimen:
    """Coverage as a percentage of notional, stepping up
    (mined T19, FY2022). The priced elements are the coverage
    steps: the scenario carries each step's percentage and
    blended rate in order, strictly increasing, over one
    unsecured term loan; the placed swaps prove the position."""
    _refuse(
        "layered percentage coverage",
        era,
        (Era.OFFSETTING_ASU,),
        "the construction is attested in the offsetting-era "
        "stock alone",
    )
    composer = _services(seed, era, PositionKind.DESIGNATED)
    rng: random.Random = composer.rng
    subject = composer.subj()
    loan = rng.randint(400, 2000)
    pct_first = rng.choice((40, 50, 60))
    pct_second = pct_first + rng.choice((20, 25, 30))
    rate_first = f"{rng.uniform(2.0, 5.5):.2f}"
    rate_second = f"{rng.uniform(2.0, 5.5):.2f}"
    step_year = composer.year + rng.randint(2, 4)
    maturity_year = step_year + rng.randint(3, 6)
    additional = rng.randint(2, 4)
    instruments = tuple(
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.DESIGNATED,
            designated=True,
            entry_year=composer.year,
            maturity_year=maturity_year,
        )
        for _ in range(additional + 1)
    )
    text = " ".join(
        [
            (
                f"In {composer.year}, {subject} entered into "
                f"{additional} additional interest rate swaps "
                f"which, combined with the amended swaps, result "
                f"in an average blended fixed interest rate of "
                f"{rate_first}% plus the applicable spread on "
                f"{pct_first}% of the notional value of the "
                f"${loan} million unsecured term loan until "
                f"{step_year}, and {rate_second}% thereafter on "
                f"{pct_second}% of the notional until maturity "
                f"in {maturity_year}."
            ),
            (
                f"{subject} has concluded that each of these "
                f"swaps is effective and qualifies for hedge "
                f"accounting treatment."
            ),
        ]
    )
    state = _state(
        seed,
        era,
        {
            "family": "layered_percentage_coverage",
            "loan_notional": loan,
            "coverage_steps": [
                {
                    "until_year": step_year,
                    "pct": pct_first,
                    "blended_rate": rate_first,
                },
                {
                    "until_year": maturity_year,
                    "pct": pct_second,
                    "blended_rate": rate_second,
                },
            ],
            "effectiveness_conclusion": "effective; qualifies for hedge accounting",
        },
        instruments,
    )
    return Specimen(text=text, state=state)


# ---------------------------------------------------------------
# T12 / T16 / T17 — the tabular forms, through the table engine
# ---------------------------------------------------------------


def location_tables_specimen(seed: int, era: Era) -> Specimen:
    """The FAS 161 location table, split by designation
    (mined T12, FY2009; coverage residual F25). Two location
    tables realized over the designated and not-designated
    instrument subsets, so the split is a fact of the placed
    instruments' flags, not of the headings; the rows cross
    classes as the mined form does."""
    _refuse(
        "location and fair value table",
        era,
        _TABULAR_ERAS,
        "the location-column table is the FAS 161 tabular "
        "regime's form",
    )
    composer = _services(seed, era, PositionKind.DESIGNATED)
    designated = (
        InstrumentState(RiskClass.IR, "interest_rate_swap",
                        PositionKind.DESIGNATED, designated=True),
        InstrumentState(RiskClass.FX, "fx_forward",
                        PositionKind.DESIGNATED, designated=True),
        InstrumentState(RiskClass.CP, "commodity_swap",
                        PositionKind.DESIGNATED, designated=True),
    )
    not_designated = (
        InstrumentState(RiskClass.IR, "interest_rate_swap",
                        PositionKind.HELD),
        InstrumentState(RiskClass.FX, "fx_forward",
                        PositionKind.HELD),
    )
    parts = []
    realized = []
    for heading, subset in (
        ("Derivatives designated as hedging instruments", designated),
        ("Derivatives not designated as hedging instruments", not_designated),
    ):
        text, table_state = tables.realize_table(
            tables.TableKind.LOCATION_FV,
            era=era,
            rng=composer.rng,
            instruments=subset,
            date=composer.date,
            year=composer.year,
            possessive=composer.possessive(composer.subj()),
        )
        parts.append(f"{heading}\n{text}")
        realized.append(table_state.as_scenario())
    instruments = designated + not_designated
    state = _state(
        seed,
        era,
        {"family": "location_fair_value_tables", "tables": realized},
        instruments,
    )
    return Specimen(text="\n".join(parts), state=state)


def swap_detail_specimen(seed: int, era: Era) -> Specimen:
    """The per-swap detail table (mined T16, FY2012): one row
    per swap — index, fixed rate, both fair-value sides, the
    row's own location, maturity — realized by the table
    engine over three designated IR swaps, its state carried
    in the scenario."""
    _refuse(
        "per-swap detail table",
        era,
        _TABULAR_ERAS,
        "the per-row location column is the FAS 161 tabular "
        "regime's form",
    )
    composer = _services(seed, era, PositionKind.DESIGNATED)
    instruments = tuple(
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.DESIGNATED,
            designated=True,
            entry_year=composer.year - offset,
            maturity_year=composer.year + 3 + offset,
        )
        for offset in range(3)
    )
    text, table_state = tables.realize_table(
        tables.TableKind.SWAP_DETAIL,
        era=era,
        rng=composer.rng,
        instruments=instruments,
        date=composer.date,
        year=composer.year,
        possessive=composer.possessive(composer.subj()),
    )
    state = _state(
        seed,
        era,
        {"family": "swap_detail_table", "table": table_state.as_scenario()},
        instruments,
    )
    return Specimen(text=text, state=state)


def gross_netting_specimen(seed: int, era: Era) -> Specimen:
    """Gross fair values not offset, split by master-netting
    status (mined T17, FY2019): one table whose rows carry
    designation and netting status as state, over a book that
    includes an interest rate lock commitment line — the
    treasury lock standing not designated, as mined."""
    _refuse(
        "gross not-offset presentation",
        era,
        (Era.OFFSETTING_ASU,),
        "the gross/not-offset presentation is ASU 2011-11's "
        "form, carried by the offsetting register alone",
    )
    composer = _services(seed, era, PositionKind.DESIGNATED)
    instruments = (
        InstrumentState(RiskClass.IR, "interest_rate_swap",
                        PositionKind.DESIGNATED, designated=True),
        InstrumentState(RiskClass.IR, "interest_rate_swap",
                        PositionKind.HELD),
        InstrumentState(RiskClass.IR, "treasury_lock",
                        PositionKind.HELD),
        InstrumentState(RiskClass.EQ, "equity_forward",
                        PositionKind.HELD),
        InstrumentState(RiskClass.FX, "fx_forward",
                        PositionKind.DESIGNATED, designated=True),
    )
    text, table_state = tables.realize_table(
        tables.TableKind.GROSS_NETTING,
        era=era,
        rng=composer.rng,
        instruments=instruments,
        date=composer.date,
        year=composer.year,
        possessive=composer.possessive(composer.subj()),
    )
    state = _state(
        seed,
        era,
        {"family": "gross_netting_presentation", "table": table_state.as_scenario()},
        instruments,
    )
    return Specimen(text=text, state=state)
