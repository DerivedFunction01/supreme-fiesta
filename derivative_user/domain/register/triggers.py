"""The trigger table.

Triggers are data: a row names a class, the state a cell must be in,
the state it must not yet have reached in a companion class, and the
action that fires. Evaluation is a pure read over the store; firing
an action is the caller's act, recorded by the caller.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.domain.register.store import Key, RegisterStore


@dataclass(frozen=True, slots=True)
class Trigger:
    name: str
    class_: str
    state: str
    action: str


@dataclass(frozen=True, slots=True)
class Fired:
    trigger: str
    key: Key
    action: str


class TriggerTable:
    def __init__(self, triggers: list[Trigger]) -> None:
        self._triggers = list(triggers)

    def evaluate(self, store: RegisterStore) -> list[Fired]:
        fired: list[Fired] = []
        for trigger in self._triggers:
            for key, state in store.states():
                if key[2] == trigger.class_ and state == trigger.state:
                    fired.append(
                        Fired(trigger=trigger.name, key=key, action=trigger.action)
                    )
        return sorted(fired, key=lambda f: (f.trigger, f.key))
