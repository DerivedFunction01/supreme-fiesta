"""The non-use and termination form families (step 6e, item E5).

Lane 11's priced non-use set (pricing/nonuse-pass1.md) and lane
10's priced termination set (pricing/term-pass1.md) differentiate
forms the union build carried as one: a single express non-use
form (NU-1) and a single exit frame. The forms are distinct
truths, and this module realizes each as its own specimen family
whose state record names the form and proves its truth:

- NU-0, looked-and-absent: no explicit form at all — the class's
  INACTIVE rests on the whole read alone. The specimen carries
  exposure-context prose with no derivative statement for the
  class, and its state names the absence as the form.
- NU-1, express non-use: the direct statement ("does not use /
  hold / engage in"), the family's one already-built form, here
  in its named place in the set.
- NU-2, none outstanding at the anchor: the statement prices as
  "no position at anchor" and nothing more — pass 1's ambiguity
  A1 is carried in the state (in-year use unstated), never
  smoothed into an INACTIVE claim, and A2's instrument scope is
  stated on the specimen.
- NU-3, NPNS election (R-B9): physical contracts the persona
  elects under the normal purchases and normal sales exception
  are non-usage; the election is a persona policy fact (step 6a's
  contracts field), and the specimen's state carries it.
- NU-4, potential-only compound (R-D4): contemplated entry
  beside an instrument menu, over a stated programme with
  specificity — permission and potential, no position. The
  potential is stated in the contemplated-entry form, never a
  bare modal (the rev2 modal-bare ban, Intent 7/22).
- NU-5, programme / permission / practice (R-B5, R-B8):
  programme language, regulator authorization, or present-tense
  stated practice, with no anchor position.
- NU-6, strategic alternative: the risk is managed by other
  stated means (fixed-rate issuance, same-currency invoicing,
  natural hedges) — always a compound leg in the register, here
  realized as the named form it compounds with.

The termination forms are exit-event legs, and the priced
combination is the unit that carries the EXITED spot: an in-year
transaction statement and a closure event at the same class
scope, with the none-at-anchor attestation as a separate state
component no single leg supplies (Intent 19). Each termination
specimen therefore carries its instrument in EXITED state and
states the none-at-anchor component separately in its scenario,
so a consumer pricing the combination reads the legs apart.

- closure: the S1-and-S2 conjunction form (in-year transaction +
  settled/terminated/matured/expired/cancelled/unwound).
- completion: completed/finalized only — the form that catches
  the ASR exits; priced for EQ (term.completion.eq).
- causation: the debt-payoff closure pair — the exit stated as
  causation in the debt note; priced for IR (term.causation.ir).
- s3: comparative disappearance in one document — a prior-period
  amount standing against a current none in comparative form.
  Its document-pair construction (the prior filing's document
  beside the current one) is `comparative_disappearance_pair`:
  two specimens with linked state, the prior carrying the held
  position and the current carrying its disappearance. The full
  document-set machinery (EX-13 delegation, docform branches)
  is lane 6f's build; the pair's linked-state form here is the
  non-use side of that seam, named as such.

The ZERO verdict binds throughout (Intent 19): no form here
treats a filer-stated zero as absence, and no specimen in this
module states a zero as its non-use evidence.
"""

from __future__ import annotations

import json
import random

from derivative_user.apps.generator2.contracts import (
    Era,
    FuturesStance,
    InstrumentState,
    PositionKind,
    RiskClass,
    Specimen,
    StateRecord,
    is_futures_composition,
)
from derivative_user.apps.generator2.cooccurrence import COMPOSITIONS
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.inventory import load_compositions
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))
_COMPOSITION_RECORDS = load_compositions()


def _prose_record(cls: RiskClass):
    """The inventory record whose phrases realize a class's prose.

    The state composition key comes from the co-occurrence
    layer's per-class map (the same key the arms carry); the
    prose record is resolved from the inventory by class, since
    the two inventories' keys are not one namespace.
    """
    for record in _COMPOSITION_RECORDS.values():
        if record.risk_class is cls:
            return record
    raise ValueError(f"no composition record carries class {cls.value}")


NONUSE_FORMS = ("NU-0", "NU-1", "NU-2", "NU-3", "NU-4", "NU-5", "NU-6")
TERMINATION_FORMS = ("closure", "completion", "causation", "s3")


def _class_terms(cls: RiskClass) -> dict:
    return _SLOTS["classes"][cls.value]


def _state(
    *,
    seed: int,
    era: Era,
    scenario: dict,
    instruments: tuple[InstrumentState, ...] = (),
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    for inst in instruments:
        if inst.position in (
            PositionKind.HELD,
            PositionKind.DESIGNATED,
            PositionKind.EXITED,
        ):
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
            "family": "nonuse_termination",
        },
    )


def _nonuse_text(form: str, cls: RiskClass, rng: random.Random, year: int) -> str:
    terms = _class_terms(cls)
    plural = terms["generic_plural"]
    date = f"December 31, {year}"
    if form == "NU-0":
        # No derivative statement for the class at all: exposure
        # context and operating prose only. The absence is the form.
        return rng.choice(
            [
                f"The Company is exposed to {terms['exposure']} in the "
                f"ordinary course of its operations. Management reviews "
                f"the exposure as part of its periodic assessment of "
                f"market conditions and reports its conclusions to the "
                f"board of directors.",
                f"Fluctuations in {terms['market_variable']} affect the "
                f"Company's results of operations. The Company's "
                f"exposure arises from its operating activities and is "
                f"monitored by the treasury function on an ongoing "
                f"basis.",
            ]
        )
    if form == "NU-1":
        return rng.choice(
            [
                f"The Company does not use {plural} and does not engage "
                f"in hedging activities with respect to its "
                f"{terms['exposure']}.",
                f"The Company does not hold, and during the year ended "
                f"{date} did not hold, any {plural}.",
            ]
        )
    if form == "NU-2":
        return rng.choice(
            [
                f"At {date}, the Company had no {plural} outstanding.",
                f"None of the Company's {plural} were outstanding at "
                f"{date}, and no amounts were payable or receivable "
                f"under any such contracts at that date.",
            ]
        )
    if form == "NU-3":
        return rng.choice(
            [
                "The Company's physical-delivery contracts for the "
                "purchase of natural gas qualify for the normal "
                "purchases and normal sales exception and are "
                "therefore not accounted for as derivative "
                "instruments.",
                "Contracts for the physical delivery of electricity "
                "under the Company's supply arrangements are exempt "
                "under the normal purchases and normal sales scope "
                "exception, as the contracts provide for physical "
                "settlement in quantities the Company expects to use.",
            ]
        )
    if form == "NU-4":
        return rng.choice(
            [
                f"Under its board-approved risk management programme, "
                f"the Company contemplates entering into {plural} "
                f"to manage its {terms['exposure']}. The "
                f"programme specifies the instruments permitted, the "
                f"maximum tenor, and the approval required for each "
                f"transaction.",
                f"The Company's treasury policy permits it to use "
                f"{plural} in specified circumstances, subject to "
                f"stated notional limits and counterparty criteria "
                f"set out in the policy.",
            ]
        )
    if form == "NU-5":
        return rng.choice(
            [
                f"The Company maintains a programme under which it is "
                f"authorized to enter into {plural} in connection "
                f"with its financing activities, as described in the "
                f"programme documents.",
                f"The Company is authorized by its regulator to "
                f"transact in {plural} on behalf of the funds it "
                f"administers, subject to the conditions of that "
                f"authorization.",
                f"It is the Company's practice to manage its "
                f"{terms['exposure']} through {plural} when market "
                f"conditions warrant, in accordance with its stated "
                f"practice.",
            ]
        )
    # NU-6: the risk managed by other stated means.
    return rng.choice(
        [
            f"The Company manages its {terms['exposure']} by issuing "
            f"fixed-rate debt and by matching the maturities of its "
            f"borrowings to those of its assets, rather than through "
            f"derivative instruments.",
            f"The Company manages its {terms['exposure']} by "
            f"invoicing in the currencies in which its costs are "
            f"incurred and by locating production in the markets it "
            f"serves, which provides a natural offset to the "
            f"exposure.",
        ]
    )


# The state truth each non-use form proves. NU-2's entry carries
# pass 1's ambiguity A1 in terms: the form prices at the anchor
# only, with in-year use unstated — it is not an INACTIVE proof.
_NONUSE_TRUTHS = {
    "NU-0": "looked_and_absent",
    "NU-1": "express_nonuse",
    "NU-2": "no_position_at_anchor",
    "NU-3": "npns_non_usage",
    "NU-4": "potential_only_no_position",
    "NU-5": "programme_without_use",
    "NU-6": "risk_managed_by_other_means",
}


def nonuse_specimen(
    form: str, seed: int, era: Era, risk_class: RiskClass, *, fiscal_year: int = 2024
) -> Specimen:
    """One non-use specimen of a named form (NU-0…NU-6).

    The state record names the form, the truth it proves, and —
    for the forms whose register reading is bounded — the bound:
    NU-2 states no position at the anchor with in-year use
    unstated (ambiguity A1) and instrument scope (A2); NU-3
    requires CP and carries the persona's NPNS election fact.
    """
    if form not in NONUSE_FORMS:
        raise ValueError(f"unknown non-use form {form!r}; the set is {NONUSE_FORMS}")
    if form == "NU-3" and risk_class is not RiskClass.CP:
        raise ValueError(
            "the NPNS election form is a physical-contract form, "
            "priced for CP (R-B9); other classes carry no election"
        )
    rng = random.Random(seed)
    text = _nonuse_text(form, risk_class, rng, fiscal_year)
    scenario = {
        "family": "nonuse",
        "nonuse_form": form,
        "truth": _NONUSE_TRUTHS[form],
        "positions": (
            {risk_class.value: PositionKind.NONUSE.value}
            if form in ("NU-1", "NU-3")
            else {}
        ),
    }
    if form == "NU-0":
        scenario["form_basis"] = "whole_read_absence"
    if form == "NU-2":
        scenario["in_year_use"] = "unstated"
        scenario["scope"] = "class"
    if form == "NU-3":
        scenario["npns_election"] = True
    if form == "NU-4":
        scenario["programme_specificity"] = True
    state = _state(seed=seed, era=era, scenario=scenario)
    return Specimen(text=text, state=state)


def _exited_instrument(cls: RiskClass, fiscal_year: int) -> InstrumentState:
    return InstrumentState(
        risk_class=cls,
        composition=COMPOSITIONS[cls],
        position=PositionKind.EXITED,
        entry_year=fiscal_year - 2,
        maturity_year=fiscal_year + 2,
    )


def termination_specimen(
    form: str, seed: int, era: Era, risk_class: RiskClass, *, fiscal_year: int = 2024
) -> Specimen:
    """One termination specimen of a named form.

    The specimen carries its instrument in EXITED state and the
    none-at-anchor attestation as a separate scenario component:
    the priced combination's verdict leg is that attestation, and
    no form leg supplies it (Intent 19, term-pass1). The forms
    are class-scoped as priced: completion is the EQ form,
    causation the IR form.
    """
    if form not in TERMINATION_FORMS:
        raise ValueError(
            f"unknown termination form {form!r}; the set is {TERMINATION_FORMS}"
        )
    if form == "completion" and risk_class is not RiskClass.EQ:
        raise ValueError(
            "the completion form is priced for EQ (term.completion.eq: "
            "the ASR exits); other classes carry no completion leg"
        )
    if form == "causation" and risk_class is not RiskClass.IR:
        raise ValueError(
            "the causation form is priced for IR (term.causation.ir: "
            "the debt-payoff closure pair)"
        )
    rng = random.Random(seed)
    record = _prose_record(risk_class)
    phrase = record.phrase()
    date = f"December 31, {fiscal_year}"
    if form == "closure":
        verb = rng.choice(["settled", "terminated", "unwound", "cancelled"])
        text = (
            f"During the year ended {date}, the Company entered into "
            f"transactions under its {phrase} positions and, in "
            f"{rng.choice(['the second quarter', 'the third quarter'])}, "
            f"{verb} the remaining {record.plural()} prior to their "
            f"scheduled maturity. No {record.plural()} were "
            f"outstanding at {date}."
        )
    elif form == "completion":
        verb = rng.choice(["completed", "finalized"])
        text = (
            f"During the year ended {date}, the Company {verb} its "
            f"accelerated share repurchase programme, under which it "
            f"received the final settlement of shares in "
            f"{rng.choice(['the first quarter', 'the second quarter'])} "
            f"of the year. No share repurchase forwards were "
            f"outstanding at {date}."
        )
    elif form == "causation":
        text = (
            f"During the year ended {date}, the Company paid down "
            f"its term loan in full, which cancelled the interest "
            f"rate swap that hedged the loan's interest payments. "
            f"No interest rate swaps were outstanding at {date}."
        )
    else:  # s3
        amount = rng.randint(40, 900)
        text = (
            f"At {date}, the Company had no {record.plural()} "
            f"outstanding. At December 31, {fiscal_year - 1}, the "
            f"aggregate notional amount of its {record.plural()} "
            f"was ${amount} million."
        )
    instrument = _exited_instrument(risk_class, fiscal_year)
    scenario = {
        "family": "termination",
        "term_form": form,
        "truth": "exited_with_event_leg",
        "positions": {risk_class.value: PositionKind.EXITED.value},
        # The verdict leg, stated as its own component: a read
        # attestation the form legs do not supply (term-pass1).
        "none_at_anchor_attested": True,
        "event_leg": form,
    }
    state = _state(seed=seed, era=era, scenario=scenario, instruments=(instrument,))
    return Specimen(text=text, state=state)


def comparative_disappearance_pair(
    seed: int, era: Era, risk_class: RiskClass, *, fiscal_year: int = 2024
) -> tuple[Specimen, Specimen]:
    """The comparative-disappearance construction as a document pair.

    The prior document carries the class's position as held; the
    current document carries no statement of the class at all —
    the disappearance is the evidence (term.s3's machine-shaped
    form, pass 3). The two states are linked by a pair id and
    each names its role, so the pair prices as one construction.
    The full document-set machinery is lane 6f's; this pair is
    the non-use side of that seam.
    """
    rng = random.Random(seed)
    record = _prose_record(risk_class)
    amount = rng.randint(40, 900)
    pair_id = f"cd-{seed}-{risk_class.value}"
    prior_instrument = InstrumentState(
        risk_class=risk_class,
        composition=COMPOSITIONS[risk_class],
        position=PositionKind.HELD,
        stance=(
            FuturesStance.LONG
            if is_futures_composition(COMPOSITIONS[risk_class])
            else None
        ),
        entry_year=fiscal_year - 2,
        maturity_year=fiscal_year + 2,
    )
    prior_text = (
        f"At December 31, {fiscal_year - 1}, the aggregate "
        f"notional amount of the Company's {record.plural()} was "
        f"${amount} million, and the instruments were outstanding "
        f"under its risk management programme."
    )
    prior = Specimen(
        text=prior_text,
        state=_state(
            seed=seed,
            era=era,
            scenario={
                "family": "comparative_disappearance",
                "pair_id": pair_id,
                "pair_role": "prior",
                "truth": "position_held_prior",
                "positions": {risk_class.value: PositionKind.HELD.value},
            },
            instruments=(prior_instrument,),
        ),
    )
    terms = _class_terms(risk_class)
    current_text = (
        f"The Company is exposed to {terms['exposure']} in the "
        f"ordinary course of its operations, which management "
        f"reviews as part of its periodic assessment of market "
        f"conditions. No derivative amounts are presented for the "
        f"year ended December 31, {fiscal_year}."
    )
    current = Specimen(
        text=current_text,
        state=_state(
            seed=seed,
            era=era,
            scenario={
                "family": "comparative_disappearance",
                "pair_id": pair_id,
                "pair_role": "current",
                "truth": "exited_by_disappearance",
                "positions": {},
                "none_at_anchor_attested": True,
            },
        ),
    )
    return prior, current
