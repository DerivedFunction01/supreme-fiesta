"""Compatibility helpers ported from master families.chainspec for finalized."""

from __future__ import annotations

from collections.abc import Mapping

from derivative_user.engine.families.chainspec import ChainError, SetKind


class ValidatedSlotSets(dict):
    """Pre-validated mapping of slot_name -> frozenset of spans/docs."""

    __slots__ = ()

    def __init__(
        self, sets: Mapping[str, frozenset], kinds: Mapping[str, SetKind] | None = None
    ) -> None:
        super().__init__(sets)
        for name, vals in self.items():
            if not isinstance(vals, frozenset):
                raise ChainError(f"slot set {name!r} must be a frozenset")
            kind = kinds.get(name, SetKind.SPANS) if kinds else SetKind.SPANS
            if kind is SetKind.DOCUMENTS:
                for member in vals:
                    if not isinstance(member, str):
                        raise ChainError(
                            f"slot set {name!r} holds documents, got {member!r}"
                        )
            else:
                for member in vals:
                    if not (isinstance(member, tuple) and len(member) == 3):
                        raise ChainError(
                            f"slot set {name!r} holds spans, got {member!r}"
                        )
