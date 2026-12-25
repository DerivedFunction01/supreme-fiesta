"""The proof batch store caps itself from the caller's disk
term. Extracted from tests/engine/test_pqfire_disk_limit.py,
whose remaining tests serve the live pqfire machinery."""

from __future__ import annotations

from derivative_user.engine.pqfire_base import _limit_bytes
from derivative_user.engine.pqfire_sql import SQL_TEMP_FRACTION


def _temp_cap(con) -> int:
    value = con.execute(
        "SELECT value FROM duckdb_settings() WHERE name = 'max_temp_directory_size'"
    ).fetchone()[0]
    return _limit_bytes(value)


def test_proof_build_batch_caps_its_store_from_the_term():
    from derivative_user.engine.families.proof import proof

    store = proof.build_batch([], {}, disk_limit="1GiB")
    try:
        assert _temp_cap(store.cache._con) == (1 << 30) // SQL_TEMP_FRACTION
    finally:
        store.close()
