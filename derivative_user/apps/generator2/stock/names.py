"""The names seam over the program's own registrant population (census S11, §2): persona
names from the catalog snapshot's profiles of ticker-carrying registrants, baked in as
data (data/entities/population.parquet), snapshot and derivation in its envelope.
No other repo, network, or acquisition at runtime; names resolve or do not load.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache

from generator2 import paths
from generator2.records import load_dataset
from generator2.stock import entities

POPULATION_PATH = paths.ENTITIES_DIR / "population.parquet"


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
        data = load_dataset(POPULATION_PATH)
    except (OSError, ValueError) as exc:
        raise ImportError(f"baked registrant population unreadable: {exc}") from exc
    return list(data.get("records", []))


@lru_cache(maxsize=1)
def population() -> tuple[CompanyName, ...]:
    """The registrant company population, sorted by name: loader indexes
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
