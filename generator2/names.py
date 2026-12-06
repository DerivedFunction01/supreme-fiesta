"""Persona seed population: company names drawn through the edgar
package (step 6h, owner ruling).

The population is the SEC company-tickers universe as served by
the edgar package (EdgarTools): `edgar.get_company_tickers()`
resolves in the package's own priority order — first the bundled
`company_tickers.parquet` inside the installed package (instant,
offline), then the package's local downloaded data, then the live
SEC API. The generator's draw rides the first form: the population
is loaded once from the package's locally cached data and the
selection over it is the caller's seeded RNG, so a gate run is
deterministic and network-free as long as the package's bundled
data stands — which is the package's own offline guarantee.

The edgar package is a landing dependency (step 8): where it is
not installed, the draw falls back to the synthetic name-parts
composition in `data/slots.json`, and this module's population
functions raise. The fallback is an interim named here and in
`data/README.md`, not a silent substitution: the landed form
draws from the universe.
"""

from __future__ import annotations

import json
import random
from functools import lru_cache
from pathlib import Path

_SLOTS = json.loads(
    (Path(__file__).parent / "data" / "slots.json").read_text(encoding="utf-8")
)


@lru_cache(maxsize=1)
def load_population() -> tuple[dict, ...]:
    """The company-tickers universe via the edgar package.

    Each record carries the filer's name, ticker, and CIK. Loaded
    through `edgar.get_company_tickers()`; the package serves its
    bundled parquet first, so this call makes no network request
    in the ordinary (installed-package) form.
    """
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
    """One seeded company name from the population.

    Falls back to the synthetic name-parts composition when the
    edgar package is unavailable (the pre-landing interim named in
    this module's docstring).
    """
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
