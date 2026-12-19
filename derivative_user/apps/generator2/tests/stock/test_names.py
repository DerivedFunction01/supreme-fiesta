"""Names seam over the program's filings population (census S11, §7.4):
snapshot 91a826d83fc79d1e company_profiles, ticker listings only,
baked at data/entities/population.parquet: 10,439 rows, 8,032 registrants."""

from __future__ import annotations

import random

from generator2.records import load_dataset
from generator2.stock import names

# Count of record: ticker-carrying listings of snapshot 91a826d83fc79d1e's
# company_profiles, one row per (name, ticker, cik); re-bake moves pin+envelope.
POPULATION_COUNT = 10439


def test_population_is_real_and_sorted() -> None:
    pop = names.population()
    assert len(pop) == POPULATION_COUNT
    assert [c.name for c in pop] == sorted(c.name for c in pop)
    assert all(c.name and c.ticker for c in pop)


def test_population_matches_its_baked_envelope() -> None:
    envelope = load_dataset(names.POPULATION_PATH)["population"]
    assert envelope["snapshot"] == "91a826d83fc79d1e"
    assert envelope["count"] == len(names.population())


def test_population_membership() -> None:
    member = names.population()[0]
    assert names.is_population_member(member.name)
    # The census §2 damage specimen is not a population member.
    assert not names.is_population_member("Goldmans+Sach")
    assert not names.is_population_member("Banks+ofs+America")


def test_draws_are_seeded_deterministic() -> None:
    first = names.draw(random.Random(42))
    second = names.draw(random.Random(42))
    assert first == second


def test_ticker_derives_from_the_name() -> None:
    assert names.derive_ticker("Goldman Sachs") == "GS"
    assert names.derive_ticker("Example Manufacturing Co") == "EMC"
