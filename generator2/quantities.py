"""Amount and date formatting (spec §1.3, Intent 15): the one
formatting home. Quantity *parameters* live in arrays/amounts.json;
formatting *rules* live here. A specimen's dates and notionals
cannot contradict its persona's fiscal year: the anchor date is the
fiscal year-end, and a maturity date is the anchor plus a tenor —
the temporal-consistency constraint is enforced by construction.
"""

from __future__ import annotations

import random

from generator2.arrays import ArrayRecord
from generator2.records import UnresolvedReference

# Formatting rules for the amount contexts the template stock names
# but the amounts array does not parameterize (eq price / shares /
# count forms, market-risk shock percentages). The array's own
# contexts (notional, fair_value) always win over these rules.
CONTEXT_RULES: dict[str, dict] = {
    "price": {"min": 1, "max": 400, "scale": "dollars_cents"},
    "shares": {"min": 1000, "max": 50_000_000, "scale": "count"},
    "count": {"min": 1, "max": 100, "scale": "count"},
    "shock_pct": {"min": 1, "max": 50, "scale": "percent"},
}


def _params(arrays_index: dict[str, ArrayRecord], context: str) -> dict:
    record = arrays_index.get("amounts")
    if record is not None:
        for entry in record.entries:
            if entry.params and entry.params.get("context") == context:
                return entry.params
    if context in CONTEXT_RULES:
        return CONTEXT_RULES[context]
    raise UnresolvedReference(
        f"amount context {context!r} has no parameters in the "
        "amounts array and no formatting rule in quantities"
    )


def format_amount(
    rng: random.Random, arrays_index: dict[str, ArrayRecord], context: str
) -> str:
    """One seeded amount under a named context, formatted by the
    context's parameters: range, rounding, and scale."""
    params = _params(arrays_index, context)
    low, high = int(params["min"]), int(params["max"])
    value = rng.randint(low, high)
    rounding = str(params.get("rounding", ""))
    if rounding == "nearest thousand":
        value = max(1000, round(value / 1000) * 1000)
    scale = str(params.get("scale", "dollars"))
    if scale == "dollars":
        return f"${value:,}"
    if scale == "dollars_cents":
        return f"${value:,}.{rng.randint(0, 99):02d}"
    if scale == "percent":
        return f"{value}%"
    return f"{value:,}"


def anchor_date(fiscal_year: int) -> str:
    """The fiscal year-end anchor every specimen dates from."""
    return f"December 31, {fiscal_year}"


def maturity_date(fiscal_year: int, tenor_years: int) -> str:
    """A stated maturity: the anchor plus a tenor, never before it."""
    if tenor_years < 1:
        raise ValueError("a stated maturity tenor is at least one year")
    return f"December 31, {fiscal_year + tenor_years}"
