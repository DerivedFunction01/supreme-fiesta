"""Dynamic injection for the atom layer (plan step 6n).

Split from `generator2.atoms` by responsibility: atoms.py owns
the typed atom vocabulary, the field classifier, and the
atomization records over the carried stocks; this module owns
rendering — resolving a recorded skeleton's atoms from a
specimen's own state and rendering carried alt records in
atomic mode.

In atomic mode a surface renders the recorded skeleton,
resolving each atom by kind from the specimen's own state
first — its subject form, its era, its dates — and only then
from the stock's carried sources. Atoms inject values from
generator state; injection never invents a position.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from functools import lru_cache

from generator2 import altstock
from generator2.atoms import (
    _ATOM_RE,
    AMOUNT,
    DATA_DIR,
    TIME,
    AtomRecord,
)
from generator2.contracts import Era
from generator2.names import draw_company_name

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
