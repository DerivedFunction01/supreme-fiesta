"""The names seam over the program's own EDGAR population (census S11).

Persona names draw from the population the program's own EDGAR
machinery publishes: the filing catalog snapshot's company profiles, restricted to the
registrants carrying a listing ticker, baked into the package as
data (data/entities/population.json) with the source snapshot and
its derivation in the file's envelope. The generator reads no other
repo at runtime, acquires nothing, and touches no network — and no
name crosses from a pattern list (the census §2 corruption class is
unrepresentable here: a name either resolves against the population
or does not load).
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache

from generator2 import entities, paths
from generator2.records import load_json

POPULATION_PATH = paths.ENTITIES_DIR / "population.json"


@dataclass(frozen=True)
class CompanyName:
    name: str
    ticker: str
    cik: int


def _rows() -> list[dict]:
    """The baked population rows. A population file that cannot be
    read is an unavailable population: ImportError is the signal the
    name-form validator (§7.4) prices for exactly that case."""
    try:
        data = load_json(POPULATION_PATH)
    except (OSError, ValueError) as exc:
        raise ImportError(f"baked EDGAR population unreadable: {exc}") from exc
    return list(data.get("records", []))


@lru_cache(maxsize=1)
def population() -> tuple[CompanyName, ...]:
    """The EDGAR company population, sorted by name: loader indexes
    are deterministic and no draw reads filesystem order."""
    companies = []
    for row in _rows():
        name = str(row.get("name") or "").strip()
        ticker = str(row.get("ticker") or "").strip()
        if not name or not ticker:
            continue
        companies.append(
            CompanyName(name=name, ticker=ticker, cik=int(row.get("cik") or 0))
        )
    return tuple(sorted(companies, key=lambda c: (c.name, c.ticker)))


def is_population_member(name: str) -> bool:
    """The membership check the name-form validator (§7.4) uses."""
    return any(c.name == name for c in population())


def draw(rng: random.Random) -> CompanyName:
    """A seeded population draw: same seed, same name."""
    return rng.choice(population())


def derive_ticker(name: str) -> str:
    """The surviving helper (Intent 4): the stock symbol derives from
    the name — initials of its capitalized words, at most five."""
    initials = [word[0] for word in name.split() if word[:1].isupper()]
    return "".join(initials).upper()[:5]


def override_for(name: str) -> entities.CompanyOverride | None:
    """A persona-pinned override, if one is recorded for this name."""
    for override in entities.load_company_overrides():
        if override.name == name:
            return override
    return None
