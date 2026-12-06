"""Mined FX constructions (plan step 6m, census mined-templates-fx).

The fixture mining priced 20 FX templates against old2's stock:
5 LACKS and 15 PARTIALs whose missing part is structure —
co-occurrence, document-set carriage, era form, or placement —
not instruments or exposures, which the revival already carries.
This module builds the LACKS and the PARTIALs' missing structure
as standalone specimen constructors, in the form the step-6f
families established (designation, embedded, aoci): each
constructor draws from a composer seeded on the caller's seed,
places its own instrument state, and returns a specimen whose
state record proves the construction's truth — the facts the
prose states (percent hedged, notional splits, rollforward
balances, designation split) are drawn into the scenario first
and rendered from it, so prose and state agree by construction.

Era rule: a construction is available from its attested era
forward — prose forms persist into later registers unless a
regime change removes them. The one era-locked form here is the
deferral-era forward (T1): deferral accounting ends at SFAS 133
adoption, so the form stands in pre2001 only and every later era
is refused. Designation-bearing forms refuse pre2001, where any
designation vocabulary is an anachronism the fixtures do not
attest. Two mined forms are not built here: the no-exposure
denial (T13) and the may-use permission form (T14) are non-user
forms, lane 6j's false-positive build; the same office carries
the single-leg absence and mention forms T4, T6, and T17.
"""

from __future__ import annotations

import json

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.docsets import DocumentSet, assemble_set
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))

_ALL_ERAS = (Era.PRE2001, Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU)
_DESIGNATION_ERAS = (Era.FAS133, Era.FAS161, Era.OFFSETTING_ASU)
_FAS161_ERAS = (Era.FAS161, Era.OFFSETTING_ASU)
_OFFSETTING_ONLY = (Era.OFFSETTING_ASU,)


def _require_era(form: str, era: Era, allowed: tuple[Era, ...]) -> None:
    if era not in allowed:
        raise ValueError(
            f"mined FX form {form} is attested in "
            f"{', '.join(e.value for e in allowed)}, not {era.value}"
        )


def _composer(seed: int, era: Era) -> _Composer:
    return _Composer(
        SpecimenRequest(seed=seed, era=era, positions={RiskClass.FX: PositionKind.HELD})
    )


def _instrument(
    composition: str,
    kind: PositionKind,
    *,
    designated: bool = False,
    entry_year: int | None = None,
    maturity_year: int | None = None,
) -> InstrumentState:
    return InstrumentState(
        risk_class=RiskClass.FX,
        composition=composition,
        position=kind,
        designated=designated,
        entry_year=entry_year,
        maturity_year=maturity_year,
    )


def _state(
    *,
    seed: int,
    era: Era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...] = (),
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
                {
                    "class": inst.risk_class.value,
                    "composition": inst.composition,
                    "position": inst.position.value,
                }
                for inst in instruments
            ],
            "stub": False,
        },
    )


def _specimen(c: _Composer, text: str, scenario: dict, instruments=()) -> Specimen:
    return Specimen(
        text=text,
        state=_state(
            seed=c.request.seed,
            era=c.request.era,
            scenario=scenario,
            instruments=tuple(instruments),
        ),
    )


# -- pre2001 ----------------------------------------------------------


def deferral_forward_specimen(seed: int, era: Era) -> Specimen:
    """T1: deferral-era forwards over existing balance-sheet
    exposures — settlement cash flows stated, no designation,
    fair-value, or effectiveness vocabulary anywhere (the
    pre-133 form). Era-locked to pre2001."""
    _require_era("T1 deferral forward", era, (Era.PRE2001,))
    c = _composer(seed, era)
    subject = c.subj()
    enters = c.verb("enter", "present", subject)
    source = c.rng.choice(["trade receivables and payables", "intercompany loans"])
    direction = c.rng.choice(["inflows", "outflows"])
    current = c.rng.randint(1, 90)
    prior = c.rng.randint(1, 90)
    instruments = [
        _instrument("fx_forward", PositionKind.HELD) for _ in range(c.rng.randint(1, 2))
    ]
    text = (
        f"{subject} occasionally {enters} into forward exchange "
        f"contracts only as a hedge against certain existing "
        f"economic exposures, and not for speculative or trading "
        f"purposes. These contracts reduce exposure to currency "
        f"movements affecting existing assets and liabilities "
        f"denominated in foreign currencies, such exposure "
        f"resulting primarily from {source}. Settlement of "
        f"forward exchange contracts resulted in net cash "
        f"{direction} totaling ${current} million in {c.year} "
        f"and ${prior} million in {c.year - 1}."
    )
    scenario = {
        "family": "fx_deferral_forward",
        "mined": "T1",
        "settlement": {
            "direction": direction,
            str(c.year): current,
            str(c.year - 1): prior,
        },
        "designation_vocabulary": False,
    }
    return _specimen(c, text, scenario, instruments)


# -- definition and accounting prose (no position) ---------------------

_ENUMERATED = (
    "interest rate swap agreement",
    "basis swap",
    "forward rate agreement",
    "commodity swap",
    "commodity option",
    "equity or equity index swap or option",
    "bond option",
    "interest rate option",
    "foreign exchange agreement",
    "rate cap, collar or floor agreement",
    "currency swap agreement",
    "cross-currency rate swap agreement",
    "swaption",
    "currency option",
)


def definition_enumeration_specimen(seed: int, era: Era) -> Specimen:
    """T2: the "Swap Contract" defined term of a credit
    agreement — the FX class grounded only as one member of a
    definition's enumeration, inside a debt document. A
    definition/mention form: no instrument is placed, and the
    state proves no position in any class."""
    c = _composer(seed, era)
    listing = ", ".join(_ENUMERATED[:-1]) + f", {_ENUMERATED[-1]}"
    text = (
        f'"Swap Contract" means any agreement, whether or not in '
        f"writing, that is {listing}, or any other similar "
        f"agreement, including any related confirmation."
    )
    scenario = {
        "family": "fx_definition_enumeration",
        "mined": "T2",
        "defined_term": "Swap Contract",
        "enumerated_instruments": list(_ENUMERATED),
        "truth": "definition_mention_only",
    }
    return _specimen(c, text, scenario)


def translation_rollforward_specimen(seed: int, era: Era) -> Specimen:
    """T3: the foreign currency translation account rollforward
    with realized transaction results stated per year. FX
    accounting prose carrying no derivative instrument; the
    ending balance is arithmetic on the state values, so the
    state proves the column."""
    c = _composer(seed, era)
    beginning = c.rng.randint(10, 400)
    change = c.rng.randint(-120, 120)
    ending = beginning + change
    realized_word = c.rng.choice(["gains", "losses"])
    realized_now = c.rng.randint(1, 40)
    realized_prior = c.rng.randint(1, 40)
    change_word = "gain" if change >= 0 else "loss"

    def money(value: int) -> str:
        return f"(${abs(value)})" if value < 0 else f"${value}"

    text = (
        f"The following is an analysis of changes in "
        f"{c.possessive(c.subj())} foreign currency translation "
        f"account:\n"
        f"Balance, beginning of year | {money(beginning)}\n"
        f"Foreign currency translation {change_word} | {money(change)}\n"
        f"Balance, end of year | {money(ending)}\n"
        f"Realized gains and losses from foreign currency "
        f"transactions included in the statements of earnings "
        f"resulted in {realized_word} of ${realized_now} million "
        f"in {c.year} and ${realized_prior} million in "
        f"{c.year - 1}."
    )
    scenario = {
        "family": "fx_translation_rollforward",
        "mined": "T3",
        "beginning_balance": beginning,
        "translation_change": change,
        "ending_balance": ending,
        "realized": {str(c.year): realized_now, str(c.year - 1): realized_prior},
    }
    return _specimen(c, text, scenario)


# -- fas133 ------------------------------------------------------------


def guideline_cooccurrence_specimen(seed: int, era: Era) -> Specimen:
    """T5: the three-part co-occurrence — enumerated hedging
    guidelines, natural-hedge mechanisms named as the first
    resort, and a dated none-in-place non-use leg, in one
    passage. The state names the three legs; no instrument is
    placed."""
    _require_era("T5 guideline co-occurrence", era, _DESIGNATION_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    text = (
        f"{subject} has adopted the following guidelines to "
        f"manage its foreign exchange exposures: (i) increase "
        f"the predictability of costs associated with goods whose "
        f"purchase price is not denominated in the functional "
        f"currency of the buyer; (ii) minimize the cost of "
        f"hedging through the use of naturally offsetting "
        f"positions (borrowing in local currency), netting, and "
        f"pooling; and (iii) where possible, sell product in the "
        f"functional currency of the producing operation. There "
        f"are no such hedging instruments in place at {c.date} "
        f"or through the date of this filing."
    )
    scenario = {
        "family": "fx_guideline_cooccurrence",
        "mined": "T5",
        "legs": ["guidelines", "natural_mechanisms", "dated_none_in_place"],
        "none_in_place_at": c.date,
    }
    return _specimen(c, text, scenario)


def designation_split_specimen(seed: int, era: Era) -> Specimen:
    """T7: the designation split inside one class in one
    document — undesignated forwards carried at fair value with
    an economic-offset claim beside qualifying forwards under
    cash flow hedge accounting. The split is the instruments'
    designated flags in state."""
    _require_era("T7 designation split", era, _DESIGNATION_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    entered = c.verb("enter", "past", subject)
    instruments = (
        _instrument("fx_forward", PositionKind.DESIGNATED, designated=True),
        _instrument("fx_forward", PositionKind.HELD),
    )
    text = (
        f"Consistent with its historical risk management "
        f"policies, {subject} {entered} into foreign currency "
        f"forwards during the year ended {c.date} to manage "
        f"currency fluctuation risks. All freestanding "
        f"derivatives are recorded at fair value. The "
        f"fluctuations in the value of these foreign currency "
        f"forwards do, however, effectively offset the impact of "
        f"changes in the value of the underlying risk. Forward "
        f"contracts that are used to hedge certain forecasted "
        f"transactions do qualify for hedge accounting treatment "
        f"as cash flow hedges."
    )
    scenario = {
        "family": "fx_designation_split",
        "mined": "T7",
        "designated": 1,
        "undesignated": 1,
    }
    return _specimen(c, text, scenario, instruments)


def valuation_source_specimen(seed: int, era: Era) -> Specimen:
    """T8: held forwards with a named valuation source (bank
    quotes) and a quantified sensitivity denial."""
    _require_era("T8 valuation source", era, _DESIGNATION_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    uses = c.verb("use", "present", subject)
    instruments = [
        _instrument("fx_forward", PositionKind.HELD) for _ in range(c.rng.randint(1, 2))
    ]
    text = (
        f"{subject} {uses} foreign currency forward exchange "
        f"contracts to offset the effect of exchange rate "
        f"fluctuations on certain foreign currency denominated "
        f"contracts. All derivatives are recognized on the "
        f"balance sheet at their fair value. The fair value of "
        f"existing contracts is not material. The fair values of "
        f"foreign currency contracts (used for hedging purposes) "
        f"are estimated by obtaining quotes from banks. A 10% "
        f"adverse change in foreign currency rates would not "
        f"have a material effect."
    )
    scenario = {
        "family": "fx_valuation_source",
        "mined": "T8",
        "valuation_source": "bank quotes",
        "sensitivity_percent": 10,
        "sensitivity_material": False,
    }
    return _specimen(c, text, scenario, instruments)


def anchor_pair_specimen(seed: int, era: Era) -> Specimen:
    """T10: in-year use stated, none open at the anchor date —
    the pair is the truth (register R-A1). The instrument stands
    exited in state, so `position_at_anchor` reads exited while
    the scenario names the in-year use."""
    _require_era("T10 anchor pair", era, _DESIGNATION_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    entered = c.verb("enter", "past", subject)
    instruments = (
        _instrument(
            "fx_forward",
            PositionKind.EXITED,
            entry_year=c.year,
            maturity_year=c.year,
        ),
    )
    possessive = c.possessive(subject)
    possessive = possessive[:1].upper() + possessive[1:]
    text = (
        f"{possessive} primary market "
        f"risk exposure relating to derivatives results from the "
        f"use of foreign currency forward contracts to offset "
        f"the impact of currency rates against accounts "
        f"receivable. There were no open contracts related to "
        f"accounts receivable as of {c.date}. {subject} "
        f"{entered} into several foreign currency forward "
        f"contracts in {c.year} to offset the impact of currency "
        f"rate change with regard to certain intercompany "
        f"payable obligations."
    )
    scenario = {
        "family": "fx_anchor_pair",
        "mined": "T10",
        "in_year_use": True,
        "open_at_anchor": False,
        "exposure": "fx_receivables_balance",
    }
    return _specimen(c, text, scenario, instruments)


def parent_on_behalf_specimen(seed: int, era: Era) -> Specimen:
    """T11: the parent hedges the subsidiaries' forecasted
    remittances — the hedging actor is the parent, the exposure
    owner is the subsidiary. The percent-hedged measure, the
    buy/sell notional split, the horizon, and the offsetting
    close-out practice are drawn into the scenario first and
    rendered from it."""
    _require_era("T11 parent on behalf", era, _DESIGNATION_ERAS)
    c = _composer(seed, era)
    percent = c.rng.randint(40, 95)
    sell = c.rng.randint(50, 800)
    buy = c.rng.randint(50, 800)
    horizon = c.rng.choice([6, 9, 12, 18])
    instruments = [_instrument("fx_forward", PositionKind.HELD) for _ in range(2)]
    text = (
        f"{c.company} uses foreign exchange contracts primarily "
        f"to hedge the risk that unremitted or future royalties "
        f"owed to its domestic subsidiaries may be adversely "
        f"affected by changes in foreign currency exchange "
        f"rates. At {c.date}, {c.company} had effectively hedged "
        f"approximately {percent}% of its subsidiaries' "
        f"estimated foreign currency exposures over the ensuing "
        f"{horizon}-month period. At {c.date}, {c.company} had "
        f"contracts for the sale of ${sell} million and the "
        f"purchase of ${buy} million of foreign currencies at "
        f"fixed rates. {c.company} often closes foreign exchange "
        f"contracts by purchasing an offsetting purchase "
        f"contract."
    )
    scenario = {
        "family": "fx_parent_on_behalf",
        "mined": "T11",
        "actor": "parent",
        "exposure_owner": "subsidiary",
        "percent_hedged": percent,
        "sell_notional": sell,
        "buy_notional": buy,
        "horizon_months": horizon,
        "closeout_practice": "offsetting_contract",
    }
    return _specimen(c, text, scenario, instruments)


# -- fas161 ------------------------------------------------------------


def ex13_loan_set(seed: int, era: Era) -> DocumentSet:
    """T12: long-term intercompany loans as a net-investment
    analog, carried in an EX-13 document set. The loan is a
    non-derivative instrument carrying the FX truth — its
    long-term-investment nature routes its FX result to
    accumulated other comprehensive income — so the set proves
    no derivative position, and its scenario names the loan as
    the carrier, in the exhibit document."""
    _require_era("T12 EX-13 intercompany loan", era, _FAS161_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    primary = Specimen(
        text=(
            f"Information concerning {c.possessive(subject)} "
            f"intercompany loans to foreign subsidiaries and the "
            f"related foreign currency translation is incorporated "
            f"by reference to Exhibit 13 to this annual report. No "
            f"derivative positions are stated in this document."
        ),
        state=_state(
            seed=seed,
            era=era,
            scenario={"role": "primary", "delegates_to": "ex13", "carries": []},
        ),
    )
    exhibit = Specimen(
        text=(
            f"{subject} has intercompany loans to its foreign "
            f"subsidiaries. These loans, on a consolidated basis, "
            f"are treated as being analogous to equity for "
            f"accounting purposes. Therefore, foreign exchange "
            f"gains or losses on these intercompany loans are "
            f"recorded in accumulated other comprehensive income "
            f"(loss)."
        ),
        state=_state(
            seed=seed,
            era=era,
            scenario={"role": "ex13", "carries": ["intercompany_loans"]},
        ),
    )
    scenario = {
        "form": "ex13_intercompany_loan",
        "mined": "T12",
        "evidence_document": "ex13",
        "fx_carrier": "intercompany_loans",
        "treatment": "long_term_investment_nature",
        "fx_result_routed_to": "accumulated_other_comprehensive_income",
        "documents": [
            {"role": "primary", "carries": []},
            {"role": "ex13", "carries": ["intercompany_loans"]},
        ],
    }
    return assemble_set(seed, era, (primary, exhibit), scenario)


def acquisition_forward_specimen(seed: int, era: Era) -> Specimen:
    """T15: an acquisition-related forward whose realized
    prior-year gain is all the current document carries — the
    hedged item is a business combination (the
    `fx_business_combination` exposure record)."""
    _require_era("T15 acquisition forward", era, _FAS161_ERAS)
    c = _composer(seed, era)
    gain = c.rng.randint(1, 60)
    country = c.rng.choice(_SLOTS["countries"])
    instruments = (
        _instrument(
            "fx_forward",
            PositionKind.EXITED,
            entry_year=c.year - 1,
            maturity_year=c.year - 1,
        ),
    )
    text = (
        f"Transaction gains of ${gain} million recognized in "
        f"{c.year - 1} relate to foreign currency forward "
        f"contracts entered into in connection with the "
        f"acquisition of a business in {country}; no such "
        f"contracts remain outstanding."
    )
    scenario = {
        "family": "fx_acquisition_forward",
        "mined": "T15",
        "hedged_item": "fx_business_combination",
        "gain": gain,
        "gain_year": c.year - 1,
        "country": country,
    }
    return _specimen(c, text, scenario, instruments)


def not_designated_offset_specimen(seed: int, era: Era) -> Specimen:
    """T16: the FAS 161-era not-designated form — forwards
    against denominated accounts, the earnings offset stated,
    a two-date notional comparative, and a counterparty-credit
    monitoring clause. The instruments are held and were never
    designated: designated and dedesignated both false in state
    (R-B6 — not designated is never dedesignated)."""
    _require_era("T16 not-designated offset", era, _FAS161_ERAS)
    c = _composer(seed, era)
    subject = c.subj()
    purchases = c.verb("purchase", "present", subject)
    monitors = c.verb("monitor", "present", subject)
    notional_now = c.rng.randint(25, 900)
    notional_prior = c.rng.randint(25, 900)
    gain = c.rng.randint(1, 80)
    prior_date = c.date.rsplit(",", 1)[0] + f", {c.year - 1}"
    instruments = [
        _instrument("fx_forward", PositionKind.HELD) for _ in range(c.rng.randint(1, 2))
    ]
    text = (
        f"{subject} {purchases} foreign currency forward "
        f"contracts to minimize the effect of fluctuating "
        f"foreign currency-denominated accounts on its reported "
        f"income. The foreign currency forward contracts are not "
        f"designated as hedges for accounting purposes. At "
        f"{c.date}, the notional amount of the foreign currency "
        f"forward contracts outstanding was approximately "
        f"${notional_now} million, compared with "
        f"${notional_prior} million at {prior_date}. {subject} "
        f"recorded gains on its foreign currency forward "
        f"contracts of ${gain} million, offsetting the "
        f"transaction losses recorded on the foreign "
        f"currency-denominated accounts. {subject} {monitors} "
        f"the credit standing of its counterparties under its "
        f"credit policies."
    )
    scenario = {
        "family": "fx_not_designated_offset",
        "mined": "T16",
        "notionals": {str(c.year): notional_now, str(c.year - 1): notional_prior},
        "offset_gain": gain,
        "designated": False,
    }
    return _specimen(c, text, scenario, instruments)


# -- offsetting_asu ------------------------------------------------------


def subsidiary_book_specimen(seed: int, era: Era) -> Specimen:
    """T18: subsidiary-placed forwards for forecasted inventory
    purchases — the acting party is the subsidiary set, split by
    country with per-country notionals in state, a stated tenor
    cap, a dealer-quote valuation source, and the negative leg
    (no fair value hedges designated in any year presented)."""
    _require_era("T18 subsidiary book", era, _OFFSETTING_ONLY)
    c = _composer(seed, era)
    countries = c.rng.sample(_SLOTS["countries"], 3)
    splits = [(country, c.rng.randint(10, 600)) for country in countries]
    cap = c.rng.choice([6, 9, 12])
    instruments = [
        _instrument("fx_forward", PositionKind.DESIGNATED, designated=True)
        for _ in splits
    ]
    names = f"{countries[0]}, {countries[1]} and {countries[2]}"
    amounts = " million, $".join(str(n) for _, n in splits)
    text = (
        f"The notional amounts of outstanding foreign currency "
        f"forward contracts used by {c.possessive(c.subj())} "
        f"subsidiaries in {names} to hedge forecasted purchases "
        f"of inventory were ${amounts} million, respectively. "
        f"The contracts have durations of no longer than {cap} "
        f"months. The foreign exchange contracts are measured at "
        f"fair value using information quoted by foreign "
        f"exchange dealers. No fair value hedges were designated "
        f"in any of the three years presented."
    )
    scenario = {
        "family": "fx_subsidiary_book",
        "mined": "T18",
        "splits": [
            {"country": country, "notional": notional} for country, notional in splits
        ],
        "tenor_cap_months": cap,
        "valuation_source": "foreign exchange dealers",
        "fair_value_hedges_designated": False,
    }
    return _specimen(c, text, scenario, instruments)


def ccirs_combination_specimen(seed: int, era: Era) -> Specimen:
    """T19: forwards, cross-currency swaps, and collars over
    one exposure complex (ship construction contracts) —
    designated and non-designated members coexisting, an
    average-notional measure, and the forwards' fair value
    stated as a liability. The swap stands as a plain FX-book
    instrument (its episodic balance-remeasurement use), not as
    the R-B1 projection: no ccirs flag, no ir row."""
    _require_era("T19 CCIRS combination", era, _OFFSETTING_ONLY)
    c = _composer(seed, era)
    subject = c.subj()
    enters = c.verb("enter", "present", subject)
    liability = c.rng.randint(1, 200)
    average = c.rng.randint(50, 900)
    currency = c.rng.choice(_SLOTS["currencies"]).removeprefix("the ")
    instruments = (
        _instrument("fx_forward", PositionKind.DESIGNATED, designated=True),
        _instrument("cross_currency_swap", PositionKind.HELD),
        _instrument("fx_collar", PositionKind.HELD),
    )
    text = (
        f"{subject} {enters} into foreign currency forward "
        f"contracts and utilizes "
        f"cross-currency swap agreements and collar options to "
        f"manage portions of the exposure to movements in "
        f"foreign currency exchange rates. The estimated fair "
        f"value, as of {c.date}, of {c.possessive(subject)} "
        f"{currency}-denominated forward contracts associated "
        f"with its ship construction contracts was a liability "
        f"of ${liability} million. During {c.year}, {subject} "
        f"maintained an average of approximately ${average} "
        f"million of these foreign currency contracts."
    )
    scenario = {
        "family": "fx_ccirs_combination",
        "mined": "T19",
        "average_notional": average,
        "forward_fair_value_liability": liability,
        "designated_members": ["fx_forward"],
        "undesignated_members": ["cross_currency_swap", "fx_collar"],
        "exposure": "fx_forecasted_capex",
    }
    return _specimen(c, text, scenario, instruments)
