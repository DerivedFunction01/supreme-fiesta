"""One-home amount formatting (Intent 15).

Old2 carried a single notional/amount formatting home; the
revival's builders initially formatted inline, each its own —
the audit's named gap. Every amount the generator states, in
prose or in a table cell, formats here:

- `amount_phrase` is the prose form: a $ millions quantity as
  filings state it ("$250 million");
- `money` is the table-cell form: a bare value as a cell carries
  it, negatives in the accounting parenthesis form.

Amounts as *state* are the contracts' evidence facts
(`InstrumentState.notional_amount`); this module owns only how
a stated amount is written.
"""

from __future__ import annotations


def amount_phrase(value_millions: int) -> str:
    """A $ millions quantity in prose form."""
    return f"${value_millions} million"


def money(value: int | str) -> str:
    """A table-cell value: strings pass through, negatives in
    the accounting parenthesis form."""
    if isinstance(value, str):
        return value
    if value < 0:
        return f"(${abs(value)})"
    return f"${value}"
