"""The mined non-user false-positive families (plan step 6j).

The tagger-cleaned families in `derivative_user.apps.generator2.falsepos` cover the
forms a cleaner exists to strip. This module carries the other
half of the false-positive inventory: the forms mined from real
fixture specimens (the per-class mining records,
`census/mined-templates-{ir,fx,cp,cr,eq}.md`) in which a filer
who holds no position in a class nonetheless writes prose a
loose EFTS query hits — a bare class phrase search with no
conjunction discipline, of the kind the cascade prices. NPNS
elections over physical contracts, exchange-definitional prose,
crypto mention mass in risk factors, classification reasoning
that concludes equity treatment, loan-agreement senses of
"Credit Event", translation accounting, exposure stated with no
instrument anywhere: each is a family here, generated from the
mined templates' slotted forms.

The office is the control: when a loose query runs against
generated specimens, every hit it scores on one of these
specimens is provably a false positive from the specimen's state
record. Each family's data record therefore carries
`naive_query_terms` — the exact loose phrases its prose contains
— and the state record stamps them beside the non-position
truth, so the proof and the phrase that would hit travel
together. No specimen of this module places an instrument.

Era availability is set per family from the attesting specimens
(the mining records' era spreads, or the basis stated in the
record's `source`); a family refuses an era it is not attested
in, by construction and under test. A form attested only in the
offsetting era (the CECL-sense "credit event") does not generate
in pre2001.

The family registry is data (`generator2/data/nonuser.json`);
the shared vocabularies ride the false-positive data file's
vocab, extended by this module's own (exchanges, commodities,
currencies, indices, defeating provisions).

The guard tranche (step 6j extension) carries the shapes from
the tagger guard inventory's cross-check
(`census/tagger-guard-inventory.md`): the exclusion-battery
forms — safe-harbor legends, filing furniture, litigation and
bankruptcy prose, plan assets, modal and routine-use shapes,
non-derivative treatment statements, settlement mechanics, the
non-financial senses of "derivative" — that the tagger strips
before it classifies and that no earlier FP family carried.
Those records are stamped with the guard source and carry
`target_class: "ALL"`: the shape grounds nothing in any class.
Era availability for the tranche follows the shape's regime
(the LIBOR transition is an offsetting-era form; AOCI talk and
treatment statements belong to the designation regime); the
era-invariant batteries carry all four eras, as the tagger
applies them corpus-wide.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from derivative_user.apps.generator2.contracts import (
    Era,
    RiskClass,
    Specimen,
    StateRecord,
)
from derivative_user.apps.generator2.eras import register_version

_DATA = Path(__file__).parent / "data" / "nonuser.json"
_FP_DATA = Path(__file__).parent / "data" / "falsepos.json"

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
    # The target is a RiskClass value, or "ALL" for the
    # cross-class guard shapes of the tagger's exclusion
    # batteries (step 6j, guard tranche): those forms ground
    # nothing in any class, and the stamp says so.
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
    """Generate one non-user false-positive specimen of a family.

    The family's templates, era availability, and naive query
    terms are data; the seed selects among the templates
    deterministically. An era the family is not attested in is
    refused: era availability is set from the specimens, and a
    form does not generate outside the eras that attest it.
    """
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
