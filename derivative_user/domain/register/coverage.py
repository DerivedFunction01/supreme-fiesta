"""Coverage attestation semantics.

Coverage is reported per class, always: a pooled verdict never
discharges a class. A class is covered when its own row shows no
cell short of the terminal state; each class's row stands alone.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.domain.register.store import RegisterStore

TERMINAL = "done"


@dataclass(frozen=True, slots=True)
class CoverageRow:
    class_: str
    total: int
    terminal: int
    by_state: dict[str, int]

    @property
    def covered(self) -> bool:
        return self.total > 0 and self.terminal == self.total


def coverage_report(store: RegisterStore) -> list[CoverageRow]:
    per_class: dict[str, dict[str, int]] = {}
    for (_entity, _year, class_), state in store.states():
        per_class.setdefault(class_, {})
        per_class[class_][state] = per_class[class_].get(state, 0) + 1
    rows = []
    for class_ in sorted(per_class):
        by_state = per_class[class_]
        rows.append(
            CoverageRow(
                class_=class_,
                total=sum(by_state.values()),
                terminal=by_state.get(TERMINAL, 0),
                by_state=dict(sorted(by_state.items())),
            )
        )
    return rows
