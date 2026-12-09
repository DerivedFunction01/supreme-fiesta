"""Step 5's leg-2 detector chains: the priced state families of
the detection matrix as chainspec detectors over the store's span
sets, plus the translator that turns a compiled leaf into the
chain expression its legs state — so the nonuse families verdict
in the compiler's own compiled forms, not parallel inventions.

Widths are the priced set's and the matrix records' stated widths
(15 for the termination combination, 35 for the AOCI paragraph
forms, 25 for the futures-stance markers, 20 for the MC-1 anchor
pairs). A chain whose priced form the matrix records as a gap
carries no detector here: the dedesignation family (gap by priced
elimination) and NOT_DESIGNATED (a price gap) stand as named
dispositions in the step record, not as invented chains.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from derivative_user.engine.families.chainspec import (
    ChainExpr,
    ChainSpec,
    CountDistinct,
    Difference,
    Intersect,
    Level,
    NamedStep,
    NearJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Union,
    Within,
)

WORD = (SetKind.SPANS, Level.WORD)
SENTENCES = "partition:sentences"
PARAGRAPHS = "partition:paragraphs"


def _slot(name: str) -> SlotSet:
    kind, level = WORD
    return SlotSet(name=name, kind=kind, level=level)


def _partition(name: str, level: Level) -> SlotSet:
    return SlotSet(name=name, kind=SetKind.SPANS, level=level)


def _ref(name: str) -> SlotRef:
    return SlotRef(name)


def _union(*exprs: ChainExpr) -> ChainExpr:
    out = exprs[0]
    for expr in exprs[1:]:
        out = Union(out, expr)
    return out


# -- Slot vocabulary ------------------------------------------------
# Each slot is one regex leaf over the canonical body text. The
# patterns are the priced forms' vocabularies as the matrix and
# the trap inventory state them.

SLOT_PATTERNS: dict[str, str] = {
    "inst:swap": r"\bswaps?\b",
    "inst:cap": r"\bcaps?\b",
    "inst:floor": r"\bfloors?\b",
    "inst:collar": r"\bcollars?\b",
    "inst:forward": r"\bforwards?\b",
    "inst:future": r"\bfutures?\b",
    "inst:option": r"\boptions?\b",
    "inst:warrant": r"\bwarrants?\b",
    "inst:cds": r"\bcds\b",
    "inst:cds_phrase": r"\bcredit\s+default\s+swaps?\b",
    "inst:credit_protection": r"\bcredit\s+protection\b",
    "inst:fx_phrase": (
        r"\b(foreign\s+currency|foreign\s+exchange|currency)\s+"
        r"(contracts?|forwards?|swaps?|options?|futures?)\b"
    ),
    "inst:commodity_phrase": (
        r"\b(commodity|natural\s+gas|crude\s+oil|power|electricity|"
        r"heating\s+oil|gasoline|propane|gold|silver|corn|wheat|"
        r"soybeans?)\s+(contracts?|forwards?|swaps?|options?|futures?)\b"
    ),
    "inst:derivative": r"\bderivatives?\b",
    "state:notional": r"\bnotional\b",
    "state:designated": r"\bdesignated\b",
    "state:fair_value": r"\bfair\s+value\b",
    "state:outstanding": r"\boutstanding\b",
    "verb:terminated": r"\b(terminated|terminates|termination)\b",
    "verb:settled": r"\b(settled|settles|settlement|settling)\b",
    "verb:matured": r"\b(matured|matures|maturity)\b",
    "verb:expired": r"\b(expired|expires|expiration)\b",
    "verb:sold": r"\bsold\b",
    "verb:unwound": r"\b(unwound|unwind|unwinding)\b",
    "verb:novated": r"\b(novated|novation)\b",
    "verb:cancelled": r"\b(cancelled|canceled|cancellation)\b",
    "verb:completed": r"\b(completed|completes|completion)\b",
    "word:none": r"\b(none|no|zero|nil)\b",
    "word:year": r"\b\d{4}\b",
    "phrase:aoci": r"\baccumulated\s+other\s+comprehensive\s+(income|loss)\b",
    "word:reclass": r"\breclassif\w*\b",
    "word:amort": r"\bamortiz\w*\b",
    "phrase:classified_liab": (
        r"\b(classified|recorded|accounted\s+for)\s+as\s+(a\s+|an\s+)?liabilit\w*\b"
    ),
    "phrase:warrant_liab": r"\bwarrant\s+liabilit\w*\b",
    "phrase:npns": (r"\b(normal\s+purchases\s+and\s+normal\s+sales|npns)\b"),
    "phrase:election": r"\belect(ed|s|ion)?\b",
    "phrase:cftc": r"\b(cftc|commodity\s+futures\s+trading\s+commission)\b",
    "phrase:party_verb": (
        r"\b(enters?\s+into|entered\s+into|engag\w+\s+in|holds?|held)\b"
    ),
    "phrase:potential": (
        r"\b(may\s+enter\s+into|may\s+use|may\s+utilize|from\s+time\s+to\s+time)\b"
    ),
    "phrase:permission": (
        r"\b(authorized\s+to|permitted\s+to|may\s+enter\s+into|"
        r"has\s+the\s+authority\s+to)\b"
    ),
    "phrase:programme": r"\b(policy|program|programme|guidelines)\b",
    "phrase:causation": (r"\b(as\s+a\s+result\s+of|due\s+to|resulting\s+from)\b"),
}

# Every slot pattern reads case-insensitively over the canonical
# text, which preserves case.
SLOT_PATTERNS = {name: "(?i)" + pattern for name, pattern in SLOT_PATTERNS.items()}

INSTRUMENT_SLOTS = (
    "inst:swap",
    "inst:cap",
    "inst:floor",
    "inst:collar",
    "inst:forward",
    "inst:future",
    "inst:option",
    "inst:warrant",
    "inst:cds",
    "inst:cds_phrase",
    "inst:credit_protection",
    "inst:fx_phrase",
    "inst:commodity_phrase",
    "inst:derivative",
)

TERMINATOR_SLOTS = (
    "verb:terminated",
    "verb:settled",
    "verb:matured",
    "verb:expired",
    "verb:sold",
    "verb:unwound",
    "verb:novated",
    "verb:cancelled",
)


def _slots(*names: str) -> tuple[SlotSet, ...]:
    return tuple(_slot(name) for name in names)


def _instruments() -> ChainExpr:
    return _union(*(_ref(name) for name in INSTRUMENT_SLOTS))


def _terminators() -> ChainExpr:
    return _union(*(_ref(name) for name in TERMINATOR_SLOTS))


def _sentence_scoped(expr: ChainExpr) -> ChainExpr:
    return Within(expr, _ref(SENTENCES))


# -- The span-chain detectors ---------------------------------------


def termination_combination() -> ChainSpec:
    """EXITED_YE, all classes: a strong terminator within 15 of
    an instrument anchor, sentence-scoped (the matrix's priced
    combination: 12/15 EXITED at 0/73 NU-2 false on its basis)."""
    root = _sentence_scoped(
        NamedStep(
            "termination",
            NearJoin(_instruments(), _terminators(), 15),
            require=True,
        )
    )
    return ChainSpec(
        target_state=TargetState.EXITED_YE,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, *TERMINATOR_SLOTS)
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def termination_closure() -> ChainSpec:
    """The closure leg: terminated/settled forms at the anchor."""
    root = _sentence_scoped(
        NearJoin(
            _instruments(),
            _union(_ref("verb:terminated"), _ref("verb:settled")),
            15,
        )
    )
    return ChainSpec(
        target_state=TargetState.TERMINATION_CLOSURE,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "verb:terminated", "verb:settled")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def termination_completion() -> ChainSpec:
    """The completion leg (EQ's priced form): a completion verb
    bound to a termination noun at the anchor."""
    root = _sentence_scoped(
        NearJoin(
            NearJoin(_ref("verb:completed"), _ref("verb:terminated"), 15),
            _instruments(),
            20,
        )
    )
    return ChainSpec(
        target_state=TargetState.TERMINATION_COMPLETION,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "verb:completed", "verb:terminated")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def termination_causation() -> ChainSpec:
    """The causation leg: a causation phrase bound to the
    termination at the anchor."""
    root = _sentence_scoped(
        NearJoin(
            NearJoin(_ref("phrase:causation"), _ref("verb:terminated"), 15),
            _instruments(),
            20,
        )
    )
    return ChainSpec(
        target_state=TargetState.TERMINATION_CAUSATION,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "phrase:causation", "verb:terminated")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def termination_s3() -> ChainSpec:
    """The comparative-disappearance leg: an instrument span in a
    sentence that also carries a none-word at the anchor and a
    year token — the comparative statement's own sentence."""
    near_none = NearJoin(_instruments(), _ref("word:none"), 10)
    near_year = NearJoin(_instruments(), _ref("word:year"), 15)
    root = Intersect(_sentence_scoped(near_none), _sentence_scoped(near_year))
    return ChainSpec(
        target_state=TargetState.TERMINATION_S3,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "word:none", "word:year")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def none_at_anchor() -> ChainSpec:
    """NONE_AT_ANCHOR: a none-word within 8 of an instrument
    anchor, sentence-scoped (the termination combination's priced
    component and the NU-2 evidence form)."""
    root = _sentence_scoped(NearJoin(_instruments(), _ref("word:none"), 8))
    return ChainSpec(
        target_state=TargetState.NONE_AT_ANCHOR,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "word:none")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def nu_potential() -> ChainSpec:
    """NU-4 potential-only: a potential phrase within 15 of an
    instrument anchor, sentence-scoped."""
    root = _sentence_scoped(NearJoin(_ref("phrase:potential"), _instruments(), 15))
    return ChainSpec(
        target_state=TargetState.NONUSE_POTENTIAL_ONLY,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "phrase:potential")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def nu_permission() -> ChainSpec:
    """NU-5 permission: a permission phrase within 15 of an
    instrument anchor, sentence-scoped (R-B8's priced side)."""
    root = _sentence_scoped(NearJoin(_ref("phrase:permission"), _instruments(), 15))
    return ChainSpec(
        target_state=TargetState.NONUSE_PERMISSION,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "phrase:permission")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def nu_programme() -> ChainSpec:
    """NU-5 programme: a policy/programme word within 15 of an
    instrument anchor, sentence-scoped (R-B5's priced side)."""
    root = _sentence_scoped(NearJoin(_ref("phrase:programme"), _instruments(), 15))
    return ChainSpec(
        target_state=TargetState.NONUSE_PROGRAMME,
        root=root,
        slot_sets=_slots(*INSTRUMENT_SLOTS, "phrase:programme")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def aoci_live() -> ChainSpec:
    """AOCI live (R-D2's live side): a reclassification form
    within 35 of the AOCI phrase, paragraph-scoped — the live
    swap's amounts moving out of AOCI."""
    root = Within(
        NearJoin(_ref("phrase:aoci"), _ref("word:reclass"), 35),
        _ref(PARAGRAPHS),
    )
    return ChainSpec(
        target_state=TargetState.AOCI_LIVE,
        root=root,
        slot_sets=_slots("phrase:aoci", "word:reclass")
        + (_partition(PARAGRAPHS, Level.PARAGRAPH_TABLE),),
    )


def aoci_residue() -> ChainSpec:
    """AOCI residue (R-D2's residue side): an amortization form
    bound to the AOCI phrase and a settled instrument, both
    satisfied inside one paragraph — the distinct-count form
    over the paragraph scope, since the two conditions share a
    paragraph, not a span."""
    operands = (
        NearJoin(_ref("phrase:aoci"), _ref("word:amort"), 35),
        NearJoin(_instruments(), _ref("verb:settled"), 20),
    )
    root = CountDistinct(operands=operands, threshold=2, scope=_ref(PARAGRAPHS))
    return ChainSpec(
        target_state=TargetState.AOCI_RESIDUE,
        root=root,
        slot_sets=_slots("phrase:aoci", "word:amort", "verb:settled", *INSTRUMENT_SLOTS)
        + (_partition(PARAGRAPHS, Level.PARAGRAPH_TABLE),),
    )


def issuer_side() -> ChainSpec:
    """ISSUER_SIDE (R-B2): the warrant classified/recorded as a
    liability, or the warrant-liability phrase itself,
    sentence-scoped."""
    root = _sentence_scoped(
        _union(
            NearJoin(_ref("inst:warrant"), _ref("phrase:classified_liab"), 20),
            _ref("phrase:warrant_liab"),
        )
    )
    return ChainSpec(
        target_state=TargetState.ISSUER_SIDE,
        root=root,
        slot_sets=_slots(
            "inst:warrant", "phrase:classified_liab", "phrase:warrant_liab"
        )
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def futures_stance() -> ChainSpec:
    """FUTURES_STANCE (R-B11): futures bound to a stance context,
    fenced against CFTC/regulation mentions at the priced
    ±25-token marker distance — the fence is the algebra's own
    form, Difference(x, NearJoin(x, fence, w))."""
    stance = NearJoin(_ref("inst:future"), _ref("phrase:party_verb"), 25)
    fence = NearJoin(stance, _ref("phrase:cftc"), 25)
    root = _sentence_scoped(Difference(stance, fence))
    return ChainSpec(
        target_state=TargetState.FUTURES_STANCE,
        root=root,
        slot_sets=_slots("inst:future", "phrase:party_verb", "phrase:cftc")
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


def npns_election() -> ChainSpec:
    """The NPNS election (R-B9): the election phrase itself,
    sentence-scoped. Detection is the trap's disproof: the two
    true elections are INACTIVE rows, and an ACTIVE detector
    crediting them is the false positive this chain exists to
    keep separate."""
    root = _sentence_scoped(_ref("phrase:npns"))
    return ChainSpec(
        target_state=TargetState.NPNS_ELECTION,
        root=root,
        slot_sets=_slots("phrase:npns") + (_partition(SENTENCES, Level.SENTENCE),),
    )


def mc1_ir() -> ChainSpec:
    """MC-1 (IR ACTIVE_YE): >= 2 distinct state anchors bound to
    the swap anchor at width 20, counted per sentence — the F2
    distinct-count form over span operands with a sentence
    scope."""
    operands = tuple(
        NearJoin(_ref("inst:swap"), _ref(state), 20)
        for state in (
            "state:notional",
            "state:designated",
            "state:outstanding",
            "state:fair_value",
        )
    )
    root = CountDistinct(operands=operands, threshold=2, scope=_ref(SENTENCES))
    return ChainSpec(
        target_state=TargetState.ACTIVE_YE,
        root=root,
        slot_sets=_slots(
            "inst:swap",
            "state:notional",
            "state:designated",
            "state:outstanding",
            "state:fair_value",
        )
        + (_partition(SENTENCES, Level.SENTENCE),),
    )


# -- The compiled-leaf translator ------------------------------------


def leg_slot_name(leg: str) -> str:
    return f"leg:{leg}"


def token_slot_name(token: str) -> str:
    return f"tok:{token.lower()}"


def leg_pattern(leg: str) -> str | None:
    """The regex of a phrase or token leg over canonical text;
    None for a NEAR leg (a join, not a pattern) and for a form
    leg (no pattern stands in the artifact)."""
    if leg.startswith("phrase(") and leg.endswith(")"):
        text = leg[len("phrase(") : -1]
        return r"(?i)\b" + r"\s+".join(re.escape(word) for word in text.split()) + r"\b"
    if leg.startswith("token(") and leg.endswith(")"):
        return r"(?i)\b" + re.escape(leg[len("token(") : -1]) + r"\b"
    return None


def token_pattern(token: str) -> str:
    return r"(?i)\b" + re.escape(token.lower()) + r"\b"


def translate_leaf(leaf: dict) -> tuple[ChainExpr, tuple[SlotSet, ...]] | None:
    """A compiled leaf as a chain expression over its legs: the
    legs intersect, the or-series unions. Returns None when the
    leaf carries a form leg — no pattern stands in the artifact
    for it, and the leaf is not chain-evaluable as emitted."""
    slots: dict[str, SlotSet] = {}

    def add(name: str) -> SlotRef:
        slots.setdefault(name, _slot(name))
        return SlotRef(name)

    leg_exprs: list[ChainExpr] = []
    for leg in leaf["legs"]:
        pattern = leg_pattern(leg)
        if pattern is not None:
            leg_exprs.append(add(leg_slot_name(leg)))
            continue
        if leg.startswith("near(") and leg.endswith(")"):
            left, right, width = leg[len("near(") : -1].rsplit(",", 2)
            leg_exprs.append(
                NearJoin(
                    add(token_slot_name(left)),
                    add(token_slot_name(right)),
                    int(width),
                )
            )
            continue
        return None
    or_exprs: list[ChainExpr] = []
    for term in leaf["or_series"]:
        or_exprs.append(add(leg_slot_name(f"or({term.lower()})")))
    parts = leg_exprs + ([_union(*or_exprs)] if or_exprs else [])
    if not parts:
        return None
    expr = parts[0]
    for part in parts[1:]:
        expr = Intersect(expr, part)
    return expr, tuple(slots.values())


def leaf_slot_patterns(leaf: dict) -> dict[str, str]:
    """The regex each of a leaf's slot names carries."""
    out: dict[str, str] = {}
    for leg in leaf["legs"]:
        pattern = leg_pattern(leg)
        if pattern is not None:
            out[leg_slot_name(leg)] = pattern
        elif leg.startswith("near(") and leg.endswith(")"):
            left, right, _width = leg[len("near(") : -1].rsplit(",", 2)
            out[token_slot_name(left)] = token_pattern(left)
            out[token_slot_name(right)] = token_pattern(right)
    for term in leaf["or_series"]:
        out[leg_slot_name(f"or({term.lower()})")] = token_pattern(term)
    return out


def nu_absence_chain(compiled: dict) -> ChainSpec:
    """NU-1/NU-2/NU-3 in the compiler's own forms: the union of
    the compiled nonuse leaves' translated expressions (the
    none / not / never / zero / nil / immaterial families)."""
    exprs: list[ChainExpr] = []
    slots: dict[str, SlotSet] = {}
    for leaf in compiled["leaves"]:
        source = leaf["source"]
        if ".nu_" not in source and not source.startswith("gen.nu"):
            continue
        translated = translate_leaf(leaf)
        if translated is None:
            continue
        expr, leaf_slots = translated
        exprs.append(NamedStep(source, expr))
        for slot_set in leaf_slots:
            slots.setdefault(slot_set.name, slot_set)
    return ChainSpec(
        target_state=TargetState.NONUSE_ABSENCE,
        root=_union(*exprs),
        slot_sets=tuple(slots.values()),
    )


# -- The detector table ----------------------------------------------


@dataclass(frozen=True, slots=True)
class Detector:
    name: str
    target_state: str
    classes: tuple[str, ...]
    tier: str  # "span" | "document"
    chain: ChainSpec | None = None
    compositions: tuple[str, ...] = ()


ALL_CLASSES = ("ir", "fx", "cp", "cr", "eq")


def span_detectors(compiled: dict) -> tuple[Detector, ...]:
    return (
        Detector(
            "termination_combination",
            "exited_ye",
            ALL_CLASSES,
            "span",
            chain=termination_combination(),
        ),
        Detector(
            "termination_closure",
            "termination_closure",
            ALL_CLASSES,
            "span",
            chain=termination_closure(),
        ),
        Detector(
            "termination_completion",
            "termination_completion",
            ALL_CLASSES,
            "span",
            chain=termination_completion(),
        ),
        Detector(
            "termination_causation",
            "termination_causation",
            ALL_CLASSES,
            "span",
            chain=termination_causation(),
        ),
        Detector(
            "termination_s3",
            "termination_s3",
            ALL_CLASSES,
            "span",
            chain=termination_s3(),
        ),
        Detector(
            "none_at_anchor",
            "none_at_anchor",
            ALL_CLASSES,
            "span",
            chain=none_at_anchor(),
        ),
        Detector(
            "nu_absence",
            "nonuse_absence",
            ALL_CLASSES,
            "span",
            chain=nu_absence_chain(compiled),
        ),
        Detector(
            "nu_potential",
            "nonuse_potential_only",
            ALL_CLASSES,
            "span",
            chain=nu_potential(),
        ),
        Detector(
            "nu_permission",
            "nonuse_permission",
            ALL_CLASSES,
            "span",
            chain=nu_permission(),
        ),
        Detector(
            "nu_programme",
            "nonuse_programme",
            ALL_CLASSES,
            "span",
            chain=nu_programme(),
        ),
        Detector("aoci_live", "aoci_live", ("ir", "cp"), "span", chain=aoci_live()),
        Detector("aoci_residue", "aoci_residue", ("ir",), "span", chain=aoci_residue()),
        Detector("issuer_side", "issuer_side", ("eq",), "span", chain=issuer_side()),
        Detector(
            "futures_stance", "futures_stance", ("cp",), "span", chain=futures_stance()
        ),
        Detector(
            "npns_election", "npns_election", ("cp",), "span", chain=npns_election()
        ),
        Detector("mc1_ir", "active_ye", ("ir",), "span", chain=mc1_ir()),
    )
