"""Trigger table: triggers as data rows over register state.
A row names a class, a required state, a companion-class state not
yet reached, and the firing action; evaluation is a pure store read
and the caller records any action it fires.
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
