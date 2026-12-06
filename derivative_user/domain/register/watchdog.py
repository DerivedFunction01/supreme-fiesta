"""The supply watchdog.

Compares pending draw supply per class against the class's named
minimum and reports shortfalls. It reports; it does not act — the
actuation belongs to the lane that owns the supply.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.domain.register.store import RegisterStore


@dataclass(frozen=True, slots=True)
class Shortfall:
    class_: str
    pending: int
    minimum: int


def supply_watchdog(
    store: RegisterStore, *, minimums: dict[str, int]
) -> list[Shortfall]:
    shortfalls: list[Shortfall] = []
    for class_ in sorted(minimums):
        pending = len(store.pending(class_=class_))
        if pending < minimums[class_]:
            shortfalls.append(
                Shortfall(class_=class_, pending=pending, minimum=minimums[class_])
            )
    return shortfalls
