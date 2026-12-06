"""The gen specimen family (step 6e, item E9; matrix M6).

Gen is the register's sixth class (register GENERIC-CLASS.md,
owner correction): derivative use attested in
present-use form but stated only generically — derivative
instruments named, no class language. Step 6a carried the truth
into the contracts as the `GenUse` state dimension; this module
is the specimen family over that dimension, in the four states
the register's gen vocabulary mirrors: held (present use at the
anchor), exited (in-year use, none at the anchor), inactive
(express generic non-use), and the dedesignated flag form (a
generic statement that designated hedges were discontinued
in-year).

The family's surface vocabulary is the gen family's own:
`gen_regex.py`'s GEN_DERIVATIVE_PATTERNS compounds (derivative
contracts / instruments / agreements / arrangements, hedging
instruments, derivative financial instruments, the embedded and
OTC compounds) plus old2's generic constructions, carried as
data (`generator2/data/genuse.json`). The max-munch rule binds
the family (M27): genericization replaces entire instrument
phrases, never partial ones — every term in the data is a whole
instrument phrase, and no template carries a class anchor, a
class-prefixed instrument, or a partial-phrase generic, so a gen
specimen's prose cannot bleed into a class row (R-B12's priced
failure mode). The state proves the separation: a gen specimen
places no class instrument, its exposure map is empty for every
class, and its truth stands on the `GenUse` dimension alone —
the named combination (five-class absence with generic present
use) is a state of its own, never merged into either side.
"""

from __future__ import annotations

import json
import random

from derivative_user.apps.generator2.contracts import (
    Era,
    GenUse,
    RiskClass,
    Specimen,
    StateRecord,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.paths import DATA_DIR

_DATA = DATA_DIR / "genuse.json"

GEN_FORMS = ("gen_held", "gen_exited", "gen_inactive", "gen_dedesignated")

# The register state each form mirrors (GENERIC-CLASS.md §2: the
# trio plus the DEDESIGNATED flag).
_GEN_STATES = {
    "gen_held": "active_ye",
    "gen_exited": "exited_ye",
    "gen_inactive": "inactive",
    "gen_dedesignated": "active_ye_dedesignated",
}

# Class anchor terms a gen specimen must never carry: a class
# anchor in the prose would resolve the generic statement to a
# class (R-B12), and the family's truth is that nothing resolves
# it. Construction-checked in the tests.
CLASS_ANCHOR_TERMS = (
    "interest rate",
    "foreign currency",
    "foreign exchange",
    "commodity",
    "credit default",
    "equity price",
    "share price",
)


def _load() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def gen_specimen(form: str, seed: int, era: Era) -> Specimen:
    """One gen specimen of a named form.

    The state record carries the `GenUse` dimension (present use
    at the anchor for the held and dedesignated forms; the
    exited and inactive forms carry the dimension with present
    use false, their truth stated in the scenario), no class
    instruments, and an empty exposure map for every class.
    """
    if form not in GEN_FORMS:
        raise ValueError(f"unknown gen form {form!r}; the set is {GEN_FORMS}")
    data = _load()
    rng = random.Random(seed)
    term = rng.choice(data["terms"])
    template = rng.choice(data["forms"][form])
    text = template.format(term=term)
    present_use = form in ("gen_held", "gen_dedesignated")
    scenario = {
        "family": "gen",
        "gen_form": form,
        "gen_state": _GEN_STATES[form],
        "generic_term": term,
        "positions": {},
    }
    if form == "gen_dedesignated":
        scenario["dedesignated"] = True
    state = StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario=scenario,
        instruments=(),
        exposure_counts={cls: 0 for cls in RiskClass},
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "family": "gen", "gen_form": form},
        gen_use=GenUse(present_use=present_use),
    )
    return Specimen(text=text, state=state)
