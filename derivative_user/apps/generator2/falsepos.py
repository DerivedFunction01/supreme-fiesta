"""The tagger-cleaned false-positive family (plan step 4, amended).

The acct-cik tagger cleans text before it classifies, because a
loose matcher fires on forms that carry no position: a year riding
on a debt title beside a derivative term, a P&L quant beside one, a
warrant issued as financing compensation, a generic hedge mention.
EFTS has no cleaner. A loose cascade query therefore captures
exactly those forms, and whether that capture is a false positive
can only be priced against specimens whose truth is known — so
this module generates the cleaned forms deliberately, each with a
state record proving the non-position truth.

Seeds are the tagger's own (acct-cik `main/database_filter/defs/`):
`prefiltered_lib.MinimalTextCleaner`'s targets, the
`is_pnl` / `is_sophisticated_target` / `is_warrant_target` /
`is_convertible_target` vocabularies, the `NoiseReason` /
`EvidenceReason` exemplar forms, and the glue configurations of
`derivatives_core` (`VERB_LOOKBEHIND`, `VERB_LOOKAHEAD`, and the
`G` glue span of up to 5 intermediate words). Two families seed
from the older `TextCleaner` (`main/old/database_filter/
text_cleaner.py`) where its targets are unique to it: loan
cap/floor features and further-information statements. Templates
and vocabularies are data (`generator2/data/falsepos.json`); the
family generators are this module.

Every FP specimen places no instrument. Its state record carries
the family, the cleaner target (or detector) it seeds from, and
the truth it proves, in the scenario source — the proof is the
state, never a prose read.

Step-6e additions, same discipline: the boil form set (lane 09's
priced set, matrix M14) carried as distinct families — boilerplate
is manufactured prose whose derivative content is the form
itself, never a position; the refer family (M4: definition
boilerplate and navigational references, from the tagger's
`refer.py`); the creditdq context family and its trap form (M15:
counterparty-context prose over a host book, proving no cr
position, including the form that cites the context as if it
were credit evidence); overlay assets (M16: client positions in
firm prose); the per-base false-friend senses (M24: cap, floor,
option, call/put, forward, futures, hedge, lock, swap in their
non-derivative senses); and the crypto non-use forms (M7: spot
holdings and mention mass, which ground nothing under R-B14).

Step 6i closes the step-4 naming on this module's own seed set:
the `GEN_HEDGES` term set — located then as a set but not
transcribed — is a compiled pattern in `defs/gen_regex.py`
denoting the generic hedge designation phrases (net investment /
fair value / cash flow hedges, hedges of net investments); its
denotation is transcribed in full as the `gen_hedge_terms`
vocabulary, and `fp_generic_hedge` draws it. The glue draw
likewise reads the carried pool inventory (`data/pools.json`)
instead of a hand-rendered tuple.

The CFTC-frame family (`fp_cftc_frame`, step 6g) is this module's
form of register R-B11's non-grounding side: commodity futures
named only in the regulatory frame — registration, clearing,
exchange membership — where the filer states no stance as a
party and grounds no CP position. It is an FP family, not a
mention family, because its truth is the same proved
non-position, and it is distinct from `boil_reg_cftc` (standards
citation boilerplate): the frame prose describes the firm's own
regulatory posture toward the futures market.
"""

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

# Glue vocabulary: the carried derivatives_core VERB_LOOKAHEAD
# pool (step 6i — the pool inventory stands in data/pools.json,
# crossed through the clean_terms bridge; the bridge's forms are
# the carried forms). The VERB_LOOKBEHIND fragments are regex
# machinery and stay classification-side under the port map;
# only its two plain words carried, and the lookahead set is the
# glue draw.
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

# The boil form set (lane 09's priced set, exported as
# pricing/boil-families-export.json): every priced form carried as
# a distinct family. The set's one declined candidate (cand_pslra,
# pass-2 pricing: mass on both sides) is not carried — it was
# declined into the set by its own pricing, named here so the
# absence is a disposition, not an omission.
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
    """Render one decomposed FP template in atomic mode (step 6n).

    The specimen context answers first for the atoms it owns —
    the subject, and the time atoms pinned to the specimen's era
    (the whole-template form draws its years from a flat list, so
    a pre-2001 specimen can carry a 2025 date; atomic mode cannot)
    — and every other atom draws from the family's shared
    vocabularies, as the whole-template form draws them.

    A template carrying an ASU-number atom refuses a pre-2009
    era: the ASU numbering begins in 2009, so an earlier
    specimen's state has no such atom to inject.
    """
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
    """Generate one false-positive specimen of a named family.

    The family's templates and the shared vocabularies are data;
    the seed selects among them deterministically. The boil
    families (`BOIL_FAMILIES`) generate through this same entry:
    boilerplate is an FP form, its truth the same non-position.

    With `atomic=True`, the draw is restricted to the family's
    decomposed templates and renders their recorded atom
    skeletons (step 6n); a family whose templates are all fixed
    text has no atomic draw and raises, naming the family — its
    whole-template form stands.
    """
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
    """The creditdq context family over a named host book (M15).

    Counterparty-context prose — collateral, netting, ISDA and
    credit-support documentation, contingent features, downgrade
    triggers — is corroboration over a host class's book and never
    cr evidence (FEATURES `creditdq.context`, priced by
    elimination). The specimen's state names the host class the
    prose rides on and proves the prose grounds no cr position:
    no instrument is placed in any class, cr least of all. The
    trap form cites the same context as if it were the firm's
    credit protection position; the state proves the same truth,
    and the scenario names the form a trap so the pair prices the
    distinction. `creditdq_host_specimen` rides the same prose on
    an actual generated host book (F20); this constructor is the
    named-host form.
    """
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
    """The creditdq prose riding an actual generated host book (F20).

    The integration the context family's constructor names as
    the composer's seam, built: a composed document over the
    host class's held positions, with the creditdq context (or
    trap) prose appended. The merged state is the host book's
    state — its instruments, its counts — extended with the
    creditdq scenario facts. The prose adds no instrument in
    any class: the host class proves its position from its own
    book, and cr proves nothing, which is the family's priced
    truth on a real book instead of a named one. A cr host is
    refused: over a cr book the no-cr claim could not be stated
    from state, and the family's form is context over another
    class's book.
    """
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
    """A glue-configuration FP specimen: a modal verb phrase and an
    instrument term separated by exactly `gap_words` intermediate
    words, in the tagger's glue vocabulary.

    The form states a possibility, not a position ("may ... enter
    into interest rate swaps"), at spans the tagger's `G` glue
    tolerates (up to 5) and beyond it. The state record carries the
    gap and the tolerance verdict from construction.
    """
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
