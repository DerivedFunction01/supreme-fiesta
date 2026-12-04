"""The register store seam and its sqlite implementation.

State is a grid over (entity, year, class): each cell carries a
state label. Knowns are adjudicated facts keyed the same way. The
draw queue holds entity keys awaiting work, claimable in packets.
Counts are derived from the grid, never stored separately, so a
count cannot drift from the state it counts.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Protocol

DDL = """
CREATE TABLE IF NOT EXISTS states (
    entity TEXT NOT NULL,
    year INTEGER NOT NULL,
    class TEXT NOT NULL,
    state TEXT NOT NULL,
    PRIMARY KEY (entity, year, class)
);
CREATE TABLE IF NOT EXISTS knowns (
    entity TEXT NOT NULL,
    year INTEGER NOT NULL,
    class TEXT NOT NULL,
    fact TEXT NOT NULL,
    PRIMARY KEY (entity, year, class, fact)
);
CREATE TABLE IF NOT EXISTS draw_queue (
    entity TEXT NOT NULL,
    year INTEGER NOT NULL,
    class TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    PRIMARY KEY (entity, year, class)
);
CREATE TABLE IF NOT EXISTS authorizations (
    entity TEXT NOT NULL,
    year INTEGER NOT NULL,
    class TEXT NOT NULL,
    granted_by TEXT NOT NULL,
    PRIMARY KEY (entity, year, class)
);
"""

Key = tuple[str, int, str]


class RegisterStore(Protocol):
    """The seam every register operation runs against."""

    def set_state(self, key: Key, state: str) -> None: ...
    def get_state(self, key: Key) -> str | None: ...
    def states(self) -> list[tuple[Key, str]]: ...
    def record_known(self, key: Key, fact: str) -> None: ...
    def knowns(self, key: Key) -> list[str]: ...
    def enqueue(self, key: Key) -> None: ...
    def claim(self, *, packet: int, class_: str | None = None) -> list[Key]: ...
    def complete_claim(self, key: Key) -> None: ...
    def pending(self, *, class_: str | None = None) -> list[Key]: ...
    def grant(self, key: Key, granted_by: str) -> None: ...
    def authorized(self, key: Key) -> bool: ...


class SqliteRegisterStore:
    """RegisterStore over one sqlite database file (untracked)."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        if str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(self.path)
        self._con.executescript(DDL)
        self._con.commit()

    def close(self) -> None:
        self._con.close()

    def set_state(self, key: Key, state: str) -> None:
        self._con.execute(
            "INSERT OR REPLACE INTO states VALUES (?, ?, ?, ?)",
            (*key, state),
        )
        self._con.commit()

    def get_state(self, key: Key) -> str | None:
        row = self._con.execute(
            "SELECT state FROM states"
            " WHERE entity = ? AND year = ? AND class = ?",
            key,
        ).fetchone()
        return row[0] if row else None

    def states(self) -> list[tuple[Key, str]]:
        rows = self._con.execute(
            "SELECT entity, year, class, state FROM states"
            " ORDER BY entity, year, class"
        ).fetchall()
        return [((e, y, c), s) for e, y, c, s in rows]

    def record_known(self, key: Key, fact: str) -> None:
        self._con.execute(
            "INSERT OR IGNORE INTO knowns VALUES (?, ?, ?, ?)", (*key, fact)
        )
        self._con.commit()

    def knowns(self, key: Key) -> list[str]:
        rows = self._con.execute(
            "SELECT fact FROM knowns"
            " WHERE entity = ? AND year = ? AND class = ? ORDER BY fact",
            key,
        ).fetchall()
        return [r[0] for r in rows]

    def enqueue(self, key: Key) -> None:
        self._con.execute(
            "INSERT OR IGNORE INTO draw_queue VALUES (?, ?, ?, 'pending')", key
        )
        self._con.commit()

    def claim(self, *, packet: int, class_: str | None = None) -> list[Key]:
        """Claim up to packet pending keys, marking them claimed.

        The claim family's one mechanism: a packet of keys moves
        pending -> claimed atomically, so two claimers never draw
        the same key.
        """
        sql = "SELECT entity, year, class FROM draw_queue WHERE status = 'pending'"
        params: tuple[object, ...] = ()
        if class_ is not None:
            sql += " AND class = ?"
            params = (class_,)
        sql += " ORDER BY entity, year, class LIMIT ?"
        rows = self._con.execute(sql, (*params, packet)).fetchall()
        keys = [(e, y, c) for e, y, c in rows]
        self._con.executemany(
            "UPDATE draw_queue SET status = 'claimed'"
            " WHERE entity = ? AND year = ? AND class = ?",
            keys,
        )
        self._con.commit()
        return keys

    def complete_claim(self, key: Key) -> None:
        self._con.execute(
            "UPDATE draw_queue SET status = 'done'"
            " WHERE entity = ? AND year = ? AND class = ?",
            key,
        )
        self._con.commit()

    def pending(self, *, class_: str | None = None) -> list[Key]:
        sql = "SELECT entity, year, class FROM draw_queue WHERE status = 'pending'"
        params: tuple[object, ...] = ()
        if class_ is not None:
            sql += " AND class = ?"
            params = (class_,)
        sql += " ORDER BY entity, year, class"
        rows = self._con.execute(sql, params).fetchall()
        return [(e, y, c) for e, y, c in rows]

    def grant(self, key: Key, granted_by: str) -> None:
        self._con.execute(
            "INSERT OR REPLACE INTO authorizations VALUES (?, ?, ?, ?)",
            (*key, granted_by),
        )
        self._con.commit()

    def authorized(self, key: Key) -> bool:
        row = self._con.execute(
            "SELECT 1 FROM authorizations"
            " WHERE entity = ? AND year = ? AND class = ?",
            key,
        ).fetchone()
        return row is not None


def census(store: RegisterStore) -> dict[str, object]:
    """A full read census of register state, for seam proofs: the
    census before and after re-pointing a consumer at the seam must
    be identical."""
    states = store.states()
    knowns = {key: store.knowns(key) for key, _ in states}
    return {
        "states": states,
        "knowns": knowns,
        "pending": store.pending(),
    }
