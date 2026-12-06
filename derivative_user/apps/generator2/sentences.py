"""Sentence builders: the sentence home of the generation core.

Every sentence family the composer emits lives here as a plain
function whose first parameter is the composer (the `_Composer`
in `derivative_user.apps.generator2.generate`), whose services it uses — subject and
verb placement through the paradigm engine, instrument placement,
exposure phrases, class data, the seeded draw. The builders hold
no state of their own, so the dependency runs one way —
`generate` imports `sentences`, never the reverse.

Document frames, class frames, and the step-6a families (the
cross-currency swap configurations and the generic present-use
statement) all live here. Table realization lives in
`derivative_user.apps.generator2.tables`.
"""

from __future__ import annotations

import json

from derivative_user.apps.generator2.contracts import (
    ActionKind,
    CcirsForm,
    FuturesStance,
    PositionKind,
    RiskClass,
)
from derivative_user.apps.generator2.formats import amount_phrase
from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))


def _article(noun_phrase: str) -> str:
    return "an" if noun_phrase[0].lower() in "aeiou" else "a"


def _join(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def identity_sentence(c) -> str:
    persona = c.persona
    assert persona is not None
    template = c.rng.choice(
        [
            "{name} (the “Company”) operates in the {industry} sector.",
            "{name} (the “Company”) is a {industry} company.",
            "{name} (the “Company”) conducts its operations principally in {industry}.",
        ]
    )
    return template.format(name=persona.name, industry=persona.industry)


def standards_sentence(c) -> str:
    subject = c.subj()
    citation = c.rng.choice(_SLOTS["standards_by_era"][c.request.era.value])
    requires = c.engine.inflect("require", tense="present", subject_plural=False)
    recognized = c.engine.place("recognize", "past_participle")
    second = c.verb(c.rng.choice(["record", "report", "present"]), "present", subject)
    tail = c.rng.choice(_SLOTS["standards_tails"])
    return (
        f"{citation} {requires} that all derivative instruments be "
        f"{recognized} on the balance sheet at fair value, and "
        f"{subject} {second} changes in fair value in earnings {tail}."
    )


def policy_sentence(c) -> str:
    subject = c.subj()
    variant = c.rng.randrange(3)
    if variant == 0:
        body = c.rng.choice(
            [
                "the board of directors",
                "the audit committee",
                "senior management",
            ]
        )
        manages = c.verb("manage", "present", subject)
        return (
            f"{subject} {manages} its market risks under a risk "
            f"management policy approved by {body}, "
            f"{c.rng.choice(_SLOTS['interruption_clauses'])}."
        )
    if variant == 1:
        frequency = c.rng.choice(_SLOTS["frequencies"])
        monitors = c.verb("monitor", "present", subject)
        policy = c.rng.choice(
            ["treasury policy", "risk management policy", "derivatives policy"]
        )
        return (
            f"{c.opener()}{subject} {monitors} its derivative "
            f"activities under a {policy} that is reviewed "
            f"{frequency}."
        )
    limits = c.verb("limit", "present", subject)
    return (
        f"Under its board-approved risk management policy, "
        f"{subject} {limits} derivative use to the hedging of "
        f"identified exposures, {c.rng.choice(_SLOTS['interruption_clauses'])}."
    )


def counterparty_sentence(c) -> str:
    subject = c.subj()
    variant = c.rng.randrange(3)
    counterparty = c.rng.choice(_SLOTS["counterparties"])
    if variant == 0:
        enters = c.verb("enter", "present", subject)
        limits = c.verb("limit", "present", subject)
        share = c.rng.randint(5, 45)
        return (
            f"{subject} {enters} into derivative transactions only "
            f"with {counterparty} and {limits} its exposure to any "
            f"single counterparty under its credit policies; the "
            f"largest single counterparty represented {share}% of "
            f"total notional at {c.date}."
        )
    if variant == 1:
        offset = c.verb("offset", "infinitive", subject)
        event = c.rng.choice(
            [
                "in the event of default",
                "upon a termination event",
                "in the event of a counterparty default",
            ]
        )
        agreement = c.rng.choice(
            [
                "its master netting agreements",
                "the ISDA master agreements",
                "its ISDA master netting agreements",
            ]
        )
        tail = c.rng.choice(
            [
                "",
                "; collateral is exchanged under the related credit support annexes",
                "; the agreements provide for net settlement upon "
                "default by either party",
            ]
        )
        return (
            f"Under {agreement}, {subject} may "
            f"elect {offset} amounts owed to and from the same "
            f"counterparty {event}{tail}."
        )
    requires = c.verb("require", "present", subject, negated=True)
    return (
        f"{subject} {requires} its counterparties, which are "
        f"{counterparty}, to post collateral, and no collateral was "
        f"posted or held at {c.date}."
    )


def embedded_sentence(c) -> str:
    subject = c.subj()
    variant = c.rng.randrange(2)
    if variant == 0:
        assesses = c.verb("assess", "present", subject)
        recorded = c.engine.place("record", "past_participle")
        when = c.rng.choice(
            [
                "at inception",
                "at contract inception",
                "when the contracts are executed",
            ]
        )
        venue = c.rng.choice(
            ["earnings", "current earnings", "the statement of operations"]
        )
        return (
            f"{subject} {assesses} its contracts for embedded "
            f"derivatives {when}; embedded features that are "
            f"not clearly and closely related to their host "
            f"contracts are {recorded} separately at fair value, "
            f"with changes in fair value recognized in {venue}."
        )
    held_form = c.engine.place("hold", "past_participle")
    measured = c.engine.place("measure", "past_participle")
    hosts = c.rng.choice(_SLOTS["host_contracts"])
    return (
        f"Certain of {c.possessive(subject)} {hosts} contain "
        f"embedded derivative features; where bifurcation is "
        f"required, the embedded derivative is {held_form} "
        f"separately from the host contract and {measured} at "
        f"fair value on a recurring basis."
    )


# -- class frames -----------------------------------------------------


def _futures_stance_clause(c, cls: RiskClass) -> str:
    """The stance clause for a class's placed futures (R-B11): the
    filer's side as a party, read from placed state — the side, the
    contracts bought or sold, its own margin posted, its own gains
    and losses. No futures, no clause."""
    states = [i for i in c.instruments if i.risk_class is cls and i.stance is not None]
    if not states:
        return ""
    records = {r.key: r for r in c._placed.get(cls, [])}
    names = _join(
        sorted(
            {
                records[i.composition].plural()
                for i in states
                if i.composition in records
            }
        )
    )
    sides = {i.stance for i in states}
    bought = (
        "long and short positions, contracts bought and sold"
        if len(sides) > 1
        else (
            "long positions, contracts bought"
            if FuturesStance.LONG in sides
            else "short positions, contracts sold"
        )
    )
    margin = c.rng.randint(1, 90)
    return (
        f"At {c.date}, {c.subj()} held {bought} in {names} as a "
        f"party to the contracts; margin of {amount_phrase(margin)} "
        f"was posted on the positions, and gains and losses on "
        f"them were recognized in earnings."
    )


def position_sentence(c, cls: RiskClass, kind: PositionKind) -> str:
    data = c.class_data(cls)
    placed = c.place_instruments(cls, kind)
    subject = c.subj()
    purpose = c.rng.choice(data["purposes"])
    variant = c.rng.randrange(3)
    if variant == 0:
        plurals = _join([c.plural() for c in placed])
        verb = c.verb("enter", "present", subject)
        text = (
            f"{c.opener()}{subject} {verb} into {plurals} "
            f"{purpose}, {c.rng.choice(_SLOTS['interruption_clauses'])}."
        )
    elif variant == 1:
        phrases = _join([f"{_article(c.phrase())} {c.phrase()}" for c in placed])
        verb = c.verb("hold", "present", subject)
        managed = c.engine.place("manage", "base")
        text = (
            f"{c.opener()}{subject} {verb} {phrases} to "
            f"{managed} its exposure to {data['exposure']}."
        )
    else:
        displays = _join([c.plural() for c in placed])
        used = c.engine.place("use", "past_participle")
        hedged = c.exposure_phrase(cls, kind)
        text = (
            f"{c.opener()}{displays.capitalize()} are {used} by "
            f"{subject} in connection with {hedged}."
        )
    clause = _futures_stance_clause(c, cls)
    return f"{text} {clause}" if clause else text


def initiate_sentence(c, cls: RiskClass, kind: PositionKind) -> str:
    data = c.class_data(cls)
    placed = c.place_instruments(cls, kind)
    subject = c.subj()
    entered = c.verb("enter", "past", subject, role="position")
    purpose = c.rng.choice(data["purposes"])
    if c.rng.randrange(2) == 0:
        record = placed[0]
        counterparty = c.rng.choice(_SLOTS["counterparties"])
        text = (
            f"During the year ended {c.date}, {subject} {entered} "
            f"into {_article(record.phrase())} {record.phrase()} "
            f"agreement with {counterparty} {purpose}."
        )
    else:
        plurals = _join([c.plural() for c in placed])
        text = (
            f"During the year ended {c.date}, {subject} {entered} "
            f"into {plurals} {purpose}, in response to "
            f"{c.rng.choice(_SLOTS['interruption_clauses'])}."
        )
    clause = _futures_stance_clause(c, cls)
    return f"{text} {clause}" if clause else text


def change_sentence(c, cls: RiskClass, action: ActionKind) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    lexeme = "increase" if action is ActionKind.INCREASE else "decrease"
    changed = c.verb(lexeme, "past", subject)
    low = c.rng.randint(5, 400)
    high = low + c.rng.randint(5, 400)
    first, second = (low, high) if lexeme == "increase" else (high, low)
    return (
        f"During the year ended {c.date}, {subject} {changed} "
        f"the aggregate notional amount of its "
        f"{data['generic_plural']} from {amount_phrase(first)} to "
        f"{amount_phrase(second)}."
    )


def notional_sentence(c, cls: RiskClass) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    placed = c._placed.get(cls, [])
    unit_records = [c for c in placed if c.units]
    # The aggregate sums placed state notionals (Intent 13).
    stated = [
        inst.notional_amount
        for inst in c.instruments
        if inst.risk_class is cls and inst.notional_amount is not None
    ]
    total = sum(stated) if stated else c.rng.randint(5, 950)
    variant = c.rng.randrange(3 if unit_records else 2)
    if variant == 0:
        return (
            f"At {c.date}, the aggregate notional amount of "
            f"{c.possessive(subject)} {data['generic_plural']} was "
            f"{amount_phrase(total)}, with a weighted-average "
            f"remaining term of {c.rng.randint(1, 12)} years."
        )
    if variant == 1:
        asset = c.rng.randint(1, 120)
        liability = c.rng.randint(1, 120)
        return (
            f"The fair value of {c.possessive(subject)} "
            f"{data['generic_plural']} was an asset of "
            f"{amount_phrase(asset)} and a liability of "
            f"{amount_phrase(liability)} at {c.date}, against an "
            f"aggregate notional amount of {amount_phrase(total)}."
        )
    record = unit_records[0]
    unit = record.check_unit(c.rng.choice(record.units))
    quantity = c.rng.randint(1, 900)
    return (
        f"At {c.date}, {c.possessive(subject)} "
        f"{record.plural()} covered {quantity:,} {unit} of "
        f"{record.commodity} for delivery through "
        f"{c.rng.randint(c.year + 1, c.year + 6)}."
    )


def purpose_sentence(c, cls: RiskClass) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    use = c.verb("use", "present", subject)
    purpose = c.rng.choice(data["purposes"])
    clause = c.rng.choice(_SLOTS["interruption_clauses"])
    include_no_trading = (
        c.persona is None or c.persona.trading_stance == "stated_no_trading"
    )
    if include_no_trading:
        hold = c.verb("hold", "present", subject, negated=True)
        return (
            f"{subject} {use} these instruments {purpose}, {clause}; "
            f"{subject} {hold} derivative instruments for trading or "
            f"speculative purposes."
        )
    return f"{subject} {use} these instruments {purpose}, {clause}."


def designation_sentence(c, cls: RiskClass) -> str:
    placed = c.place_instruments(cls, PositionKind.DESIGNATED)
    record = placed[0]
    subject = c.subj()
    hedge_type = c.rng.choice(["cash flow", "fair value", "net investment"])
    designated = c.verb("designate", "past", subject)
    documented = c.verb("document", "past", subject)
    hedged = c.exposure_phrase(cls, PositionKind.DESIGNATED)
    text = (
        f"At the inception of the hedging relationship, {subject} "
        f"{designated} {_article(record.phrase())} {record.phrase()} "
        f"as a {hedge_type} hedge of {hedged} and formally "
        f"{documented} the hedging relationship, the hedged item, and "
        f"the method of assessing effectiveness."
    )
    clause = _futures_stance_clause(c, cls)
    return f"{text} {clause}" if clause else text


def effectiveness_sentence(c, cls: RiskClass) -> str:
    subject = c.subj()
    assess = c.verb("assess", "present", subject)
    record = c.verb("record", "present", subject)
    frequency = c.rng.choice(_SLOTS["frequencies"])
    method = c.rng.choice(_SLOTS["effectiveness_methods"])
    return (
        f"{subject} {assess} the effectiveness of its hedging "
        f"relationships {frequency} using {method} and {record} any "
        f"resulting ineffectiveness in current earnings."
    )


def exit_sentence(c, cls: RiskClass) -> str:
    placed = c.place_instruments(cls, PositionKind.EXITED)
    record = placed[0]
    subject = c.subj()
    state = next(i for i in c.instruments if i.composition == record.key)
    if state.dedesignated:
        dedesignated = c.verb("dedesignate", "past", subject)
        reason = c.rng.choice(_SLOTS["termination_reasons"])
        return (
            f"During the year ended {c.date}, {subject} "
            f"{dedesignated} {_article(record.phrase())} "
            f"{record.phrase()} after {reason}, and hedge accounting "
            f"was discontinued prospectively from that date."
        )
    terminated = c.verb("terminate", "past", subject)
    recognized = c.verb("recognize", "past", subject)
    outcome = c.rng.choice(["gain", "loss"])
    amount = c.rng.randint(1, 60)
    return (
        f"During the year ended {c.date}, {subject} {terminated} "
        f"{_article(record.phrase())} {record.phrase()} prior to "
        f"its scheduled maturity and {recognized} a pre-tax {outcome} "
        f"of ${amount} million in earnings."
    )


def dedesignate_sentence(c, cls: RiskClass) -> str:
    placed = c.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = c.subj()
    reason = c.rng.choice(_SLOTS["termination_reasons"])
    variant = c.rng.randrange(3)
    if variant == 1:
        # Lane 14's event forms (M18): removed designation.
        removed = c.verb("remove", "past", subject)
        return (
            f"During the year ended {c.date}, {subject} {removed} "
            f"the designation of {_article(record.phrase())} "
            f"{record.phrase()} as a hedging instrument after "
            f"{reason}; the instrument remains outstanding."
        )
    if variant == 2:
        # The hyphenated form is attested era vocabulary (fas133 register).
        return (
            f"During the year ended {c.date}, {subject} "
            f"de-designated {_article(record.phrase())} "
            f"{record.phrase()} after {reason} and discontinued "
            f"hedge accounting prospectively for the related "
            f"hedged item."
        )
    dedesignated = c.verb("dedesignate", "past", subject)
    return (
        f"During the year ended {c.date}, {subject} "
        f"{dedesignated} {_article(record.phrase())} "
        f"{record.phrase()} after {reason}; the instrument remains "
        f"outstanding and is carried at fair value through earnings."
    )


def discontinue_sentence(c, cls: RiskClass) -> str:
    placed = c.place_instruments(cls, PositionKind.HELD)
    record = placed[0]
    subject = c.subj()
    discontinued = c.verb("discontinue", "past", subject)
    reason = c.rng.choice(_SLOTS["termination_reasons"])
    return (
        f"During the year ended {c.date}, {subject} "
        f"{discontinued} hedge accounting for "
        f"{_article(record.phrase())} {record.phrase()} after "
        f"{reason}; subsequent changes in fair value are recognized "
        f"in earnings as they occur."
    )


def mention_sentence(c, cls: RiskClass) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    variant = c.rng.randrange(2)
    if variant == 0:
        hedged = c.exposure_phrase(cls, PositionKind.HELD)
        return (
            f"{c.opener()}{subject} is exposed to "
            f"{data['exposure']} arising from {hedged}, "
            f"{c.rng.choice(_SLOTS['interruption_clauses'])}."
        )
    bears = c.verb("bear", "present", subject)
    monitors = c.verb("monitor", "present", subject)
    policy = c.rng.choice(
        [
            "its treasury policy",
            "its risk management policy",
            "its board-approved hedging policy",
        ]
    )
    tail = c.rng.choice(
        [
            "to address it",
            "to manage that exposure",
            "in accordance with its policy limits",
        ]
    )
    # The mention is anchored by the policy the sentence names
    # (the NU-5 permission form), never a bare modal over the
    # generic plural — the rev2 ban, enforced by `validators`.
    return (
        f"{c.opener()}{subject} {bears} exposure to "
        f"{data['exposure']} in the ordinary course of its "
        f"operations and {monitors} that exposure under "
        f"{policy}; the policy permits the use of "
        f"{data['generic_plural']} {tail}."
    )


def nonuse_sentence(c, cls: RiskClass) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    variant = c.rng.randrange(4)
    if variant == 0:
        use = c.verb("use", "present", subject, negated=True)
        return (
            f"{subject} {use} derivative instruments for trading or "
            f"speculative purposes, and no positions were open at "
            f"{c.date}."
        )
    if variant == 1:
        held = c.verb("hold", "present_perfect", subject, negated=True)
        return (
            f"{subject} {held} any positions in "
            f"{data['generic_plural']} during the year ended "
            f"{c.date} or in any prior period presented."
        )
    if variant == 2:
        use = c.verb("use", "present", subject, negated=True)
        purpose = c.rng.choice(data["purposes"])
        tail = c.rng.choice(
            [
                "during the periods presented",
                "in the current or any prior period",
                f"during the year ended {c.date}",
            ]
        )
        return (
            f"{c.opener()}{subject} {use} "
            f"{data['generic_plural']} {purpose}, "
            f"nor any derivative instrument for speculative "
            f"purposes, {tail}."
        )
    held_form = c.engine.place("hold", "past_participle")
    return (
        f"No derivative instruments were {held_form} by {subject} "
        f"at {c.date}, and none were outstanding at any time "
        f"during the periods presented."
    )


def sensitivity_sentence(c, cls: RiskClass) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    percent = c.rng.choice([5, 10, 15, 20, 25])
    reduced = c.verb("reduce", "past", subject)
    amount = c.rng.randint(1, 200)
    return (
        f"A hypothetical {percent}% adverse change in "
        f"{data['market_variable']} would have {reduced} the fair "
        f"value of {c.possessive(subject)} {data['generic_plural']} "
        f"positions by approximately ${amount} million at {c.date}."
    )


def warrant_sentence(c, cls: RiskClass) -> str:
    """Warrant paragraph, seeded from the alt generator's family."""
    subject = c.subj()
    shares = c.rng.randint(1, 900) * 1000
    price = c.rng.randint(2, 90)
    expiry = c.year + c.rng.randint(1, 9)
    classified = c.engine.place("classify", "past_participle")
    return (
        f"At {c.date}, warrants to purchase {shares:,} shares "
        f"of {c.possessive(subject)} common stock at an exercise "
        f"price of ${price} per share were outstanding; the warrants "
        f"expire in {expiry} and are {classified} within equity."
    )


def summary_sentence(c, cls: RiskClass, kind: PositionKind) -> str:
    data = c.class_data(cls)
    subject = c.subj()
    use = c.verb("use", "present", subject)
    purpose = c.rng.choice(data["purposes"])
    clause = c.rng.choice(_SLOTS["interruption_clauses"])
    return (
        f"In managing {data['exposure']}, {subject} {use} "
        f"{data['generic_plural']} {purpose}, {clause}."
    )


def ccirs_sentence(c) -> str:
    """The cross-currency swap realization, by configuration.

    One builder for the four priced configurations (Intent 18,
    R-B1): the prose differs exactly where the register says the
    states differ — the floating-leg form names both floating
    legs; the fixed-to-fixed form carries the filer's interest-
    rate framing only where the configuration states it, and its
    net-investment-hedge variant states the debt conversion
    instead; the plain form names only a "currency swap"; the
    pre-133 form uses the era's combined surface form.
    """
    spec = c.request.ccirs
    assert spec is not None
    # Placement is idempotent: the composer places the linked
    # rows once, whichever section arrives first.
    c.place_instruments(RiskClass.FX, c.plan[RiskClass.FX])
    subject = c.subj()
    entered = c.verb("enter", "past", subject)
    notional = c.rng.randint(25, 900)
    if spec.form is CcirsForm.FLOATING_LEG:
        return (
            f"During the year ended {c.date}, {subject} {entered} "
            f"into cross-currency interest rate swap agreements "
            f"with an aggregate notional amount of ${notional} "
            f"million, under which {subject} receives interest at "
            f"floating rates on the foreign-currency leg and pays "
            f"interest at floating rates on the U.S. dollar leg, "
            f"with principal exchanged at maturity at the "
            f"contractual exchange rate."
        )
    if spec.form is CcirsForm.FIXED_TO_FIXED:
        if spec.net_investment_hedge:
            # The debt-conversion form (mined FX T20).
            designated = c.verb("designate", "past", subject)
            region = c.rng.choice(["European", "Asia-Pacific", "Latin American"])
            return (
                f"{subject} periodically {designated} pay-fixed "
                f"rate, receive-fixed rate cross-currency swap "
                f"contracts as hedges of its net investment in "
                f"certain {region} subsidiaries. These contracts "
                f"swap U.S. dollar-denominated fixed interest rate "
                f"payments for euro-denominated fixed interest rate "
                f"payments, thereby economically converting a "
                f"portion of {c.possessive(subject)} fixed-rate "
                f"U.S. dollar-denominated senior note obligations "
                f"to fixed rate euro-denominated obligations."
            )
        base = (
            f"During the year ended {c.date}, {subject} {entered} "
            f"into cross-currency swap agreements with an aggregate "
            f"notional amount of ${notional} million that exchange "
            f"fixed-rate interest payments in one currency for "
            f"fixed-rate interest payments in another currency"
        )
        if spec.rate_framing:
            return (
                base + f"; the agreements are managed within "
                f"{c.possessive(subject)} interest rate risk "
                f"management program, and the interest components "
                f"of the swaps are recorded in interest expense."
            )
        return base + "."
    if spec.form is CcirsForm.PLAIN_CURRENCY_SWAP:
        return (
            f"During the year ended {c.date}, {subject} {entered} "
            f"into currency swap contracts with an aggregate "
            f"notional amount of ${notional} million, under which "
            f"{subject} exchanges principal and interest payments "
            f"in a foreign currency for U.S. dollar payments."
        )
    return (
        f"During the year ended {c.date}, {subject} {entered} "
        f"into interest rate and currency swap agreements with an "
        f"aggregate notional amount of ${notional} million to "
        f"manage its exposure to fluctuations in interest rates "
        f"and foreign currency exchange rates."
    )


def generic_use_sentence(c) -> str:
    """Generic present use, stated for no class (the gen truth).

    The statement names derivative use in present-use form and
    resolves to no class: no class anchor, no class exposure, no
    instrument a class row could claim (M6, Intent 21's glue-
    absent configuration at document level).
    """
    subject = c.subj()
    variant = c.rng.randrange(3)
    if variant == 0:
        use = c.verb("use", "present", subject)
        return (
            f"{subject} {use} derivative instruments in the "
            f"ordinary course of its business to manage exposure "
            f"to market risks."
        )
    if variant == 1:
        hold = c.verb("hold", "present", subject)
        return (
            f"{subject} {hold} positions in derivative instruments "
            f"in connection with its risk management activities."
        )
    entered = c.verb("enter", "present", subject)
    return (
        f"{subject} {entered} into derivative contracts in the "
        f"ordinary course of business as part of its overall "
        f"risk management program."
    )
