"""The template populations of record for the Stage A run:
StructureTemplate records for the 36 sentence structures and
PopulationEntry records for the anchor sets, matrices, class
forms, and tree compositions the censuses disposition."""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.engine.families.twostage import (
    AnchorKind,
    Slot,
    SlotRole,
    StructureForm,
    StructureTemplate,
    SubjectClass,
    TemplateNode,
    YearComponent,
    YearRelation,
)

# A structure probe's NEAR width: the structures record fixes
# no numeric width (its window is the sentence); the node carries
# the widest priced window as the sentence-scope placeholder.
SENTENCE_WIDTH = 35


def _slot(name: str, kind: str, role: SlotRole) -> TemplateNode:
    return TemplateNode.slot_node(Slot(name, kind, role))


def _instrument() -> TemplateNode:
    return _slot("instrument", "instrument", SlotRole.INSTRUMENT)


def _anchor() -> TemplateNode:
    return _slot("anchor", "amount", SlotRole.ANCHOR)


def _subject_hit() -> TemplateNode:
    """The filing-level derivative-subject hit: the anchor leg
    of the dual-rule and separate-anchor-leg forms, named on
    their compositions."""
    return TemplateNode.term("derivative")


def _year() -> TemplateNode:
    return TemplateNode.year_compare(TemplateNode.term("year"), YearRelation.AT_LEAST)


def _probe(year: YearComponent, dual: bool = False) -> TemplateNode:
    near = TemplateNode.near(_instrument(), _anchor(), SENTENCE_WIDTH)
    children = [near]
    if dual:
        children.append(_subject_hit())
    if year is not YearComponent.ABSENT:
        children.append(_year())
    if len(children) == 1:
        return near
    return TemplateNode.and_(*children)


def _structure(
    tag: str,
    subject: SubjectClass,
    anchor: AnchorKind | None,
    year: YearComponent | None,
    form: StructureForm,
    disposition: str,
    probe: TemplateNode | None = None,
    reason: str = "",
) -> StructureEntry:
    return StructureEntry(
        template=StructureTemplate(
            tag=tag,
            subject_class=subject,
            anchor_kind=anchor,
            year=year,
            form=form,
            probe=probe,
            contingent_reason=reason,
        ),
        census_disposition=disposition,
    )


@dataclass(frozen=True, slots=True)
class StructureEntry:
    template: StructureTemplate
    census_disposition: str


def structures() -> tuple[StructureEntry, ...]:
    """The 36 structures: 30 sentence tags + ZERO + 5 views,
    dispositioned as census lane B dispositions them (11 clean,
    17 with-loss, 3 refuses, 5 views)."""
    rel, fut, ab = YearComponent.RELEVANT, YearComponent.FUTURE, YearComponent.ABSENT
    entries: list[StructureEntry] = []

    def add(entry: StructureEntry) -> None:
        entries.append(entry)

    # Tier 1.
    add(
        _structure(
            "AS_YEAR",
            SubjectClass.SPECIFIC,
            AnchorKind.DATE_STATE,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel),
        )
    )
    add(
        _structure(
            "MAT_FUT",
            SubjectClass.STRICT,
            AnchorKind.MATURITY,
            fut,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(fut),
        )
    )
    for tag, anchor in (
        ("MAT_FUT_NV", AnchorKind.VALUE_NOTIONAL),
        ("MAT_FUT_FV", AnchorKind.VALUE_FAIR),
        ("MAT_FUT_V", AnchorKind.VALUE_GENERIC),
    ):
        add(
            _structure(
                tag,
                SubjectClass.STRICT,
                anchor,
                fut,
                StructureForm.COMPOSITE,
                "lowers-with-loss (composite)",
                _probe(fut),
            )
        )
    add(
        _structure(
            "NVY",
            SubjectClass.ANY,
            AnchorKind.VALUE_NOTIONAL,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel),
        )
    )
    add(
        _structure(
            "FVY",
            SubjectClass.SPECIFIC,
            AnchorKind.VALUE_FAIR,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel),
        )
    )
    add(
        _structure(
            "VY",
            SubjectClass.SPECIFIC,
            AnchorKind.VALUE_GENERIC,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel),
        )
    )
    add(
        _structure(
            "TABLE",
            SubjectClass.ANY,
            None,
            None,
            StructureForm.CONTINGENT,
            "refuses (syntax)",
            None,
            "the tag fires off a structural token inserted by a "
            "table linearizer; EFTS cannot see table structure "
            "or the token",
        )
    )
    # Tier 1.5.
    add(
        _structure(
            "ACT_YEAR",
            SubjectClass.SPECIFIC,
            AnchorKind.USE_VERB,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel),
        )
    )
    for tag, anchor in (
        ("ACT_NV_YEAR", AnchorKind.VALUE_NOTIONAL),
        ("ACT_FV_YEAR", AnchorKind.VALUE_FAIR),
        ("ACT_V_YEAR", AnchorKind.VALUE_GENERIC),
    ):
        add(
            _structure(
                tag,
                SubjectClass.SPECIFIC,
                anchor,
                rel,
                StructureForm.COMPOSITE,
                "lowers-with-loss (composite)",
                _probe(rel),
            )
        )
    # Tier 2.
    add(
        _structure(
            "CONT_USE",
            SubjectClass.SPECIFIC,
            AnchorKind.USE_VERB,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab),
        )
    )
    add(
        _structure(
            "NVNY",
            SubjectClass.ANY,
            AnchorKind.VALUE_NOTIONAL,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab),
        )
    )
    add(
        _structure(
            "FVNY",
            SubjectClass.SPECIFIC,
            AnchorKind.VALUE_FAIR,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab),
        )
    )
    add(
        _structure(
            "VNY",
            SubjectClass.SPECIFIC,
            AnchorKind.VALUE_GENERIC,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab),
        )
    )
    add(
        _structure(
            "VAL_MODEL",
            SubjectClass.ANY,
            AnchorKind.MODEL,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            TemplateNode.and_(_slot("model names", "metric", SlotRole.ANCHOR), _subject_hit()),
        )
    )
    add(
        _structure(
            "ASAIY",
            SubjectClass.WEAK,
            AnchorKind.DATE_STATE,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel, dual=True),
        )
    )
    add(
        _structure(
            "MAT_AMB_FUT",
            SubjectClass.WEAK,
            AnchorKind.MATURITY,
            fut,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(fut, dual=True),
        )
    )
    add(
        _structure(
            "FVAIY",
            SubjectClass.WEAK,
            AnchorKind.VALUE_FAIR,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel, dual=True),
        )
    )
    add(
        _structure(
            "ACT_AMB_YEAR",
            SubjectClass.WEAK,
            AnchorKind.USE_VERB,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (year obligation)",
            _probe(rel, dual=True),
        )
    )
    add(
        _structure(
            "BS_LOC",
            SubjectClass.ANY,
            AnchorKind.LOCATION,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            TemplateNode.and_(_slot("location", "location", SlotRole.ANCHOR), _subject_hit()),
        )
    )
    # Tier 3.
    add(
        _structure(
            "ACT_GEN",
            SubjectClass.SPECIFIC,
            AnchorKind.USE_VERB,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab),
        )
    )
    add(
        _structure(
            "CONT_USE_AMB",
            SubjectClass.WEAK,
            AnchorKind.USE_VERB,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab, dual=True),
        )
    )
    add(
        _structure(
            "FVAINY",
            SubjectClass.WEAK,
            AnchorKind.VALUE_FAIR,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab, dual=True),
        )
    )
    # Tier 4.
    add(
        _structure(
            "PNL_REC",
            SubjectClass.ANY,
            None,
            None,
            StructureForm.CONTINGENT,
            "refuses (no source form)",
            None,
            "declared in the enum and consumed by FLOWDQ, but "
            "no checker in the source ever assigns it; there "
            "is no template to translate",
        )
    )
    add(
        _structure(
            "ACT_AMB_GEN",
            SubjectClass.WEAK,
            AnchorKind.USE_VERB,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            _probe(ab, dual=True),
        )
    )
    add(
        _structure(
            "REM_TERM",
            SubjectClass.ANY,
            AnchorKind.TERM,
            ab,
            StructureForm.DIRECT,
            "lowers-clean",
            TemplateNode.and_(_slot("term phrases", "clause", SlotRole.ANCHOR), _subject_hit()),
        )
    )
    add(
        _structure(
            "UNCAT",
            SubjectClass.ANY,
            None,
            None,
            StructureForm.CONTINGENT,
            "refuses (by definition)",
            None,
            "the fallback when no template matches; it has no "
            "template — in the algebra it is the complement "
            "set, a residue measure, not an emitted query",
        )
    )
    # ZERO.
    add(
        _structure(
            "ZERO",
            SubjectClass.ANY,
            AnchorKind.ZERO,
            rel,
            StructureForm.DIRECT,
            "lowers-with-loss (conflict flagged)",
            _probe(rel),
        )
    )
    # Views.
    for tag, members in (
        ("POSDQ", ("TABLE", "FVY", "VY", "AS_YEAR", "FVNY", "VNY", "NVNY", "NVY")),
        ("FLOWDQ", ("ACT_YEAR", "ACT_GEN", "PNL_REC")),
        ("MGMTDQ", ("CONT_USE", "CONT_USE_AMB")),
        ("MGMTD", ("CONT_USE", "CONT_USE_AMB")),
        ("CREDITDQ", ("CREDIT",)),
    ):
        probe = (
            TemplateNode.count_at_least(TemplateNode.term(members[0]), 1)
            if len(members) == 1
            else TemplateNode.or_(*(TemplateNode.term(member) for member in members))
        )
        add(
            _structure(
                tag,
                SubjectClass.ANY,
                None,
                None,
                StructureForm.VIEW,
                "lowers-clean (composition)",
                probe,
            )
        )
    return tuple(entries)


# View member defects and per-structure obligations the census
# names, keyed by tag.
STRUCTURE_OBLIGATIONS: dict[str, tuple[str, ...]] = {
    "POSDQ": (
        "member defect: TABLE enters only through step 4's "
        "table-row partition sets, never from leaves",
    ),
    "FLOWDQ": (
        "member defect: PNL_REC's member set is empty from this "
        "population (no source form); the view compiles carrying "
        "a member that cannot fire",
    ),
    "CREDITDQ": (
        "member dependency: CREDIT is a noise-side tag, not one "
        "of the 30 evidence tags; its set comes from the "
        "noise-side population, named here as a dependency",
    ),
    "MAT_FUT": (
        "forbidden link: a path whose maturity hop is a "
        "premature-termination form does not satisfy this chain "
        "(diverted to TERM in source)",
    ),
    "ZERO": (
        "the zero read is local: every extracted quantity in the "
        "sentence is zero — an amount-set property no leaf "
        "carries; the chain reads the amount set on the path",
        "forbidden link: a 'not zero' / 'non-zero' form adjacent "
        "to the zero hop breaks the path",
        "precondition: the reporting year must be known; the zero is read against it",
        "target constraint (R-B3 v2, the register's ruling over "
        "the structures record's promotion): a filer-stated zero "
        "is not non-use evidence — this composition may not "
        "target a NONUSE_* state on this evidence alone",
    ),
    "AS_YEAR": (
        "the year obligation is conditional: discharged without "
        "a year hop when the anchor is a current-state "
        "descriptor — that variant's phrase legs lower LOCKED "
        "(present-usage-word lock basis)",
    ),
}
