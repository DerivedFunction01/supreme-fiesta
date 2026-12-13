"""The job's disk term, read once for every connect in the
fire path: the byte parser, the required-term check, and the
temp-cap sub-term. A connect that is not supplied the term
does not fall back to a free-disk face: the term is required,
and every DuckDB connection a run opens (the engine's main
connection, the SQL store, the proof and bakeoff stores)
takes its temp cap from this one helper."""

from __future__ import annotations

# A connection's temp allowance as a divisor of the job's
# disk term: its spill is one consumer of the run's priced
# footprint, never a free-disk percentage face.
TEMP_CAP_DIVISOR = 4

_LIMIT_UNITS = {
    "b": 1,
    "kb": 1000,
    "mb": 1000**2,
    "gb": 1000**3,
    "tb": 1000**4,
    "kib": 1 << 10,
    "mib": 1 << 20,
    "gib": 1 << 30,
    "tib": 1 << 40,
}


def limit_bytes(value: str) -> int:
    """Parse a stated limit ('64MB', '1GiB', a bare byte
    count) to bytes."""
    text = str(value).strip().lower().replace(" ", "")
    for unit in sorted(_LIMIT_UNITS, key=len, reverse=True):
        if text.endswith(unit):
            return int(float(text[: -len(unit)]) * _LIMIT_UNITS[unit])
    return int(float(text))


def require_disk_bytes(disk_limit: str | None) -> int:
    """The job's disk term in bytes. The term is required:
    an unsupplied or empty term is a construction error,
    never a silent uncapped face."""
    if disk_limit is None or not str(disk_limit).strip():
        raise ValueError("the job's disk_limit term is required")
    disk_bytes = limit_bytes(disk_limit)
    if disk_bytes <= 0:
        raise ValueError(f"the job's disk_limit term is not positive: {disk_limit!r}")
    return disk_bytes


def temp_cap_bytes(disk_limit: str | None, divisor: int = TEMP_CAP_DIVISOR) -> int:
    """One connection's temp allowance as a sub-term of the
    job's disk term."""
    return require_disk_bytes(disk_limit) // divisor


def apply_temp_cap(con, disk_limit: str | None, divisor: int = TEMP_CAP_DIVISOR) -> int:
    """Set a DuckDB connection's max_temp_directory_size from
    the job's disk term; returns the cap in bytes."""
    cap = temp_cap_bytes(disk_limit, divisor)
    con.execute("SET max_temp_directory_size = ?", [f"{cap}B"])
    return cap
