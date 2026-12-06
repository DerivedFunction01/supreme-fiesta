"""Credit-class constructions mined from the fixture specimens
(step 6m-CR; census/mined-templates-cr.md, templates T1–T32).

The inherited CR inventory carried the instrument names — four
compositions out of the tagger's `cr_regex.py` — and none of the
constructions the fixtures attest around them. This module is
the construction layer, one specimen builder per mined family,
each with its truth in generator state:

- the credit-event enumeration as a construction: the defined
  events are state (scenario `credit_events`), drawn by era from
  the era's attested set, and the prose lists exactly the set
  the state carries (T1, T16, T25);
- the CDS mechanics paragraph: premium leg and the payout
  formula — payment equals notional less the value of the
  referenced obligation; both amounts and the computed payout
  are state (T25);
- basket and index forms distinguished in one book: single-name,
  first-to-default, and index CDS as separate compositions with
  separate state rows (T19). Index specimens ride the attested
  "credit derivative index CDS" form; a branded index (CDX) as
  a held position is not attested and is not generated;
- the seller-of-protection tabular split: purchased and sold
  rows with the maximum potential amount of future payments on
  the sold book, the bought side allowed to stand at zero (T18,
  T28). The split is a family here rather than a tables.py kind
  because its rows are protection directions, and direction is
  not an InstrumentState fact — the table state is carried in
  the scenario, proved against the instrument rows;
- insured credit derivatives: the financial-guaranty seller
  form, maximum payments stated as notional plus debt service
  (T27, offsetting era only, as attested);
- swap participations: credit protection bought and sold as
  participations on interest rate swaps — an IR host position
  and CR protection legs sharing one link, the mirror image of
  the creditdq context form: this one grounds CR (T20);
- credit-contingent features (R-B15): the positive form classes
  the contingent payout by its underlying risk; the negated
  form ("without credit event triggers") states the absence and
  carries no position (T14);
- related-party co-occurrence: a cross-class conjunction scoped
  to affiliates with one combined balance pair (T8);
- total return swaps classed by underlying: the class is a
  function of the underlying, proved in both directions — an
  equity-underlying TRS is an EQ position and no CR position; a
  credit- or ABS-underlying TRS is CR (T12, T15, T30);
- issued credit-linked notes: the issuer-side construction with
  contingent payment reduction and the period's negative-event
  attestation (T3);
- name-specific protection over a quantified book (T4) and the
  spread-direction sensitivity pairing (T26);
- credit-specific standards prose: FSP FAS 133-1 seller
  disclosure (T9) and the ASU 2010-11 embedded-credit scope form
  (T23), each era-bound to its attestation, carrying no position.

The false friends (loan-agreement "Credit Event", T6/T7; the
impairment and CECL "credit event" senses, T13/T32) and the
creditdq context family (T21) are non-user forms owned by the
falsepos build (step 6j); they are not duplicated here.
"""

from __future__ import annotations

import json

from derivative_user.apps.generator2.contracts import (
    Era,
    InstrumentClassification,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
    is_position_instrument,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import _Composer
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))

CR = RiskClass.CR

# Composition keys homed here, deliberately outside the shared
# composition inventory (the embedded.py precedent): the
# composer's per-class draw pool is that inventory, and either
# record drawn as an ordinary holding would lose the
# construction that gives it its truth.
PARTICIPATION_KEY = "swap_participation_protection"
CONTINGENT_KEY = "credit_contingent_feature"

# The total return swap classing (T12/T15/T30): the class is a
# function of the underlying, never of the instrument name.
TRS_CLASS_BY_UNDERLYING = {
    "credit": RiskClass.CR,
    "abs": RiskClass.CR,
    "equity": RiskClass.EQ,
}
TRS_KEY_BY_UNDERLYING = {
    "credit": "total_return_swap",
    "abs": "total_return_swap",
    "equity": "equity_total_return_swap",
}


def trs_class(underlying: str) -> RiskClass:
    """The class a total return swap on `underlying` grounds."""
    try:
        return TRS_CLASS_BY_UNDERLYING[underlying]
    except KeyError:
        raise ValueError(
            f"no classing for total return swap underlying {underlying!r}; "
            f"carried underlyings are {sorted(TRS_CLASS_BY_UNDERLYING)}"
        ) from None


def credit_events_for(era: Era) -> tuple[str, ...]:
    """The credit-event set an era's definition prose carries.

    The attested sets differ by era: the pre-2001 definition
    names three events (T1); the FAS 161 canonical paragraph
    names the full set (T16); the offsetting-era mechanics
    paragraph defines the term by a two-member short form (T25).
    The fas133 era attests no definition paragraph, so it takes
    the conservative pre-2001 set.
    """
    if era is Era.FAS161:
        return tuple(_SLOTS["credit_events"])
    if era is Era.OFFSETTING_ASU:
        return tuple(_SLOTS["credit_events_short"])
    return tuple(_SLOTS["credit_events_pre2001"])


def _join(items) -> str:
    items = list(items)
    if len(items) <= 2:
        return " and ".join(items)
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def _finish(seed, era, text, instruments, scenario) -> Specimen:
    counts = {c: 0 for c in RiskClass}
    for inst in instruments:
        if is_position_instrument(inst):
            counts[inst.risk_class] += 1
    scenario = {
        **scenario,
        "positions": {
            inst.risk_class.value: inst.position.value for inst in instruments
        },
    }
    state = StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=instruments,
        exposure_counts=counts,
        exposure_map={c: counts[c] > 0 for c in RiskClass},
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
    return Specimen(text=text, state=state)


def _composer(seed: int, era: Era, positions: dict) -> _Composer:
    return _Composer(SpecimenRequest(seed=seed, era=era, positions=positions))


def _cds() -> InstrumentState:
    return InstrumentState(
        risk_class=CR, composition="credit_default_swap", position=PositionKind.HELD
    )


def definition_specimen(seed: int, era: Era, *, direction: str) -> Specimen:
    """The bought/sold protection definition paragraph (T16, T1).

    Both sides are named by role (seller/guarantor, buyer/
    beneficiary), the premium leg is stated, and the credit
    events are enumerated — the state carries the exact event
    set the prose lists, drawn by era.
    """
    if direction not in ("bought", "sold"):
        raise ValueError(f"direction must be bought or sold, not {direction!r}")
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    events = credit_events_for(era)
    notional = c.rng.randint(25, 900)
    text = (
        f"A credit derivative is a contract between a seller (guarantor) and "
        f"a buyer (beneficiary) of protection against the risk of a credit "
        f"event occurring on a set of debt obligations issued by a specified "
        f"reference entity. The beneficiary pays a periodic premium, "
        f"typically quarterly, over the life of the contract. If a credit "
        f"event occurs, the guarantor is required to make payment to the "
        f"beneficiary based on the terms of the contract. Credit events "
        f"include {_join(events)}. As of {c.date}, {subject} had "
        f"{'purchased' if direction == 'bought' else 'sold'} credit "
        f"protection under credit default swaps with a notional amount of "
        f"${notional} million."
    )
    if era is Era.FAS161:
        text += (
            " In certain transactions referenced to a portfolio of "
            "referenced entities, deductibles and caps may limit the "
            "guarantor's obligations."
        )
    return _finish(
        seed,
        era,
        text,
        (_cds(),),
        {
            "family": "cr_definition",
            "direction": direction,
            "credit_events": list(events),
            "notional_millions": notional,
        },
    )


def mechanics_specimen(seed: int, era: Era) -> Specimen:
    """The CDS mechanics paragraph with the payout formula (T25):
    the payment on a credit event equals the notional value less
    the value of the referenced obligation; both amounts and the
    computed payout stand in state."""
    if era not in (Era.FAS161, Era.OFFSETTING_ASU):
        raise ValueError(
            "the CDS mechanics paragraph is attested in the fas161 "
            "and offsetting eras only"
        )
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    notional = c.rng.randint(50, 800)
    reference_value = c.rng.randint(5, notional - 5)
    payout = notional - reference_value
    events = credit_events_for(era)
    text = (
        f"Credit default swaps involve a transfer of credit risk of one or "
        f"many referenced entities from one party to another in exchange "
        f"for periodic payments. The party that purchases credit protection "
        f"makes periodic payments based on an agreed upon rate and notional "
        f"amount. The party that assumes credit risk will typically only "
        f"make a payment if there is a credit event as defined in the "
        f"contract, and such payment will be typically equal to the "
        f"notional value of the swap contract less the value of the "
        f"referenced security issuer's debt obligation. A credit event is "
        f"generally defined as {_join(events)}. As of {c.date}, {subject} "
        f"carried credit default swaps with a notional amount of "
        f"${notional} million; on a credit event affecting the referenced "
        f"obligation, valued at ${reference_value} million, the payment "
        f"would be ${payout} million."
    )
    return _finish(
        seed,
        era,
        text,
        (_cds(),),
        {
            "family": "cr_mechanics",
            "credit_events": list(events),
            "notional_millions": notional,
            "reference_value_millions": reference_value,
            "payout_millions": payout,
        },
    )


def basket_specimen(seed: int, era: Era) -> Specimen:
    """Single-name, first-to-default, and index CDS in one book
    (T19): three compositions, three state rows, the valuation
    passage assigning gains and losses by sub-form."""
    if era not in (Era.FAS161, Era.OFFSETTING_ASU):
        raise ValueError(
            "the basket/index distinction is attested in the fas161 "
            "and offsetting eras only"
        )
    c = _composer(seed, era, {CR: PositionKind.HELD})
    text = (
        f"The gains are primarily on single name credit default swaps. "
        f"The losses are primarily on first-to-default credit default "
        f"swaps and credit derivative index credit default swaps. The "
        f"changes in valuation would only be converted to cash upon "
        f"disposition of the positions or if the credit event specified "
        f"in the contract occurs. As of {c.date}, {c.subj()} carried all "
        f"three forms in its credit book."
    )
    instruments = tuple(
        InstrumentState(risk_class=CR, composition=key, position=PositionKind.HELD)
        for key in ("credit_default_swap", "first_to_default_cds", "credit_index_cds")
    )
    return _finish(
        seed,
        era,
        text,
        instruments,
        {
            "family": "cr_basket",
            "sub_forms": ["single_name", "first_to_default", "index"],
        },
    )


def protection_table_specimen(
    seed: int, era: Era, *, purchased_zero: bool = False
) -> Specimen:
    """The seller-of-protection tabular split (T18, T28).

    Purchased and sold rows with notional and fair value, and the
    maximum potential amount of future payments stated on the
    sold book. With `purchased_zero`, the bought side stands at
    zero and carries no instrument — the asymmetry is the
    attested fact (T28).
    """
    if era not in (Era.FAS161, Era.OFFSETTING_ASU):
        raise ValueError(
            "the purchased/sold protection split is a FAS 161 disclosure "
            "form, attested in the fas161 and offsetting eras only"
        )
    c = _composer(seed, era, {CR: PositionKind.HELD})
    sold_notional = c.rng.randint(100, 950)
    sold_fv = c.rng.randint(1, 60)
    bought_notional = 0 if purchased_zero else c.rng.randint(10, 400)
    bought_fv = 0 if purchased_zero else c.rng.randint(0, 40)
    lines = [
        f"Credit derivatives were comprised of the following at {c.date} "
        "(in millions):",
        "Credit derivatives | Notional amount | Fair value",
        f"Purchased protection | ${bought_notional} | ${bought_fv}",
        f"Sold protection | ${sold_notional} | ${sold_fv}",
        f"The maximum potential amount of future payments is the notional "
        f"amount of credit derivatives in which {c.subj()} sold protection, "
        f"${sold_notional} million.",
    ]
    instruments = [_cds()]
    directions = [{"direction": "sold", "notional_millions": sold_notional}]
    if not purchased_zero:
        instruments.append(_cds())
        directions.append({"direction": "bought", "notional_millions": bought_notional})
    return _finish(
        seed,
        era,
        "\n".join(lines),
        tuple(instruments),
        {
            "family": "cr_protection_table",
            "protection_table": {
                "rows": [
                    {
                        "label": "purchased protection",
                        "notional_millions": bought_notional,
                        "fair_value_millions": bought_fv,
                    },
                    {
                        "label": "sold protection",
                        "notional_millions": sold_notional,
                        "fair_value_millions": sold_fv,
                    },
                ],
                "maximum_potential_payments_millions": sold_notional,
            },
            "directions": directions,
        },
    )


def insured_cds_specimen(seed: int, era: Era) -> Specimen:
    """The insured (financial guaranty) CDS form (T27): the seller
    is an insurer; the maximum potential amount of future
    payments is the notional plus debt service — the state's
    arithmetic, stated in the prose."""
    if era is not Era.OFFSETTING_ASU:
        raise ValueError("the insured CDS form is attested in the offsetting era only")
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    notional = c.rng.randint(200, 990)
    debt_service = c.rng.randint(10, 200)
    maximum = notional + debt_service
    text = (
        f"The maximum potential amount of future payments (undiscounted) "
        f"on {c.possessive(subject)} credit default swap contracts is "
        f"estimated as the notional value plus any additional debt service "
        f"costs, such as interest or other amounts owing on the contracts. "
        f"The maximum amount of future payments that {subject} may be "
        f"required to make under these guarantees as of {c.date} is "
        f"${maximum} million, on contracts with a notional value of "
        f"${notional} million and debt service of ${debt_service} million. "
        f"{subject} assigns internal credit ratings to the underlying "
        f"collateral supporting the insured contracts, and the insured "
        f"derivatives are recorded at fair value within derivative "
        f"liabilities."
    )
    instrument = InstrumentState(
        risk_class=CR,
        composition="insured_credit_default_swap",
        position=PositionKind.HELD,
    )
    return _finish(
        seed,
        era,
        text,
        (instrument,),
        {
            "family": "cr_insured",
            "notional_millions": notional,
            "debt_service_millions": debt_service,
            "maximum_potential_payments_millions": maximum,
        },
    )


def participation_specimen(seed: int, era: Era) -> Specimen:
    """Credit protection through swap participations (T20): the
    host is an interest rate swap position; the credit legs are
    participations on it, bought and sold, sharing one link. The
    state proves both the IR host position and the CR protection
    the participations ground."""
    if era not in (Era.FAS161, Era.OFFSETTING_ASU):
        raise ValueError(
            "the swap participation form is attested in the fas161 "
            "and offsetting eras only"
        )
    c = _composer(seed, era, {RiskClass.IR: PositionKind.HELD, CR: PositionKind.HELD})
    subject = c.subj()
    start = c.year - c.rng.randint(1, 4)
    end = c.year + c.rng.randint(2, 9)
    text = (
        f"{subject} has both bought and sold credit protection in the "
        f"form of participations on interest rate swaps (swap "
        f"participations). These swap participations, which meet the "
        f"definition of credit derivatives, were entered into in the "
        f"ordinary course of business to serve the credit needs of "
        f"customers. Credit derivatives whereby {subject} has purchased "
        f"credit protection entitle {subject} to receive a payment from "
        f"the counterparty when the customer fails to make payment on any "
        f"amounts due upon early termination of the swap transaction, "
        f"and have maturities between {start} and {end}. Credit "
        f"derivatives whereby {subject} has sold protection carry the "
        f"corresponding obligation over the same maturities."
    )
    host = InstrumentState(
        risk_class=RiskClass.IR,
        composition="interest_rate_swap",
        position=PositionKind.HELD,
        link_id="swap_participation",
    )
    legs = tuple(
        InstrumentState(
            risk_class=CR,
            composition=PARTICIPATION_KEY,
            position=PositionKind.HELD,
            link_id="swap_participation",
        )
        for _ in range(2)
    )
    return _finish(
        seed,
        era,
        text,
        (host,) + legs,
        {
            "family": "cr_participation",
            "host_class": "IR",
            "directions": ["bought", "sold"],
        },
    )


def contingent_specimen(seed: int, era: Era, *, negated: bool) -> Specimen:
    """Credit-contingent features, positive and negated (T14).

    Positive (R-B15): the contingent payout classes by its
    underlying risk — the feature state carries the credit
    underlying and a CR position. Negated: the practice statement
    whose content is the absence of credit event triggers in the
    filer's own contracts; it carries no instrument and proves
    no position.
    """
    if negated:
        if era is Era.PRE2001:
            raise ValueError(
                "the negated credit-contingent form is attested from "
                "the fas133 era onward"
            )
        c = _composer(seed, era, {CR: PositionKind.NONUSE})
        subject = c.subj()
        text = (
            f"{subject} writes contracts with predictable maturity "
            f"structures and without credit event triggers, cross default "
            f"acceleration clauses or premature surrender or redemption "
            f"provisions."
        )
        return _finish(
            seed,
            era,
            text,
            (),
            {"family": "cr_contingent_negated", "credit_event_triggers": False},
        )
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    text = (
        f"Certain of {c.possessive(subject)} contracts provide for a "
        f"contingent payment upon the occurrence of a credit event with "
        f"respect to a referenced entity. The payment is determined by "
        f"the credit risk of the referenced entity, and the feature is "
        f"accounted for as a credit derivative."
    )
    instrument = InstrumentState(
        risk_class=CR,
        composition=CONTINGENT_KEY,
        position=PositionKind.HELD,
        embedded=True,
        bifurcated=True,
    )
    return _finish(
        seed,
        era,
        text,
        (instrument,),
        {
            "family": "cr_contingent",
            "underlying_risk": "credit",
            "credit_event_triggers": True,
        },
    )


def related_party_specimen(seed: int, era: Era) -> Specimen:
    """Related-party derivative transactions including CDS (T8):
    a cross-class conjunction scoped to affiliated companies,
    with one combined asset/liability pair; the affiliate scope
    is the construction, and it stands in state."""
    positions = {
        RiskClass.IR: PositionKind.HELD,
        RiskClass.FX: PositionKind.HELD,
        CR: PositionKind.HELD,
    }
    c = _composer(seed, era, positions)
    subject = c.subj()
    assets = c.rng.randint(10, 400)
    liabilities = c.rng.randint(10, 400)
    text = (
        f"{subject} entered into certain derivative "
        f"transactions with affiliated companies consisting primarily of "
        f"interest rate swaps, foreign exchange contracts and credit "
        f"default swaps. The total amounts of assets and liabilities "
        f"related to these transactions at {c.date} were ${assets} "
        f"million and ${liabilities} million, respectively."
    )
    instruments = (
        InstrumentState(
            risk_class=RiskClass.IR,
            composition="interest_rate_swap",
            position=PositionKind.HELD,
            link_id="related_party",
        ),
        InstrumentState(
            risk_class=RiskClass.FX,
            composition="fx_forward",
            position=PositionKind.HELD,
            link_id="related_party",
        ),
        InstrumentState(
            risk_class=CR,
            composition="credit_default_swap",
            position=PositionKind.HELD,
            link_id="related_party",
        ),
    )
    return _finish(
        seed,
        era,
        text,
        instruments,
        {
            "family": "cr_related_party",
            "related_party": True,
            "combined_assets_millions": assets,
            "combined_liabilities_millions": liabilities,
        },
    )


def trs_specimen(seed: int, era: Era, *, underlying: str) -> Specimen:
    """A total return swap classed by its underlying (T12/T15/T30):
    the composition key and the class both follow the underlying;
    the state carries the underlying so the classing is proved,
    not inferred from prose."""
    cls = trs_class(underlying)
    c = _composer(seed, era, {cls: PositionKind.HELD})
    subject = c.subj()
    if underlying == "equity":
        text = (
            f"{subject} utilizes total return swaps to offset changes in "
            f"liabilities related to the equity market risks of certain "
            f"deferred compensation arrangements. Gains or losses from "
            f"changes in the fair value of these total return swaps are "
            f"generally offset by the losses or gains on the related "
            f"liabilities."
        )
    elif underlying == "abs":
        text = (
            f"{subject} supplies financial products that provide various "
            f"types of credit protection to clients. These products "
            f"include total return swaps referencing asset backed "
            f"securities, under which {subject} assumes the credit risk "
            f"of the referenced securities."
        )
    else:
        text = (
            f"{subject} entered into total return swaps referencing a "
            f"portfolio of corporate loans and bonds, under which "
            f"{subject} receives the total return of the referenced "
            f"credit assets and pays a fixed rate."
        )
    instrument = InstrumentState(
        risk_class=cls,
        composition=TRS_KEY_BY_UNDERLYING[underlying],
        position=PositionKind.HELD,
    )
    return _finish(
        seed,
        era,
        text,
        (instrument,),
        {
            "family": "cr_trs_by_underlying",
            "underlying": underlying,
            "classed_as": cls.value,
        },
    )


def cln_specimen(seed: int, era: Era) -> Specimen:
    """Issued credit-linked notes, issuer side (T3): the filer
    issues the note; its payment obligations reduce or are
    eliminated on a payment default or bankruptcy of the hedged
    third-party credit. The state carries the issued side and
    the period's negative-event attestation: no obligations were
    reduced."""
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    start = c.year - c.rng.randint(2, 6)
    end = c.year + c.rng.randint(3, 10)
    carrying = c.rng.randint(20, 600)
    text = (
        f"{subject} has issued various credit linked notes maturing from "
        f"{start} through {end}, issued to hedge certain credit risks in "
        f"its portfolio of securities. The payment obligations under "
        f"these notes would be reduced or eliminated upon the occurrence "
        f"of a payment default or a bankruptcy event with respect to "
        f"certain third party credit that is being hedged. At {c.date}, "
        f"these notes had a carrying value of ${carrying} million. No "
        f"obligations under these notes were reduced or eliminated "
        f"during {c.year}."
    )
    instrument = InstrumentState(
        risk_class=CR,
        composition="credit_linked_note",
        position=PositionKind.HELD,
        side=InstrumentSide.ISSUED,
        classification=InstrumentClassification.LIABILITY,
    )
    return _finish(
        seed,
        era,
        text,
        (instrument,),
        {
            "family": "cr_issued_cln",
            "issuer_side": True,
            "contingent_reduction_events": ["payment default", "bankruptcy"],
            "obligations_reduced": False,
        },
    )


def name_specific_specimen(seed: int, era: Era) -> Specimen:
    """Name-specific CDS over a quantified credit book (T4)."""
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    book = c.rng.randint(500, 5000)
    text = (
        f"Since {c.year - 1}, {subject} significantly reduced credit "
        f"risk on approximately ${book} million of traditional credit "
        f"product exposures through the use of securitizations and "
        f"name-specific credit default swaps. The distribution of the "
        f"credit book by counterparty credit rating is presented after "
        f"the impact of purchased credit protection."
    )
    return _finish(
        seed,
        era,
        text,
        (_cds(),),
        {
            "family": "cr_name_specific",
            "name_specific": True,
            "direction": "bought",
            "book_millions": book,
        },
    )


def sensitivity_specimen(seed: int, era: Era) -> Specimen:
    """The spread-direction sensitivity pairing (T26): the book
    loses in both directions, on opposite legs — widening spreads
    hit the assumed (sold) book, tightening spreads hit the
    purchased book. Both legs stand in state with their
    directions."""
    if era not in (Era.FAS161, Era.OFFSETTING_ASU):
        raise ValueError(
            "the spread-direction pairing is attested in the fas161 "
            "and offsetting eras only"
        )
    c = _composer(seed, era, {CR: PositionKind.HELD})
    subject = c.subj()
    text = (
        f"When credit spreads widen, {subject} incurs losses associated "
        f"with the credit derivatives where {subject} assumes exposure. "
        f"When credit spreads tighten, {subject} incurs losses "
        f"associated with the derivatives where {subject} has purchased "
        f"credit protection."
    )
    return _finish(
        seed,
        era,
        text,
        (_cds(), _cds()),
        {
            "family": "cr_sensitivity_pairing",
            "directions": ["sold", "bought"],
            "widening_loses_on": "sold",
            "tightening_loses_on": "bought",
        },
    )


def standards_specimen(seed: int, era: Era, *, form: str) -> Specimen:
    """Credit-specific standards prose (T9, T23): context forms,
    each era-bound to its attestation and carrying no instrument
    and no position."""
    if form == "fsp133_1":
        if era is not Era.FAS133:
            raise ValueError(
                "the FSP FAS 133-1 seller-disclosure prose is attested "
                "in the fas133 era only"
            )
        c = _composer(seed, era, {CR: PositionKind.NONUSE})
        subject = c.subj()
        text = (
            f"In September {c.year}, the FASB issued FSP No. FAS 133-1 "
            f"and FIN 45-4, Disclosures about Credit Derivatives and "
            f"Certain Guarantees, intended to improve disclosures about "
            f"credit derivatives by requiring more information about the "
            f"potential adverse effects of changes in credit risk on the "
            f"financial position, financial performance, and cash flows "
            f"of the sellers of credit derivatives. This statement will "
            f"not have an impact on {c.possessive(subject)} financial "
            f"statements."
        )
    elif form == "asu2010_11":
        if era is not Era.FAS161:
            raise ValueError(
                "the ASU 2010-11 embedded-credit scope prose is attested "
                "in the fas161 era only"
            )
        c = _composer(seed, era, {CR: PositionKind.NONUSE})
        text = (
            "In March 2010, the FASB issued Accounting Standards Update "
            "No. 2010-11, Derivatives and Hedging (Topic 815), Scope "
            "Exception Related to Embedded Credit Derivatives. The "
            "updated guidance eliminates the scope exception for "
            "bifurcation of embedded credit derivatives in interests in "
            "securitized financial assets, unless they are created solely "
            "by subordination of one financial instrument to another, and "
            "applies to synthetic collateralized debt obligations and "
            "other similar securitization structures."
        )
    else:
        raise ValueError(f"unknown credit standards form {form!r}")
    return _finish(seed, era, text, (), {"family": "cr_standards", "form": form})
