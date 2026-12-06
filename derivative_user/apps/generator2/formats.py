"""One-home amount formatting (Intent 15).
Every amount the generator states formats here: `amount_phrase` is
the prose form, `money` the table-cell form. Amounts as state are
the contracts evidence facts; this module owns only the writing.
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
