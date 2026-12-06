"""The tagger-cleaned false-positive family: forms a loose matcher fires on that
carry no position, generated deliberately with state records proving the
non-position truth. Seeds are the tagger's own cleaner targets and vocabularies;
templates are data. Every specimen places no instrument; proof is state, not prose."""

from __future__ import annotations

import json
import random

from derivative_user.apps.generator2 import atoms
from derivative_user.apps.generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
    Specimen,
    SpecimenRequest,
    StateRecord,
)
from derivative_user.apps.generator2.eras import register_version
from derivative_user.apps.generator2.generate import generate
from derivative_user.apps.generator2.inventory import pool_values
from derivative_user.apps.generator2.paths import DATA_DIR

_DATA = DATA_DIR / "falsepos.json"
_ATOMS = atoms.load_atoms()

# SEAM (step 5): era registers own the register version string.

# The tagger's G glue span: up to 5 intermediate words tolerated
# between an anchor and its instrument (prefiltered_lib `G`).
GLUE_TOLERANCE = 5

# Glue vocabulary: the carried derivatives_core VERB_LOOKAHEAD pool (step 6i, in
# data/pools.json via the clean_terms bridge). VERB_LOOKBEHIND fragments stay
# classification-side as regex machinery; only its two plain words carried.
_GLUE_WORDS = pool_values("derivatives_core", "VERB_LOOKAHEAD")

FP_FAMILIES = (
    "fp_contextual_year_title",
    "fp_contextual_year_maturity",
    "fp_contextual_quant_pnl",
    "fp_contextual_quant_debt",
    "fp_contextual_entity",
    "fp_non_derivative_warrant",
    "fp_non_derivative_convertible",
    "fp_sophisticated_target",
    "fp_generic_hedge",
    "fp_pnl_context",
    "fp_exemplar_no_trading",
    "fp_exemplar_immaterial",
    "fp_exemplar_terminated_history",
    "fp_exemplar_zero",
    "fp_exemplar_reference",
    "fp_loan_cap_floor",
    "fp_further_information",
    "fp_glue_span",
    "fp_refer_definition",
    "fp_refer_exhibit",
    "fp_creditdq_context",
    "fp_creditdq_trap",
    "fp_overlay_assets",
    "fp_sense_cap",
    "fp_sense_floor",
    "fp_sense_option",
    "fp_sense_call_put",
    "fp_sense_forward",
    "fp_sense_futures",
    "fp_sense_hedge",
    "fp_sense_lock",
    "fp_sense_swap",
    "fp_crypto_spot",
    "fp_crypto_mention",
    "fp_cftc_frame",
)

# The boil form set (lane 09's priced set, pricing/boil-families-export.json):
# every priced form carried as a distinct family. The one declined candidate
# (cand_pslra) is not carried — named here so the absence is a disposition.
BOIL_FAMILIES = (
    "boil_adopt_asu",
    "boil_adopt_pending",
    "boil_aoci_reclass_near",
    "boil_aoci_reclass_phrase",
    "boil_cap_fromtimetotime",
    "boil_cap_may_near",
    "boil_def_glossary",
    "boil_def_scope",
    "boil_doc_isda",
    "boil_doc_netting",
    "boil_fv_hierarchy",
    "boil_fv_methodology",
    "boil_fv_models",
    "boil_legal_deriv",
    "boil_pol_designation",
    "boil_pol_effectiveness",
    "boil_pol_ineffectiveness",
    "boil_pol_recognition",
    "boil_purpose_notrading",
    "boil_reg_cftc",
    "boil_std_815",
    "boil_std_cite_other",
    "boil_std_issuer",
    "boil_std_near",
    "boil_trans_133",
)

# Template slots draw from the data file's vocabularies under
# these aliases (the vocab keys are the plural inventory names;
# the slots are the singular forms templates use).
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
}


def _load() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def _state(
    seed: int, era: Era, family: str, extra: dict, cleaner_target: str
) -> StateRecord:
    counts = {cls: 0 for cls in RiskClass}
    return StateRecord(
        seed=seed,
        era=era,
        era_register_version=register_version(era),
        scenario={
            "arm": "false_positive",
            "fp_family": family,
            "cleaner_target": cleaner_target,
            "truth": "no_position",
            "positions": {},
            **extra,
        },
        instruments=(),
        exposure_counts=counts,
        exposure_map={cls: False for cls in RiskClass},
        realized_near_pairs=(),
        json_summary={"derivatives": [], "arm": "false_positive"},
    )


def _render(record: dict, data: dict, rng: random.Random) -> str:
    template = rng.choice(record["templates"])
    values = {
        slot: rng.choice(data["vocab"][key]) for slot, key in _VOCAB_ALIASES.items()
    }
    return template.format(**values)


def render_fp_atomic(
    record: atoms.AtomRecord,
    seed: int,
    era: Era,
    record_values: list | None = None,
) -> str:
    """Render one decomposed FP template in atomic mode (6n): the context answers
    first for atoms it owns (subject, era-pinned time atoms); other atoms draw from
    shared vocabularies. An ASU-number atom refuses a pre-2009 era."""
    if "asu_number" in record.slots and era in (Era.PRE2001, Era.FAS133):
        raise ValueError(
            f"{record.id}: ASU-number atom has no pre-2009 injection source"
        )
    data = _load()
    rng = random.Random(seed)
    context = atoms.AtomContext(
        subject=rng.choice(data["vocab"]["entities"]),
        year=atoms.era_year(era, rng),
        rng=rng,
        era=era,
        month=rng.choice(data["vocab"]["months"]),
    )

    def resolve(name: str, kind: str):
        value = context.resolve(name, kind)
        if value is not None:
            return value
        return rng.choice(data["vocab"][_VOCAB_ALIASES[name]])

    return atoms.render_skeleton(record.skeleton, resolve, record_values)


def fp_specimen(family: str, seed: int, era: Era, *, atomic: bool = False) -> Specimen:
    """Generate one false-positive specimen of a named family: templates and
    vocabularies are data, the seed selects deterministically; boil families use
    this entry. atomic=True renders decomposed templates only; fixed-text raises."""
    data = _load()
    record = next(
        (entry for entry in data["families"] if entry["family"] == family),
        None,
    )
    if record is None:
        raise ValueError(
            f"unknown FP family {family!r}; the inventory is "
            f"{FP_FAMILIES + BOIL_FAMILIES}"
        )
    rng = random.Random(seed)
    if atomic:
        decomposed = atoms.records_for(
            _ATOMS, status=atoms.DECOMPOSED, locator=f"fp:{family}:"
        )
        if not decomposed:
            raise ValueError(
                f"FP family {family!r} has no decomposed template; "
                "its templates are fixed text and atomic mode "
                "cannot draw it"
            )
        text = render_fp_atomic(rng.choice(decomposed), seed, era)
    else:
        text = _render(record, data, rng)
    state = _state(
        seed,
        era,
        family,
        {"detector": record["detector"]},
        record["cleaner_target"],
    )
    return Specimen(text=text, state=state)


def creditdq_specimen(
    seed: int, era: Era, host_class: RiskClass, *, trap: bool = False
) -> Specimen:
    """The creditdq context family over a named host book (M15): counterparty-context
    prose corroborates a host class's book, never cr evidence. State names the host
    and proves no cr position; the trap form cites it as protection, same truth."""
    family = "fp_creditdq_trap" if trap else "fp_creditdq_context"
    specimen = fp_specimen(family, seed, era)
    scenario = {
        **specimen.state.scenario,
        "host_class": host_class.value,
        "grounds_no_cr_position": True,
        "creditdq_form": "trap" if trap else "context",
    }
    state = StateRecord(
        seed=specimen.state.seed,
        era=specimen.state.era,
        era_register_version=specimen.state.era_register_version,
        scenario=scenario,
        instruments=specimen.state.instruments,
        exposure_counts=specimen.state.exposure_counts,
        exposure_map=specimen.state.exposure_map,
        realized_near_pairs=specimen.state.realized_near_pairs,
        json_summary=specimen.state.json_summary,
        gen_use=specimen.state.gen_use,
    )
    return Specimen(text=specimen.text, state=state)


def creditdq_host_specimen(
    seed: int, era: Era, host_class: RiskClass, *, trap: bool = False
) -> Specimen:
    """Creditdq prose riding a generated host book (F20): a document over the host's
    positions with context (or trap) prose appended; merged state is the host's plus
    creditdq facts. Prose adds no instrument, cr proves nothing; cr host refused."""
    if host_class is RiskClass.CR:
        raise ValueError(
            "the creditdq host book is another class's book; a cr "
            "host would make the no-cr claim unstateable from state"
        )
    family = "fp_creditdq_trap" if trap else "fp_creditdq_context"
    host = generate(
        SpecimenRequest(seed=seed, era=era, positions={host_class: PositionKind.HELD})
    )
    dq = fp_specimen(family, seed, era)
    scenario = {
        **host.state.scenario,
        "family": "creditdq_host_book",
        "fp_family": family,
        "host_class": host_class.value,
        "grounds_no_cr_position": True,
        "creditdq_form": "trap" if trap else "context",
        "host_document": "composed host book (generate)",
    }
    state = StateRecord(
        seed=host.state.seed,
        era=host.state.era,
        era_register_version=host.state.era_register_version,
        scenario=scenario,
        instruments=host.state.instruments,
        exposure_counts=host.state.exposure_counts,
        exposure_map=host.state.exposure_map,
        realized_near_pairs=host.state.realized_near_pairs,
        json_summary=host.state.json_summary,
        gen_use=host.state.gen_use,
    )
    return Specimen(text=f"{host.text} {dq.text}", state=state)


def glue_specimen(seed: int, era: Era, gap_words: int) -> Specimen:
    """A glue-configuration specimen: modal verb phrase and instrument term separated
    by exactly `gap_words` words, in tagger glue vocabulary — a possibility, not a
    position, at spans `G` tolerates (up to 5) and beyond. State carries the verdict."""
    if gap_words < 0:
        raise ValueError("gap_words must be non-negative")
    rng = random.Random(seed)
    offset = rng.randrange(len(_GLUE_WORDS))
    glue = [_GLUE_WORDS[(offset + i) % len(_GLUE_WORDS)] for i in range(gap_words)]
    tokens = (
        ["The", "Company", "may"]
        + glue
        + [
            "enter",
            "into",
            "interest",
            "rate",
            "swaps",
            "in",
            "the",
            "ordinary",
            "course.",
        ]
    )
    text = " ".join(tokens)
    state = _state(
        seed,
        era,
        "fp_glue_span",
        {
            "detector": None,
            "gap_words": gap_words,
            "glue_in_tolerance": gap_words <= GLUE_TOLERANCE,
            "glue_source": (
                "derivatives_core VERB_LOOKBEHIND / VERB_LOOKAHEAD; "
                "prefiltered_lib G span (up to 5 intermediate words)"
            ),
        },
        "derivatives_core glue configurations (G span)",
    )
    return Specimen(text=text, state=state)
