"""The mined non-user false-positive families (step 6j): forms mined from
specimens where a filer with no class position writes prose a loose EFTS query
hits. Each data record carries `naive_query_terms`, stamped in state beside the
non-position truth; no specimen places an instrument. Eras are per family."""

from __future__ import annotations

import json
import random

from derivative_user.apps.generator2.contracts import (
    Era,
    RiskClass,
    Specimen,
    StateRecord,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.paths import DATA_DIR

_DATA = DATA_DIR / "nonuser.json"
_FP_DATA = DATA_DIR / "falsepos.json"

# Template slots draw from the vocabularies under these aliases:
# the false-positive file's aliases, extended with this module's.
_VOCAB_ALIASES = {
    "year": "years",
    "quant": "quants",
    "pnl_term": "pnl_terms",
    "adjective": "title_adjectives",
    "noun": "title_nouns",
    "entity": "entities",
    "month": "months",
    "asu_number": "asu_numbers",
    "crypto_asset": "crypto_assets",
    "gen_hedge": "gen_hedge_terms",
    "exchange": "exchanges",
    "commodity": "commodities",
    "currency": "currencies",
    "index": "indices",
    "provision": "provisions",
}


def _load() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def _vocab() -> dict:
    vocab = dict(json.loads(_FP_DATA.read_text(encoding="utf-8"))["vocab"])
    vocab.update(_load()["vocab"])
    return vocab


def _records() -> tuple[dict, ...]:
    return tuple(_load()["families"])


NONUSER_FAMILIES = tuple(record["family"] for record in _records())


def family_record(family: str) -> dict:
    """One non-user family's data record, or raise."""
    for record in _records():
        if record["family"] == family:
            return record
    raise ValueError(
        f"unknown non-user family {family!r}; the inventory is {NONUSER_FAMILIES}"
    )


def _state(seed: int, era: Era, record: dict) -> StateRecord:
    # The target is a RiskClass value, or "ALL" for the cross-class guard shapes
    # of the tagger's exclusion batteries (step 6j, guard tranche): those forms
    # ground nothing in any class, and the stamp says so.
    target = record["target_class"]
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario={
            "arm": "false_positive",
            "fp_family": record["family"],
            "cleaner_target": (
                "loose EFTS phrase query (no cleaner); mined non-user form, step 6j"
            ),
            "detector": "naive_phrase_query",
            "truth": "no_position",
            "positions": {},
            "nonuser_form": True,
            "target_class": target,
            "naive_query_terms": list(record["naive_query_terms"]),
            "mined_source": record["source"],
        },
        instruments=(),
        exposure_counts={cls: 0 for cls in RiskClass},
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "arm": "false_positive"},
    )


def nonuser_specimen(family: str, seed: int, era: Era) -> Specimen:
    """Generate one non-user specimen of a family: templates, era availability and
    naive query terms are data; the seed selects deterministically. An unattested
    era is refused: a form does not generate outside its attesting eras."""
    record = family_record(family)
    if era.value not in record["eras"]:
        raise ValueError(
            f"non-user family {family!r} is not attested in era "
            f"{era.value!r}; its eras are {record['eras']}"
        )
    vocab = _vocab()
    rng = random.Random(seed)
    template = rng.choice(record["templates"])
    values = {slot: rng.choice(vocab[key]) for slot, key in _VOCAB_ALIASES.items()}
    text = template.format(**values)
    return Specimen(text=text, state=_state(seed, era, record))
