"""Completion authorizations.

A completion is an authorized act: a cell may be marked complete
only where an authorization row names it. Authorizations are granted
through the store seam and checked through it; there is no side
channel.
"""

from __future__ import annotations

from derivative_user.domain.register.store import Key, RegisterStore


class CompletionAuthorizer:
    def __init__(self, store: RegisterStore) -> None:
        self._store = store

    def grant(self, key: Key, *, granted_by: str) -> None:
        self._store.grant(key, granted_by)

    def may_complete(self, key: Key) -> bool:
        return self._store.authorized(key)

    def complete(self, key: Key) -> None:
        if not self.may_complete(key):
            raise PermissionError(f"no completion authorization for {key}")
        self._store.set_state(key, "done")
