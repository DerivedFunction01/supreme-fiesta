"""Credit book-level and context constructions (step 6m-CR).

Split from `generator2.credit` by responsibility: credit.py
owns the construction substrate (the TRS classing rule, the
era credit-event sets, the specimen finish) and the CDS
protection constructions proper — definition, mechanics,
basket, the seller-of-protection table, insured CDS, swap
participations, and credit-contingent features. This module
owns the constructions defined by the wider book and its
context:

- related-party co-occurrence: a cross-class conjunction
  scoped to affiliates with one combined balance pair (T8);
- total return swaps classed by underlying, built on
  credit.py's classing rule and proved in both directions
  (T12, T15, T30);
- issued credit-linked notes: the issuer-side construction
  with contingent payment reduction (T3);
- name-specific protection over a quantified book (T4) and
  the spread-direction sensitivity pairing (T26);
- credit-specific standards prose: FSP FAS 133-1 seller
  disclosure (T9) and the ASU 2010-11 embedded-credit scope
  form (T23), each era-bound to its attestation, carrying no
  position.
"""

from __future__ import annotations

from generator2.contracts import (
    Era,
    InstrumentClassification,
    InstrumentSide,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
)
from generator2.credit import (
    CR,
    TRS_KEY_BY_UNDERLYING,
    _cds,
    _composer,
    _finish,
    trs_class,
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
