"""The claim family, on the register seam.
One intent, one mechanism: claim a packet of keys, run work over them,
deposit the outcome. The mechanism lives here; generated claim scripts
stay as run artifacts.
"""

from __future__ import annotations

from collections.abc import Callable

from derivative_user.domain.register.store import Key, RegisterStore


class ClaimRunner:
    def __init__(self, store: RegisterStore) -> None:
        self._store = store

    def claim(self, *, packet: int, class_: str | None = None) -> list[Key]:
        return self._store.claim(packet=packet, class_=class_)

    def run(
        self,
        *,
        packet: int,
        work: Callable[[Key], str],
        class_: str | None = None,
    ) -> list[Key]:
        """Claim a packet, run work per key, record the outcome.
        work returns each key's landing state; the claim completes and the state
        is set through the seam, so a census sees the run whole.
        """
        keys = self.claim(packet=packet, class_=class_)
        for key in keys:
            state = work(key)
            self._store.set_state(key, state)
            self._store.complete_claim(key)
        return keys
