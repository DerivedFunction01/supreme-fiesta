"""The template populations of record for the Stage A run.

Transcribes census lanes B and C's populations into the forms
the lowering consumes: StructureTemplate records for the 36
sentence structures (their probe forms from the structures
record, their year components carried INSIDE the probe as
YEAR_COMPARE nodes — the F1 amendment's consumption), and
PopulationEntry records for the anchor sets, matrices, class
forms, and tree compositions the censuses disposition.

Where a census prices a family rather than a form, the entry
is grouped and carries the family's count; the step record
reconciles on those counts. Where a form's text stands only in
a pricing record this transcription does not carry (the EQ
pass-1 phrase texts), the entry is material-only, named by its
form id — the compiler does not invent a text.
"""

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

T = TemplateNode

# A structure probe's NEAR width: the structures record fixes
# no numeric width (its window is the sentence); the node
# carries the widest priced window as the sentence-scope
# placeholder, and a structure probe never emits a leaf width —
# it lowers to a probe composition over operand sets.
SENTENCE_WIDTH = 35


def _slot(name: str, kind: str, role: SlotRole) -> TemplateNode:
    return T.slot_node(Slot(name, kind, role))


def _instrument() -> TemplateNode:
    return _slot("instrument", "instrument", SlotRole.INSTRUMENT)


def _anchor() -> TemplateNode:
    return _slot("anchor", "amount", SlotRole.ANCHOR)


def _subject_hit() -> TemplateNode:
    """The filing-level derivative-subject hit: the anchor leg
    of the dual-rule and separate-anchor-leg forms, named on
    their compositions."""
    return T.term("derivative")


def _year() -> TemplateNode:
    return T.year_compare(T.term("year"), YearRelation.AT_LEAST)


def _probe(year: YearComponent, dual: bool = False) -> TemplateNode:
    near = T.near(_instrument(), _anchor(), SENTENCE_WIDTH)
    children = [near]
    if dual:
        children.append(_subject_hit())
    if year is not YearComponent.ABSENT:
        children.append(_year())
    if len(children) == 1:
        return near
    return T.and_(*children)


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
            T.and_(_slot("model names", "metric", SlotRole.ANCHOR), _subject_hit()),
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
            T.and_(_slot("location", "location", SlotRole.ANCHOR), _subject_hit()),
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
            T.and_(_slot("term phrases", "clause", SlotRole.ANCHOR), _subject_hit()),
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
            T.count_at_least(T.term(members[0]), 1)
            if len(members) == 1
            else T.or_(*(T.term(member) for member in members))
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


@dataclass(frozen=True, slots=True)
class PopulationEntry:
    """One censused form beyond the battery and the structures:
    a node to lower, material to carry as a named set, or a
    named refusal/gap. Grouped entries carry their census count."""

    name: str
    cls: str
    census_disposition: str
    node: TemplateNode | None = None
    substitutions: tuple[dict[str, TemplateNode], ...] = ()
    material: tuple[str, ...] = ()
    material_kind: str = ""
    refusal_fact: str | None = None
    refusal_detail: str = ""
    obligations: tuple[str, ...] = ()
    count: int = 1


def _instrument_slot() -> TemplateNode:
    return T.slot_node(
        Slot("instrument", "instrument", SlotRole.INSTRUMENT, binds="instrument")
    )


def ir_anchor_set() -> tuple[PopulationEntry, ...]:
    entries: list[PopulationEntry] = []
    slot = _instrument_slot()
    for anchor in ("notional", "designated", "outstanding"):
        for width in (20, 35):
            entries.append(
                PopulationEntry(
                    name=f"ir.anchor.{anchor}@{width}",
                    cls="ir",
                    census_disposition="lowers-clean",
                    node=T.near(slot, T.term(anchor), width),
                    substitutions=(
                        {"instrument": T.term("swap")},
                        {"instrument": T.term("swaps")},
                    ),
                )
            )
    for width in (20, 35):
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.fair_value@{width}",
                cls="ir",
                census_disposition="lowers-with-loss",
                node=T.near(slot, T.phrase("fair value"), width),
                substitutions=(
                    {"instrument": T.term("swap")},
                    {"instrument": T.term("swaps")},
                ),
                obligations=(
                    "phrase position unbound at document level "
                    "(Stage B sentence-scope binding)",
                ),
            )
        )
    probes20 = (
        T.near(T.term("swap"), T.term("notional"), 20),
        T.near(T.term("swap"), T.term("designated"), 20),
        T.near(T.term("swap"), T.term("outstanding"), 20),
        T.near(T.term("swap"), T.phrase("fair value"), 20),
    )
    probes35 = tuple(T.near(p.children[0], p.children[1], 35) for p in probes20)
    for width, probes in ((20, probes20), (35, probes35)):
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.any@{width}",
                cls="ir",
                census_disposition="lowers-clean (composition)",
                node=T.or_(*probes),
            )
        )
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.ge2@{width}",
                cls="ir",
                census_disposition="lowers-clean (composition)",
                node=T.count_distinct(list(probes), 2),
                obligations=(
                    "verdict tier: the >=2-anchor gate (panel fp 0 "
                    "at width 20) — distinctness pinned by the F2 "
                    "form in the contracts and the CountDistinct "
                    "arm in the evaluator",
                ),
            )
        )
    for family, phrase in (
        ("callable", "callable swap"),
        ("cms", "constant maturity swap"),
    ):
        entries.append(
            PopulationEntry(
                name=f"ir.draw.{family}",
                cls="ir",
                census_disposition="lowers-with-loss (draw family)",
                node=T.near(slot, T.term("notional"), 20),
                substitutions=({"instrument": T.phrase(phrase)},),
                obligations=(
                    "population form: zero register gold — a draw "
                    "source, not a detector; the quoted instrument "
                    "phrase lowers by the standing re-expression",
                ),
            )
        )
    entries.append(
        PopulationEntry(
            name="ir.exited-cell",
            cls="ir",
            census_disposition="detector gap",
            refusal_fact="detector-gap",
            refusal_detail=(
                "no anchor or combination priced an EXITED "
                "separation in passes 1-3; the cell stands as a "
                "gap with its source named, not papered over "
                "with a spotter"
            ),
        )
    )
    entries.append(
        PopulationEntry(
            name="ir.verb-family",
            cls="ir",
            census_disposition="lowers-with-loss",
            node=T.near(T.phrase("entered into"), slot, 35),
            substitutions=({"instrument": T.term("swap")},),
            obligations=(
                "the NEAR(35) proximity rides as a Stage B "
                "NearJoin obligation over the phrase and "
                "instrument span sets; the anchor leg is the IR "
                "instrument token set — the prefix alone does not "
                "anchor (927 docs, P .439 without the composition)",
                "negation is a forbidden link by construction: a "
                "negator between subject and verb puts the span "
                "outside the phrase set, so no negated statement "
                "satisfies the path",
                "era split unpriced in the record for this "
                "family: carried unpriced across eras, not as "
                "all-era",
            ),
            count=16,
        )
    )
    return tuple(entries)


def cp_population() -> tuple[PopulationEntry, ...]:
    slot = T.slot_node(
        Slot("specific", "instrument", SlotRole.INSTRUMENT, binds="specific")
    )
    return (
        PopulationEntry(
            name="cp.matrix.single-token",
            cls="cp",
            census_disposition="lowers-clean (70 cells)",
            node=T.near(slot, T.term("swaps"), 15),
            substitutions=({"specific": T.term("gold")},),
            obligations=(
                "representative draw lowered; the family's form "
                "is the bare NEAR at width 15 for every "
                "single-token specific x suffix cell",
                "cotton's 5 cells lower clean in form and stand "
                "as unpriced candidates (no price yet)",
                "era price: in the ASU era no suffix form spots "
                "CP at any width — ASU cells price as draw "
                "sources, not detectors",
            ),
            count=70,
        ),
        PopulationEntry(
            name="cp.matrix.multi-token",
            cls="cp",
            census_disposition="lowers-with-loss (15 cells)",
            node=T.near(T.phrase("crude oil"), T.term("swaps"), 15),
            obligations=(
                "the flat cascade: phrase leg + bare suffix NEAR "
                "under AND — the phrase cannot sit inside NEAR",
            ),
            count=15,
        ),
        PopulationEntry(
            name="cp.pooled-anchors",
            cls="cp",
            census_disposition="lowers-clean",
            node=T.near(T.term("gold"), T.term("swaps"), 8),
            obligations=(
                "the family: specific/related x {swaps, "
                "contracts, instruments} at widths 8/20 — "
                "representative form lowered; specifics context "
                "uniformly stronger than related-words context at "
                "the same width",
            ),
            count=12,
        ),
        PopulationEntry(
            name="cp.prefix-family",
            cls="cp",
            census_disposition="lowers-with-loss, adoption-gated",
            node=T.and_(
                T.phrase("enter into"),
                T.near(T.term("gold"), T.term("swaps"), 15),
            ),
            obligations=(
                "no prefixed CP count stands in the counted "
                "master: the family is unmeasured on EFTS and "
                "the re-expression is the priced candidate whose "
                "adoption is the register's act",
                "permissive forms ('may use', 'may enter into') "
                "are excluded from the prefix inventory — as "
                "standalone forms they are modal-only and refuse "
                "unanchored",
            ),
        ),
        PopulationEntry(
            name="cp.options-anchor",
            cls="cp",
            census_disposition="lowers-with-loss",
            node=T.near(T.term("gold"), T.term("options"), 8),
            obligations=(
                "second join: a hedging/derivative anchor within "
                "20 of the option form — a Stage B NearJoin "
                "obligation (agriculture+metals P 1.000 / R .081; "
                "the second join lifts metals .750 -> 1.000)",
            ),
        ),
        PopulationEntry(
            name="cp.mechanism-vocabulary",
            cls="cp",
            census_disposition="refuses (unanchored) standalone",
            refusal_fact="anchor-missing",
            refusal_detail=(
                "strike, exotic, barrier, knock-in/out, lookback, "
                "asian: no derivative-core or class leg of its "
                "own (standalone P .411, never spots CP alone); "
                "it compiles only as a context leg inside the "
                "options composition, whose anchor leg is the "
                "specific"
            ),
            material=(
                "token(strike)",
                "token(barrier)",
                "token(lookback)",
                "token(asian)",
            ),
            material_kind="context-leg",
        ),
        PopulationEntry(
            name="cp.bare-form-anchors",
            cls="cp",
            census_disposition="lowers-with-loss / lowers-clean (family)",
            material=(
                "phrase(futures contracts)",
                "phrase(forward contracts)",
            ),
            material_kind="bare-form-anchor",
            obligations=(
                "futures stance form: target FUTURES_STANCE "
                "(R-B11) — the stance split is a chain read; the "
                "raw futures phrase (P .679) is not the detector "
                "against the stance form's .875",
                "pre-2001 count anchors (COUNT over battery hit "
                "sets, T>=6 -> P .721 / R 1.000) and the 38-form "
                "pre-2001 extraction shortlist (union P .842 / "
                "R .941) are evaluation forms and era-bound "
                "phrase sets, carried with the family",
                "designation language: FAS 133 onward only (the "
                "IR designated era bound, carried identically)",
            ),
        ),
        PopulationEntry(
            name="cp.negative-anchors",
            cls="cp",
            census_disposition="refuses (priced)",
            node=T.term("contracts"),
            obligations=(
                "bare suffixes collapse after pre-2001 "
                "(instruments P .297, contracts .296, swaps "
                ".393; ASU-era .027/.027/.000): a leaf on a bare "
                "suffix is a leaf on the FP mass; the generic "
                "nouns additionally carry no derivative leg in "
                "bare form — both grounds named",
            ),
        ),
    )


def fx_population() -> tuple[PopulationEntry, ...]:
    family_probes = (
        T.and_(T.term("currency"), T.term("forward")),
        T.and_(T.term("currency"), T.term("option")),
        T.and_(T.phrase("foreign exchange"), T.term("swap")),
        T.and_(T.phrase("foreign currency"), T.term("forward")),
    )
    return (
        PopulationEntry(
            name="fx.gate.ge2@35",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=T.count_distinct(list(family_probes), 2),
            obligations=(
                "the gate is carrier AND this count: the "
                "carrier set is the battery's fx leaf set "
                "(lowers-clean as a leaf set, recall-complete on "
                "both fixture bases); verdict tier P .960 / "
                "R .906, INACTIVE 0/116",
            ),
        ),
        PopulationEntry(
            name="fx.gate.ge2@20",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=T.count_distinct(list(family_probes), 2),
            obligations=(
                "carrier AND this count at width 20: P .956 / "
                "R .811 (the probes' widths are the family "
                "forms'; the gate's priced width rides the "
                "firing plan's data, F4)",
            ),
        ),
        PopulationEntry(
            name="fx.gate.any@20",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=T.or_(*family_probes),
            obligations=(
                "carrier AND any-anchor at width 20: recall tier, P .944 / R .962",
            ),
        ),
        PopulationEntry(
            name="fx.gate.pre2001",
            cls="fx",
            census_disposition="refuses (priced), pre-2001",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "the same gates refuse pre-2001 on price: >=2 "
                "@35 keeps only 18/30 ACTIVE, any-anchor @20 "
                "19/30; the FAS 133 designation vocabulary the "
                "gates lean on does not exist in that era — the "
                "pre-2001 gated cell is a named detection-matrix "
                "gap (carrier-only stands)"
            ),
            count=2,
        ),
        PopulationEntry(
            name="fx.exchange-family",
            cls="fx",
            census_disposition="refuses (priced) as evidence",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "the exchange-family union re-prices post-2001 "
                "at P .402, firing 65/116 INACTIVE — the tree's "
                "largest false mass; carried as context "
                "vocabulary, never emitted evidence"
            ),
            material=("phrase(foreign exchange)",),
            material_kind="context-set",
        ),
        PopulationEntry(
            name="fx.survivor.forward-foreign",
            cls="fx",
            census_disposition="lowers-clean",
            node=T.phrase("forward foreign"),
        ),
        PopulationEntry(
            name="fx.survivor.exchange-contracts",
            cls="fx",
            census_disposition="lowers-clean (census); see step record",
            node=T.phrase("exchange contracts"),
        ),
        PopulationEntry(
            name="fx.generic.forward-contracts",
            cls="fx",
            census_disposition="refuses (priced) as a verdict form",
            node=T.phrase("forward contracts"),
            obligations=(
                "R-B12: generic forms are inputs to combinations, "
                "full stop — never a standalone verdict query; "
                "inside a combination its anchor leg is the "
                "currency-context set (P .656/.435 bare across eras)",
            ),
        ),
        PopulationEntry(
            name="fx.generic.futures-contracts",
            cls="fx",
            census_disposition="refuses (priced) as a verdict form",
            node=T.phrase("futures contracts"),
            obligations=(
                "R-B12: input to combinations only (P .462/.211 bare across eras)",
            ),
        ),
        PopulationEntry(
            name="fx.specifics-conjunction",
            cls="fx",
            census_disposition="lowers-clean (conjunction form)",
            node=T.near(T.term("euro"), T.term("hedging"), 20),
            obligations=(
                "the 12 currency specifics' compiled form is "
                "the conjunction only: specifics NEAR(20) "
                "hedging/derivative (P .844 post-2001), whose "
                "anchor leg is the hedging/derivative leg; the "
                "bare specifics union is a draw specification "
                "that would refuse unanchored as an emitted query",
            ),
            count=12,
        ),
        PopulationEntry(
            name="fx.exited-gap",
            cls="fx",
            census_disposition="named gap",
            refusal_fact="detector-gap",
            refusal_detail=(
                "the carrier fires both post-2001 EXITED "
                "register docs; no tree form priced separates "
                "EXITED from ACTIVE"
            ),
        ),
        PopulationEntry(
            name="fx.specimen.7084",
            cls="fx",
            census_disposition="lowers-with-loss",
            node=T.and_(
                T.phrase("forward contracts"),
                T.phrase("foreign currency"),
            ),
            obligations=(
                "the R-D4 era-prose combination (generic "
                "instruments AND currency context AND "
                "present-tense use over a stated anchor-date "
                "position): the boundary against programme "
                "boilerplate is a decision-stage read the chain "
                "does not price",
            ),
        ),
        PopulationEntry(
            name="fx.specimen.1193125",
            cls="fx",
            census_disposition="lowers-with-loss",
            node=T.and_(
                T.term("swap"),
                T.or_(T.term("notional"), T.phrase("fair value")),
            ),
            obligations=(
                "the cross-section keeper: a filing-level JOIN "
                "(carrier AND (notional OR fair-value phrase) "
                "anywhere in the filing) — a document-level "
                "Intersect composition, expressly not a "
                "NearJoin; section/span scope is exactly what "
                "this form gives up",
            ),
        ),
    )


def eq_population() -> tuple[PopulationEntry, ...]:
    def pair(
        name: str,
        left: TemplateNode,
        right: TemplateNode,
        width: int,
        disposition: str,
        obligations: tuple[str, ...] = (),
    ) -> PopulationEntry:
        return PopulationEntry(
            name=name,
            cls="eq",
            census_disposition=disposition,
            node=T.and_(left, right),
            obligations=(
                f"the priced pair form is a Stage B NearJoin({width}) "
                "over these two sets, target ISSUER_SIDE; the "
                "leaf-level NEAR chaining two anchor tokens "
                "refuses under the merged loose-anchor rule",
                *obligations,
            ),
        )

    return (
        pair(
            "eq.pair.warrant-derivative",
            T.term("warrant"),
            T.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.warrant-liability",
            T.term("warrant"),
            T.term("liability"),
            20,
            "lowers-clean (pair form)",
            (
                "the one INACTIVE fire is a stale-history "
                "mechanism (warrant FV disclosure ended Feb 2013): "
                "the chain carries the year obligation — evidence "
                "year read against the disclosure era",
            ),
        ),
        pair(
            "eq.pair.warrant-fairvalue",
            T.term("warrant"),
            T.phrase("fair value"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.warrant-level3",
            T.term("warrant"),
            T.phrase("level 3"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.stockopt-derivative",
            T.phrase("stock options"),
            T.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.pair-derivative",
            T.term("options"),
            T.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.equity-swap",
            T.term("equity"),
            T.term("swap"),
            5,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.convertible-hedge",
            T.term("convertible"),
            T.term("hedge"),
            20,
            "lowers-with-loss (pair form)",
            (
                "its specimen fire is the subsequent-event "
                "mis-year (Jan 2018 transactions in the FY2017 "
                "filing): the year-anchor hop rides the chain — "
                "evidence year = filing year",
            ),
        ),
        PopulationEntry(
            name="eq.pair.stockopt-blackscholes",
            cls="eq",
            census_disposition="refuses (unanchored) as evidence",
            refusal_fact="anchor-missing",
            refusal_detail=(
                "stock options + a valuation-model name carry "
                "no derivative leg; fires 6/8 INACTIVE — context "
                "mass only"
            ),
            material=("phrase(stock options)", "phrase(black-scholes)"),
            material_kind="context-set",
        ),
        PopulationEntry(
            name="eq.contract-keeps",
            cls="eq",
            census_disposition="lowers-clean (14 phrase forms)",
            material=(
                "form(trs)",
                "form(equity_swap)",
                "form(equity_derivative)",
                "form(fwd_own_shares)",
                "form(asr)",
                "form(capped_call)",
                "form(call_spread)",
                "form(conv_hedge)",
                "form(variance_vol_swap)",
                "form(equity_hedge)",
                "form(own_share_derivative)",
                "form(purchased_options_stock)",
                "form(equity_contract)",
                "form(index_instrument)",
            ),
            material_kind="phrase-form",
            obligations=(
                "phrase leaves of the eq-pass1 record, carried "
                "by form id (their texts stand in that record; "
                "several — asr, capped_call, call_spread — are "
                "the battery's eq operand material); conv_hedge "
                "keeps with the year-anchoring caveat (the "
                "subsequent-event mechanism)",
                "priced caveat: the register holds zero ACTIVE "
                "EQ-contract specimens — the keeps rest on "
                "population rates and INACTIVE-side behaviour",
            ),
            count=14,
        ),
        PopulationEntry(
            name="eq.keep-with-review",
            cls="eq",
            census_disposition="population leaves, not detectors (2)",
            material=("form(equity_linked)", "form(equity_linked_notes)"),
            material_kind="phrase-form",
            obligations=(
                "not build-ready until pass 2's body "
                "adjudication: as often issued structured "
                "products (issuer side) as held investments",
            ),
            count=2,
        ),
        PopulationEntry(
            name="eq.issuer-category",
            cls="eq",
            census_disposition="lowers-clean, target ISSUER_SIDE (5)",
            material=(
                "form(warrant_deriv_liab)",
                "form(warrant_liab)",
                "form(warrant_classified_liab)",
                "form(warrant_accounted_liab)",
                "form(embedded_conv)",
            ),
            material_kind="phrase-form",
            obligations=(
                "chains target ISSUER_SIDE; embedded_conv's "
                "bifurcated read targets EMBEDDED_BIFURCATED "
                "where the filing bifurcates (R-B7's gate rides "
                "the chain, not the leaf)",
            ),
            count=5,
        ),
        PopulationEntry(
            name="eq.caption-forms",
            cls="eq",
            census_disposition="context only, never class keeps (3)",
            material=(
                "form(cap_gain_warrant)",
                "form(cap_warrants_outstanding)",
                "form(cap_derivative_liabilities)",
            ),
            material_kind="context-set",
            obligations=(
                "captions are class-blind: they prove a "
                "derivative liability exists, never its class; "
                "cap_derivative_liabilities carries a "
                "derivative-core leg but no class leg and is "
                "carried as a context set, not an emitted class "
                "query",
            ),
            count=3,
        ),
        PopulationEntry(
            name="eq.contamination",
            cls="eq",
            census_disposition="NOT-gate sets only (10)",
            material=(
                "form(stock_option_bare)",
                "form(share_based_comp)",
                "form(warrant_bare)",
                "form(outstanding_shares)",
                "form(black_scholes)",
                "form(rsu)",
                "form(convertible_bare)",
                "form(sar)",
                "form(espp)",
                "form(options_and_warrants)",
            ),
            material_kind="not-gate-set",
            obligations=(
                "their working form is a document-level "
                "Difference (NOT-gate over comp sections) with a "
                "positive context requirement; as positive "
                "evidence every one refuses — they are the flood",
            ),
            count=10,
        ),
        PopulationEntry(
            name="eq.composite.comp",
            cls="eq",
            census_disposition="refuses (priced/vacuous)",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "comp_composite fires 1,000/1,000 bodies — a measure of nothing"
            ),
        ),
        PopulationEntry(
            name="eq.composite.val-models",
            cls="eq",
            census_disposition="context mass (69.4%)",
            material=("form(val_models_composite)",),
            material_kind="context-set",
            obligations=(
                "the same placement the structures record gives "
                "VAL_MODEL: context mass with its subject-hit "
                "anchor leg",
            ),
        ),
        PopulationEntry(
            name="eq.bare-refused",
            cls="eq",
            census_disposition="refuses (priced) (2)",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "hedge_transactions_bare: generic cross-class "
                "boilerplate (7.2%, 2/8 INACTIVE fires) — core "
                "context at most; equity_option bare: "
                "investment/comp ambiguity — only "
                "derivative-context variants are admissible and "
                "the Layer 2 forms cover the separable part"
            ),
            count=2,
        ),
    )


def tree_population() -> tuple[PopulationEntry, ...]:
    anchor_probes = (
        T.near(T.term("swap"), T.term("notional"), 20),
        T.near(T.term("swap"), T.term("designated"), 20),
        T.near(T.term("swap"), T.term("outstanding"), 20),
    )
    return (
        PopulationEntry(
            name="tree.mc1-ir",
            cls="ir",
            census_disposition="ADOPTED (P .914 / R .252)",
            node=T.and_(
                T.phrase("interest rate swaps"),
                T.count_distinct(list(anchor_probes), 2),
            ),
            obligations=(
                "MC-1's form: anchor AND path >=2 AND position "
                "pair — the position pair rides this composition "
                "as its Stage B path obligation (the menu chain "
                "is the only adopted conjunction detector; the "
                "clique is not the earning form, and chain-only "
                "= 0 in every other class)",
            ),
        ),
        PopulationEntry(
            name="tree.jx-pairs",
            cls="gen",
            census_disposition="guard/fence pairs (60 intake, 57 do not stand)",
            material=("form(j-x-pairs)",),
            material_kind="fence-pair-set",
            obligations=(
                "the J-X guard/fence pairs are a distinct "
                "object from the menu chains: 60 intake pairs, "
                "57 do not stand in the landed set; the v2.6/"
                "v2.8 '12 per class' conjunction sets are these "
                "pairs (INACTIVE_KILL), not detector conjunctions",
            ),
            count=60,
        ),
        PopulationEntry(
            name="tree.matrix.form-cells",
            cls="gen",
            census_disposition="FORM (87 cells)",
            obligations=(
                "the detection matrix's FORM cells lower "
                "through the class family entries of this "
                "population (anchor sets, gates, matrices, "
                "views); the matrix is a view over those "
                "lowerings, not a second population of forms",
            ),
            count=87,
        ),
        PopulationEntry(
            name="tree.matrix.gap-cells",
            cls="gen",
            census_disposition="GAP (55 cells, incl. 5 by anchor refusal)",
            refusal_fact="gap",
            refusal_detail=(
                "cells with no priced form: 50 by absence of a "
                "priced detector (named gaps — the FX pre-2001 "
                "gate, the IR/FX EXITED cells among them) and 5 "
                "by the compile-time anchor refusal"
            ),
            count=55,
        ),
        PopulationEntry(
            name="tree.matrix.na-cells",
            cls="gen",
            census_disposition="n/a (8 cells)",
            count=8,
        ),
    )
