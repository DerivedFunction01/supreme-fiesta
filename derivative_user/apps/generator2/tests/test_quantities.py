"""quantities.py: the one formatting home — amount parameters from
the amounts array, formatting rules for the remaining named
contexts, and the temporal-consistency construction."""

from __future__ import annotations

import random

import pytest
from generator2 import quantities
from generator2.records import UnresolvedReference
from generator2.stock import arrays


@pytest.fixture(scope="module")
def index() -> dict:
    return arrays.load_arrays()


def test_amount_contexts_format(index) -> None:
    rng = random.Random(5)
    notional = quantities.format_amount(rng, index, "notional")
    assert notional.startswith("$") and "," in notional
    price = quantities.format_amount(rng, index, "price")
    assert price.startswith("$") and "." in price
    shares = quantities.format_amount(rng, index, "shares")
    assert shares.replace(",", "").isdigit()
    shock = quantities.format_amount(rng, index, "shock_pct")
    assert shock.endswith("%")


def test_unknown_amount_context_refuses(index) -> None:
    with pytest.raises(UnresolvedReference, match="no parameters"):
        quantities.format_amount(random.Random(5), index, "bogus-context")


def test_dates_anchor_and_maturity() -> None:
    assert quantities.anchor_date(2010) == "December 31, 2010"
    assert quantities.maturity_date(2010, 3) == "December 31, 2013"
    with pytest.raises(ValueError, match="at least one year"):
        quantities.maturity_date(2010, 0)
