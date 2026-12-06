"""Persona seed population: company names drawn through the edgar
package. The population is the SEC company-tickers universe, loaded
once from bundled package data (offline, seeded); where the package is
absent, population functions raise and the draw uses synthetic parts."""

from __future__ import annotations

import json
import random
from functools import lru_cache

from derivative_user.apps.generator2.paths import DATA_DIR

_SLOTS = json.loads((DATA_DIR / "slots.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_population() -> tuple[dict, ...]:
    """The company-tickers universe via the edgar package: each record
    carries name, ticker, and CIK; the package serves its bundled
    parquet first, so the ordinary call makes no network request."""
    import edgar

    frame = edgar.get_company_tickers()
    population = []
    for record in frame.to_dict("records"):
        name = record.get("company")
        ticker = record.get("ticker")
        if name and ticker:
            population.append(
                {"name": str(name), "ticker": str(ticker), "cik": record.get("cik")}
            )
    if not population:
        raise ValueError("edgar company tickers population is empty")
    return tuple(population)


def population_size() -> int:
    return len(load_population())


def draw_company_name(rng: random.Random) -> str:
    """One seeded company name from the population, falling back to the
    synthetic name-parts composition when the edgar package is
    unavailable."""
    try:
        population = load_population()
    except Exception:
        parts = _SLOTS["company_names"]
        return (
            f"{rng.choice(parts['first'])} "
            f"{rng.choice(parts['second'])} "
            f"{rng.choice(parts['suffix'])}"
        )
    return rng.choice(population)["name"]
