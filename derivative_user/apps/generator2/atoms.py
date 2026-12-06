"""Atomic decomposition and dynamic injection (plan step 6n).

The recovered stock stood at whole-template level: a template
was drawn whole and its slots filled. The owner's direction
divides templates further, into atomic components with dynamic
injection — subject, verb, time, and the other slot kinds — so
generation composes at the atomic level.

This module is the atom layer's one home:

- The typed atom vocabulary (`ATOM_KINDS`) and the field
  classifier (`classify_field`): every slot field the carried
  stock uses maps to exactly one kind, by explicit record first
  and a deterministic suffix rule second.
- The atomizer (`atomize_text`, `build_records`): runs over the
  three carried stocks — the frames variants (`data/frames.json`),
  the alt groups (`data/altstock.json`), and the FP templates
  (`data/falsepos.json`) — and records each template's atom
  skeleton and slot map in `data/atoms.json`. A template that
  does not decompose is recorded NON-DECOMPOSABLE with its own
  reason: fixed text whose wording is the form (the boil
  definitions are the standing example), a frames variant
  carrying a pending slot, or a slot outside the vocabulary.
- Dynamic injection (`AtomContext`, `render_skeleton`,
  `render_alt_record`): in atomic mode a surface renders the
  recorded skeleton, resolving each atom by kind from the
  specimen's own state first — its subject form, its era, its
  dates — and only then from the stock's carried sources. Atoms
  inject values from generator state; injection never invents a
  position.

Whole-template draws remain the form for the named
non-decomposable remainder.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from dataclasses import field as dc_field
from functools import lru_cache

from derivative_user.apps.generator2 import altstock
from derivative_user.apps.generator2.contracts import Era
from derivative_user.apps.generator2.inventory import STOCK_SLOTS, load_frame_families
from derivative_user.apps.generator2.names import draw_company_name
from derivative_user.apps.generator2.paths import DATA_DIR
from derivative_user.foundation.atomic import write_text_atomic

# ------------------------------------------------------------------
# The atom vocabulary

SUBJECT = "subject"
ENTITY = "entity"
COUNTERPARTY = "counterparty"
VERB = "verb"
TIME = "time"
INSTRUMENT = "instrument"
AMOUNT = "amount"
LOCATION = "location"
PURPOSE = "purpose"
DESIGNATION = "designation"
STANDARD = "standard"
METRIC = "metric"
CLAUSE = "clause"
LIST = "list"

ATOM_KINDS = {
    SUBJECT: (
        "the specimen's own subject form (company or subject phrase, "
        "and its possessive)"
    ),
    ENTITY: "another named party — a second company, an issuer, an agency, a court",
    COUNTERPARTY: "the counterparty side of a position or its detail phrases",
    VERB: (
        "a verb form — placed through the paradigm engine on the "
        "composer surfaces; an attested verb-phrase draw in the "
        "carried stock"
    ),
    TIME: "a date, period, or era-consistent temporal phrase",
    INSTRUMENT: "an instrument phrase (or the article it governs)",
    AMOUNT: "a notional, quantity, price, percentage, or count",
    LOCATION: "a statement location or placement (form, section, geography, venue)",
    PURPOSE: "a purpose or exposure clause",
    DESIGNATION: "a hedge-designation clause or designation phrase",
    STANDARD: "an accounting-standard citation",
    METRIC: (
        "a measured factor or quantity noun (the risk variable, a "
        "P&L term, a materiality term)"
    ),
    CLAUSE: "a clause-level prose atom drawn from a carried clause pool",
    LIST: "a draw from a closed reference list (currencies, terms, units, ratings)",
}

# The field classifier: explicit records first, covering the
# fields the three stocks actually carry, by kind.
FIELD_KINDS = {
    "subject": SUBJECT,
    "possessive": SUBJECT,
    "entity": SUBJECT,
    "company": SUBJECT,
    "hedged_item_subject": SUBJECT,
    "deferred_gain_loss_subject": SUBJECT,
    "hedge_accounting_subject": SUBJECT,
    "company_other": ENTITY,
    "company_other2": ENTITY,
    "company2": ENTITY,
    "company3": ENTITY,
    "issuer": ENTITY,
    "agency": ENTITY,
    "agency2": ENTITY,
    "agency3": ENTITY,
    "court_name": ENTITY,
    "regulatory_agencies": ENTITY,
    "counterparty": COUNTERPARTY,
    "counterparty_details": COUNTERPARTY,
    "verb": VERB,
    "risk_action_verb": VERB,
    "mitigation_verb": VERB,
    "mitigation_verb_ing": VERB,
    "financial_outcome_verb": VERB,
    "termination_verb": VERB,
    "assess_verb": VERB,
    "offer_verb": VERB,
    "policy_verb": VERB,
    "risk_verb": VERB,
    "action_verb": VERB,
    "portfolio_verb": VERB,
    "risk_management_verb": VERB,
    "impact_verb": VERB,
    "impact_verb_past": VERB,
    "terminated_verb": VERB,
    "dedesignation_action": VERB,
    "redemption_action": VERB,
    "settlement_action": VERB,
    "past_action": VERB,
    "rating_action": VERB,
    "date": TIME,
    "year": TIME,
    "year_prior": TIME,
    "month": TIME,
    "day": TIME,
    "end_day": TIME,
    "eff_day": TIME,
    "quarter": TIME,
    "next_year": TIME,
    "prev_year": TIME,
    "prev2_year": TIME,
    "past_year": TIME,
    "old_year": TIME,
    "current_year": TIME,
    "future_year": TIME,
    "expiry_year": TIME,
    "settlement_year": TIME,
    "maturity_year": TIME,
    "time_prefix": TIME,
    "time_suffix": TIME,
    "time_period": TIME,
    "vesting_period": TIME,
    "instrument": INSTRUMENT,
    "instrument_plural": INSTRUMENT,
    "generic_plural": INSTRUMENT,
    "article": INSTRUMENT,
    "noun": INSTRUMENT,
    "crypto_asset": INSTRUMENT,
    "swap_type": INSTRUMENT,
    "swap_types": INSTRUMENT,
    "gen_swap": INSTRUMENT,
    "asset_type": INSTRUMENT,
    "debt_type": INSTRUMENT,
    "debt_types": INSTRUMENT,
    "financing_type": INSTRUMENT,
    "hedge_type": INSTRUMENT,
    "commodity": INSTRUMENT,
    "commodities": INSTRUMENT,
    "host_contract": INSTRUMENT,
    "instrument_desc": INSTRUMENT,
    "perq_type": INSTRUMENT,
    "guarantee_type": INSTRUMENT,
    "notional": AMOUNT,
    "notional_prior": AMOUNT,
    "amount": AMOUNT,
    "amount2": AMOUNT,
    "amount3": AMOUNT,
    "prev_amount": AMOUNT,
    "prev_notional": AMOUNT,
    "prev2_notional": AMOUNT,
    "old_notional": AMOUNT,
    "percentage": AMOUNT,
    "percentage2": AMOUNT,
    "share_count": AMOUNT,
    "shares_str": AMOUNT,
    "shares": AMOUNT,
    "shares2": AMOUNT,
    "net_shares": AMOUNT,
    "net_shares_str": AMOUNT,
    "price": AMOUNT,
    "price_str": AMOUNT,
    "price_str2": AMOUNT,
    "principal": AMOUNT,
    "embedded_fv": AMOUNT,
    "quant": AMOUNT,
    "pct": AMOUNT,
    "pct2": AMOUNT,
    "small_int": AMOUNT,
    "small_int2": AMOUNT,
    "large_int": AMOUNT,
    "short_int": AMOUNT,
    "short_int2": AMOUNT,
    "integer": AMOUNT,
    "level_num": AMOUNT,
    "amount_prefix": AMOUNT,
    "amount_connector": AMOUNT,
    "currencies_with_amounts": AMOUNT,
    "sec_form": LOCATION,
    "form": LOCATION,
    "geography": LOCATION,
    "location": LOCATION,
    "state": LOCATION,
    "city": LOCATION,
    "exchange": LOCATION,
    "purpose": PURPOSE,
    "exposure": PURPOSE,
    "category_risk_phrase": PURPOSE,
    "capex_purpose": PURPOSE,
    "acquisition_purpose": PURPOSE,
    "restructuring_purpose": PURPOSE,
    "standard_purpose": PURPOSE,
    "purpose_clause": PURPOSE,
    "hedge_designation_clause": DESIGNATION,
    "hedge_designation": DESIGNATION,
    "gen_hedge": DESIGNATION,
    "standard": STANDARD,
    "asu_number": STANDARD,
    "market_variable": METRIC,
    "pnl_term": METRIC,
    "metric": METRIC,
    "p_metric": METRIC,
    "materiality": METRIC,
    "target": METRIC,
    "volatility": METRIC,
    "inflation_level": METRIC,
    "immaterial_term": METRIC,
    "industry": LIST,
    "currency": LIST,
    "currency_code": LIST,
    "currency2": LIST,
    "currency3": LIST,
    "currencies": LIST,
    "major_currency": LIST,
    "currency_pair": LIST,
    "exchange_rate_pair": LIST,
    "money_unit": LIST,
    "unit": LIST,
    "frequency": LIST,
    "adjective": LIST,
    "state_descriptor": LIST,
    "risk_term": LIST,
    "ir_term": LIST,
    "rate_term": LIST,
    "rating": LIST,
    "rating2": LIST,
    "rating3": LIST,
    "segment_names": LIST,
    "category_name": LIST,
    "stock_plan_name": LIST,
    "stock_symbol": LIST,
    "ticker": LIST,
    "model": LIST,
    "valuation_model": LIST,
    "cost_type": LIST,
    "mix_type": LIST,
    "rate_combo": LIST,
    "portfolio_term": LIST,
    "functional_currency_basis": LIST,
    "income_statement_item": LIST,
    "level_input_examples": LIST,
    "service_type": LIST,
    "intangible_type_examples": LIST,
    "insurance_coverage_types": LIST,
    "self_insured_risks": LIST,
    "connector": LIST,
    "restructuring_expense_type": LIST,
    "fl_topic": CLAUSE,
    "fl_word": CLAUSE,
    "litigation_example": CLAUSE,
    "gain_loss": CLAUSE,
    "result_clause": CLAUSE,
    "composition_clause": CLAUSE,
    "maturity_clause": CLAUSE,
    "interest_rate_clause": CLAUSE,
    "topic": CLAUSE,
    "topics": CLAUSE,
    "policy_feature": CLAUSE,
    "policy_description": CLAUSE,
    "risk_item": CLAUSE,
    "method": CLAUSE,
    "methodology": CLAUSE,
    "inventory_method": CLAUSE,
    "adoption_method": CLAUSE,
    "adoption_impact": CLAUSE,
    "disclosure_topic": CLAUSE,
    "disclosure_topic2": CLAUSE,
    "expedient_description": CLAUSE,
    "standard_description": CLAUSE,
    "hedge_description": CLAUSE,
    "hedge_feature": CLAUSE,
    "mission_statement": CLAUSE,
    "linguistic_cue": CLAUSE,
    "status_description": CLAUSE,
    "change_noun": CLAUSE,
    "termination_noun": CLAUSE,
    "comparison_phrase": CLAUSE,
    "impact_adverb": CLAUSE,
    "impact_adjective": CLAUSE,
    "strength_weakness": CLAUSE,
    "market_driver": CLAUSE,
    "stock_event": CLAUSE,
    "quantifier_phrase": CLAUSE,
    "primary_economic_env": CLAUSE,
    "paid_received": CLAUSE,
    "begin_mitigation": CLAUSE,
    "historical_phrase": CLAUSE,
    "risk_factors": CLAUSE,
    "swap_definitions": CLAUSE,
    "lawsuit_allegation": CLAUSE,
    "competitive_characteristics": CLAUSE,
    "competitive_factors": CLAUSE,
    "competitive_pressure_reasons": CLAUSE,
    "competitive_advantages": CLAUSE,
    "outlook": CLAUSE,
    "regulatory_areas": CLAUSE,
    "regulatory_approvals": CLAUSE,
    "regulatory_matters": CLAUSE,
    "context": CLAUSE,
    "bifurcation": CLAUSE,
    "derivative_impact": CLAUSE,
    "recording": CLAUSE,
    "past_recording": CLAUSE,
    "settlement_terms": CLAUSE,
    "remeasurement": CLAUSE,
    "final_status": CLAUSE,
    "identification": CLAUSE,
    "ccr_assessment": CLAUSE,
    "fx_identification": CLAUSE,
    "ccr_analysis": CLAUSE,
    "type_description": CLAUSE,
    "fv_measurement": CLAUSE,
    "fair_value_measurement": CLAUSE,
    "financial_impact": CLAUSE,
    "classification": CLAUSE,
    "historical": CLAUSE,
    "transition_feature": CLAUSE,
    "balance_status": CLAUSE,
    "outcome": CLAUSE,
    "bifurcation_decision": CLAUSE,
    "fv_change": CLAUSE,
    "fv_result": CLAUSE,
    "final_adjustment": CLAUSE,
    "event": CLAUSE,
    "extinguishment": CLAUSE,
    "issuance": CLAUSE,
    "settlement": CLAUSE,
    "elimination": CLAUSE,
    "acquisition_funding": CLAUSE,
    "increase_decrease": CLAUSE,
    "term_result": CLAUSE,
    "words": CLAUSE,
    "insurance_incident": CLAUSE,
    "expiration_exercise": CLAUSE,
}

# Deterministic suffix rules, applied after the explicit table,
# in this order (a field's tail names its kind: *_verb, *_year).
_SUFFIX_RULES = (
    ("_verb", VERB),
    ("_year", TIME),
    ("_clause", CLAUSE),
    ("_reason", CLAUSE),
    ("_description", CLAUSE),
    ("_feature", CLAUSE),
    ("_topic", CLAUSE),
    ("_topics", CLAUSE),
    ("_method", CLAUSE),
    ("_purpose", PURPOSE),
    ("_phrase", CLAUSE),
    ("_examples", LIST),
    ("_types", LIST),
    ("_subject", SUBJECT),
    ("_action", VERB),
    ("_amount", AMOUNT),
    ("_notional", AMOUNT),
    ("_shares", AMOUNT),
    ("_price", AMOUNT),
)

# Fields that stand outside the vocabulary on purpose, each with
# its own reason — named here once, recorded per item in the data.
FIELD_REASONS = {
    "page": "slot {page} is a pagination reference — document "
    "apparatus with no specimen-state source",
    "no_prior_pattern": "slot {no_prior_pattern} is the source's "
    "own pattern-history control marker, not "
    "a prose value",
    "no_replacement": "slot {no_replacement} is the source's own "
    "pattern-history control marker, not a "
    "prose value",
    "suffix": "slot {suffix} is an inflection fragment, not a "
    "value atom — morphology is the paradigm engine's "
    "office, never string substitution",
}

FIXED_TEXT_REASON = "fixed text: no injectable component — the wording is the form"

# The fields the frames value machinery (derivative_user.apps.generator2.stock) can
# inject: the whole STOCK_SLOTS vocabulary except `time_suffix`,
# which no pool and no builder carries.
FRAMES_INJECTABLE = STOCK_SLOTS - {"time_suffix"}

# The fields the FP machinery injects (falsepos._VOCAB_ALIASES).
FP_INJECTABLE = frozenset(
    {
        "year",
        "quant",
        "pnl_term",
        "adjective",
        "noun",
        "entity",
        "month",
        "asu_number",
        "crypto_asset",
        "gen_hedge",
    }
)


def classify_field(field_name: str) -> str | None:
    """The atom kind of one slot field, or None outside the
    vocabulary."""
    if field_name in FIELD_KINDS:
        return FIELD_KINDS[field_name]
    for suffix, kind in _SUFFIX_RULES:
        if field_name.endswith(suffix):
            return kind
    return None


# ------------------------------------------------------------------
# Atomization

_FIELD_RE = re.compile(r"\{([a-z][a-z0-9_]*)\}")
_ATOM_RE = re.compile(r"\{([a-z][a-z0-9_]*):([a-z_]+)\}")

DECOMPOSED = "decomposed"
NON_DECOMPOSABLE = "non_decomposable"


@dataclass(frozen=True)
class AtomRecord:
    """One template's atomization record: `skeleton` is the
    template text with each `{field}` annotated `{field:kind}`,
    `slots` its field -> kind map; a non-decomposable record
    carries its `reason` instead."""

    id: str
    source: str  # "frames" | "altstock" | "falsepos"
    status: str
    skeleton: str = ""
    slots: dict = dc_field(default_factory=dict)
    reason: str = ""


def atomize_text(
    text: str, injectable: frozenset | None = None
) -> tuple[str, str, dict, str]:
    """Atomize one template text: (status, skeleton, slots, reason).

    `injectable`, where a surface's value machinery bounds it,
    names the fields that machinery can fill; a template needing
    a field outside it does not decompose.
    """
    fields = _FIELD_RE.findall(text)
    if not fields:
        return NON_DECOMPOSABLE, "", {}, FIXED_TEXT_REASON
    slots: dict[str, str] = {}
    for name in fields:
        kind = classify_field(name)
        if kind is None:
            return (
                NON_DECOMPOSABLE,
                "",
                {},
                FIELD_REASONS.get(
                    name,
                    f"slot {{{name}}} stands outside the atom vocabulary",
                ),
            )
        slots[name] = kind
    if injectable is not None:
        for name in fields:
            if name not in injectable:
                return (
                    NON_DECOMPOSABLE,
                    "",
                    slots,
                    f"slot {{{name}}} has no injection source in "
                    "the current value machinery",
                )
    skeleton = _FIELD_RE.sub(lambda m: f"{{{m.group(1)}:{slots[m.group(1)]}}}", text)
    return DECOMPOSED, skeleton, slots, ""


def skeleton_text(skeleton: str) -> str:
    """The original template text of a recorded skeleton."""
    return _ATOM_RE.sub(lambda m: f"{{{m.group(1)}}}", skeleton)


def _frames_records() -> list[AtomRecord]:
    records = []
    families = load_frame_families()
    for family in families.values():
        for index, variant in enumerate(family.variants):
            record_id = f"frames:{family.id}:{index}"
            if variant.pending_slot:
                records.append(
                    AtomRecord(
                        id=record_id,
                        source="frames",
                        status=NON_DECOMPOSABLE,
                        reason=(
                            f"carried pending slot(s) "
                            f"{variant.pending_slot} — no injection "
                            "source in the current value machinery "
                            "(step-6h pending carry; the slot is "
                            "named on the variant record)"
                        ),
                    )
                )
                continue
            status, skeleton, slots, reason = atomize_text(
                variant.text, FRAMES_INJECTABLE
            )
            records.append(
                AtomRecord(
                    id=record_id,
                    source="frames",
                    status=status,
                    skeleton=skeleton,
                    slots=slots,
                    reason=reason,
                )
            )
    return records


def _walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from _walk_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _walk_strings(item)


def _alt_records() -> list[AtomRecord]:
    records = []
    for group in altstock.load_alt_groups().values():
        for entry in group.pattern_entries:
            patterns = _walk_strings(group.entries[entry])
            for index, text in enumerate(patterns):
                status, skeleton, slots, reason = atomize_text(text)
                records.append(
                    AtomRecord(
                        id=f"alt:{group.id}:{entry}:{index}",
                        source="altstock",
                        status=status,
                        skeleton=skeleton,
                        slots=slots,
                        reason=reason,
                    )
                )
    return records


def _fp_records() -> list[AtomRecord]:
    data = json.loads((DATA_DIR / "falsepos.json").read_text(encoding="utf-8"))
    records = []
    for family in data["families"]:
        for index, text in enumerate(family["templates"]):
            status, skeleton, slots, reason = atomize_text(text, FP_INJECTABLE)
            records.append(
                AtomRecord(
                    id=f"fp:{family['family']}:{index}",
                    source="falsepos",
                    status=status,
                    skeleton=skeleton,
                    slots=slots,
                    reason=reason,
                )
            )
    return records


def build_records() -> list[AtomRecord]:
    """Atomize the three carried stocks, in data order.

    Deterministic: `data/atoms.json` is this function's output,
    and the gate test asserts the two agree.
    """
    return _frames_records() + _alt_records() + _fp_records()


def _record_payload(record: AtomRecord) -> dict:
    payload = {"id": record.id, "source": record.source, "status": record.status}
    if record.status == DECOMPOSED:
        payload["skeleton"] = record.skeleton
        payload["slots"] = record.slots
    else:
        payload["reason"] = record.reason
    return payload


def load_atoms() -> dict[str, AtomRecord]:
    """The recorded atomization, keyed by record id."""
    data = json.loads((DATA_DIR / "atoms.json").read_text(encoding="utf-8"))
    records = {}
    for payload in data["records"]:
        record = AtomRecord(
            id=payload["id"],
            source=payload["source"],
            status=payload["status"],
            skeleton=payload.get("skeleton", ""),
            slots=payload.get("slots", {}),
            reason=payload.get("reason", ""),
        )
        if record.id in records:
            raise ValueError(f"duplicate atom record {record.id!r}")
        records[record.id] = record
    return records


def records_for(
    records: dict[str, AtomRecord],
    *,
    source: str | None = None,
    status: str | None = None,
    locator: str | None = None,
) -> list[AtomRecord]:
    """The recorded atomization filtered by source/status, or by a locator prefix."""
    return [
        record
        for record in records.values()
        if (source is None or record.source == source)
        and (status is None or record.status == status)
        and (locator is None or record.id.startswith(locator))
    ]


# ------------------------------------------------------------------
# Dynamic injection

# Era year bands, from the era registers' own year rules
# (step 5): pre2001 < 2001, fas133 2001-2008, fas161 2009-2012,
# offsetting_asu >= 2013.
_ERA_YEAR_BANDS = {
    Era.PRE2001: (1996, 2000),
    Era.FAS133: (2001, 2008),
    Era.FAS161: (2009, 2012),
    Era.OFFSETTING_ASU: (2013, 2024),
}

_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

_QUARTERS = ("first", "second", "third", "fourth")


def era_year(era: Era, rng: random.Random) -> int:
    """A fiscal year inside the era register's year rule."""
    low, high = _ERA_YEAR_BANDS[era]
    return rng.randint(low, high)


def _possessive(name: str) -> str:
    return name + ("'" if name.endswith("s") else "'s")


@dataclass
class AtomContext:
    """One specimen's injection context.

    The values a specimen's own state supplies to its atoms:
    its subject form, its fiscal year and derived dates, its
    era. `resolve` answers for the fields the context owns and
    returns None for the rest.
    """

    subject: str
    year: int
    rng: random.Random
    era: Era | None = None
    month: str = "December"
    day: int = 31

    def resolve(self, field_name: str, kind: str) -> str | None:
        rng = self.rng
        if field_name in ("subject", "company", "entity"):  # noqa: E501
            return self.subject
        if field_name == "possessive":
            return _possessive(self.subject)
        if kind == TIME:
            return self._time(field_name)
        if kind == AMOUNT:
            return self._amount(field_name)
        if field_name == "standard" and self.era is not None:
            return rng.choice(_standards_by_era()[self.era.value])
        return None

    def _time(self, field_name: str) -> str | None:
        year, rng = self.year, self.rng
        if field_name in ("year", "current_year"):
            return str(year)
        if field_name in ("prev_year", "past_year", "old_year", "year_prior"):
            return str(year - 1)
        if field_name == "prev2_year":
            return str(year - 2)
        if field_name in ("next_year", "future_year"):
            return str(year + 1)
        if field_name in ("maturity_year", "settlement_year", "expiry_year"):
            return str(year + rng.randint(2, 10))
        if field_name == "month":
            return self.month
        if field_name in ("day", "end_day", "eff_day"):
            return str(self.day)
        if field_name == "quarter":
            return rng.choice(_QUARTERS)
        if field_name == "date":
            return f"{self.month} {self.day}, {year}"
        return None

    def _amount(self, field_name: str) -> str | None:
        rng = self.rng
        if field_name in ("shares", "shares2", "net_shares", "share_count"):
            return f"{rng.randint(10, 950) * 1000:,}"
        if field_name == "shares_str":
            return f"{rng.randint(10, 950) * 1000:,} shares"
        if field_name in ("price", "price_str", "price_str2"):
            return f"{rng.randint(1, 200)}.{rng.randint(0, 99):02d}"
        if field_name in ("pct", "pct2", "percentage", "percentage2"):
            return str(rng.randint(1, 60))
        if field_name == "small_int" or field_name == "small_int2":
            return str(rng.randint(2, 50))
        if field_name == "short_int" or field_name == "short_int2":
            return str(rng.randint(1, 90))
        if field_name == "large_int":
            return f"{rng.randint(100, 9999):,}"
        if field_name == "integer":
            return str(rng.randint(2, 500))
        if field_name == "level_num":
            return rng.choice(["1", "2", "3"])
        if field_name in (
            "amount",
            "amount2",
            "amount3",
            "notional",
            "notional_prior",
            "prev_notional",
            "prev2_notional",
            "old_notional",
            "prev_amount",
            "principal",
            "embedded_fv",
            "currencies_with_amounts",
        ):
            # The bare quantity atoms draw a plain magnitude;
            # currency and unit atoms ride separately.
            return str(rng.randint(5, 950))
        # The remaining amount-kind fields belong to their
        # surfaces' own vocabularies; the context does not answer.
        return None


def render_skeleton(skeleton: str, resolve, record: list | None = None) -> str:
    """Render one recorded skeleton through a resolver.

    `resolve(field, kind)` returns the atom's value for this
    specimen; a None answer raises, naming the field. Where
    `record` is a list, each atom's (field, kind, value) is
    appended in skeleton order (the divergence measure).
    """

    def repl(match: re.Match) -> str:
        name, kind = match.group(1), match.group(2)
        value = resolve(name, kind)
        if value is None:
            raise ValueError(f"no injection source for atom {{{name}:{kind}}}")
        value = str(value)
        if record is not None:
            record.append((name, kind, value))
        return value

    return _ATOM_RE.sub(repl, skeleton)


@lru_cache(maxsize=1)
def _alt_data() -> dict:
    return altstock._load()


@lru_cache(maxsize=1)
def _standards_by_era() -> dict:
    return json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))[
        "standards_by_era"
    ]


def render_alt_record(
    record: AtomRecord,
    seed: int,
    context: AtomContext | None,
    record_values: list | None = None,
) -> str:
    """Render one decomposed altstock record in atomic mode.

    The specimen context answers first for the atoms it owns;
    every other atom resolves through the alt stock's own
    carried sources, in the alt renderer's resolution order.
    The record's group and entry ride its id.

    The resolver's fill carries the generation slots the
    composer owns (the alt renderer's own contract): the
    context's subject and year with their derived forms, the
    amount family, and company names for the counterparty and
    acquisition-target slots (company2 / company3 / target).
    A record whose atoms outrun the carried sources raises.
    """
    _, group_id, entry, _ = record.id.split(":", 3)
    fill_rng = random.Random(f"alt-fill|{seed}")
    fill = {
        "company2": draw_company_name(fill_rng),
        "company3": draw_company_name(fill_rng),
        "target": draw_company_name(fill_rng),
        "amount": str(fill_rng.randint(5, 950)),
        "notional": str(fill_rng.randint(5, 950)),
        "prev_notional": str(fill_rng.randint(5, 950)),
        "prev2_notional": str(fill_rng.randint(5, 950)),
        "prev_amount": str(fill_rng.randint(5, 950)),
        "principal": str(fill_rng.randint(5, 950)),
        "shares": f"{fill_rng.randint(10, 950) * 1000:,}",
        "price": f"{fill_rng.randint(1, 200)}.{fill_rng.randint(0, 99):02d}",
    }
    if context is not None:
        year = context.year
        fill.update(
            {
                "company": context.subject,
                "year": str(year),
                "current_year": str(year),
                "prev_year": str(year - 1),
                "past_year": str(year - 1),
                "year_prior": str(year - 1),
                "prev2_year": str(year - 2),
                "settlement_year": str(year + 1),
                "month": context.month,
                "day": str(context.day),
                "end_day": str(context.day),
            }
        )
    resolver = altstock._Resolver(_alt_data(), fill, random.Random(seed))

    def resolve(name: str, kind: str) -> str | None:
        if context is not None:
            value = context.resolve(name, kind)
            if value is not None:
                return value
        return resolver.resolve(name, group_id, entry, 0)

    # The source's sentence-position verb slot stands in six
    # skeletons in capitalized raw form (`{Verb}`); it is the
    # verb atom, and renders as one.
    skeleton = record.skeleton.replace("{Verb}", "{verb:verb}")
    text = render_skeleton(skeleton, resolve, record_values)
    if "{" in text:
        raise ValueError(
            f"alt record {record.id!r} left a slot standing: "
            "a carried source dead-ends inside a drawn value"
        )
    return text


def main() -> None:
    """Regenerate `data/atoms.json` from the carried stocks."""
    records = build_records()
    payload = {
        "provenance": (
            "Step 6n atomization of the carried template stocks "
            "(frames variants, altstock pattern entries, falsepos "
            "templates), built by derivative_user.apps.generator2.atoms.build_records "
            "— regenerate with `python -m derivative_user.apps.generator2.atoms`."
        ),
        "records": [_record_payload(record) for record in records],
    }
    write_text_atomic(
        DATA_DIR / "atoms.json",
        json.dumps(payload, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(records)} atom records")


if __name__ == "__main__":
    main()
