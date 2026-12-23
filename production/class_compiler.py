"""Class-agnostic two-stage derived-form builder (IR, FX, CP, CR, EQ).
Primitive builders: ListBridge, YearThreeWay, VerbOp, BZeroFence,
TableCellBind, ExitedTermination.
"""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Difference,
    Level,
    NearJoin,
    OrderedJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Union,
    Within,
)


def _same_sent_near(left, right, width: int):
    joined = Union(
        NearJoin(left, right, 0),
        Union(
            OrderedJoin((right, left), (width,)),
            OrderedJoin((left, right), (width,)),
        ),
    )
    return NearJoin(left, Within(joined, SlotRef("sentences")), 0)


from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    LockBasis,
    LockState,
    NearLeg,
    PhraseLeg,
    PhraseLock,
    TokenLeg,
    validate_leaf,
)


@dataclass(frozen=True, slots=True)
class ClassSpec:
    """Per-risk-class lexical anchor config plugging into the shared compiler."""

    risk_class: str
    anchor_phrase: str
    strict_core: str
    default_eras: tuple[str, ...] = ("pre2001", "fas133", "fas161", "offsetting_asu")
    post_133_eras: tuple[str, ...] = ("fas133", "fas161", "offsetting_asu")
    para_year_slot: str = "para_yr"


@dataclass(frozen=True, slots=True)
class DerivedClassForm:
    """One validated Stage A EFTSLeafIR + Stage B ChainSpec pair."""

    form_id: str
    risk_class: str
    eras: tuple[str, ...]
    prose_type: str
    leaf: EFTSLeafIR
    chain: ChainSpec


def _sent(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.SENTENCE)


def _phrase(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.PHRASE)


def _word(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.WORD)


def _para(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.PARAGRAPH_TABLE)


def build_list_bridge_form(spec: ClassSpec) -> DerivedClassForm:
    """Ordered list-bridge: (class_anchor <-<=8-> core_head) ordered with notional."""
    rc, ap, core = spec.risk_class, spec.anchor_phrase, spec.strict_core
    c_core = NearJoin(SlotRef("class_anchor"), SlotRef("core_head"), 8)
    return DerivedClassForm(
        form_id=f"{rc}_list_bridge_notional",
        risk_class=rc,
        eras=spec.default_eras,
        prose_type="list_enumeration",
        leaf=EFTSLeafIR(legs=(PhraseLeg(ap), NearLeg(core, "notional", 8))),
        chain=ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            slot_sets=(
                _phrase("class_anchor"),
                _word("core_head"),
                _word("notional"),
                _sent("sentences"),
            ),
            root=Within(
                Union(
                    OrderedJoin((c_core, SlotRef("notional")), (25,)),
                    OrderedJoin((SlotRef("notional"), c_core), (25,)),
                ),
                SlotRef("sentences"),
            ),
        ),
    )


def build_year_three_way_form(spec: ClassSpec) -> DerivedClassForm:
    """Ordered/clause-bounded year 3-way crossing: (class_anchor <-<=8-> core_head) + verb + year_anchor."""
    rc, ap, core = spec.risk_class, spec.anchor_phrase, spec.strict_core
    c_core = NearJoin(SlotRef("class_anchor"), SlotRef("core_head"), 8)
    y = SlotRef("year_anchor")
    v = SlotRef("verb")
    p1 = OrderedJoin((v, c_core, y), (18, 25))
    p2 = OrderedJoin((y, v, c_core), (18, 20))
    p3 = OrderedJoin((c_core, v, y), (15, 25))
    p4 = OrderedJoin((y, c_core, v), (25, 15))
    p5 = OrderedJoin((c_core, y, v), (20, 18))
    p6 = OrderedJoin((v, y, c_core), (18, 18))
    all6 = Union(p1, Union(p2, Union(p3, Union(p4, Union(p5, p6)))))
    return DerivedClassForm(
        form_id=f"{rc}_year_three_way_bind",
        risk_class=rc,
        eras=spec.default_eras,
        prose_type="year_anchored_position",
        leaf=EFTSLeafIR(
            legs=(PhraseLeg(ap), TokenLeg(core)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.FILING_YEAR_IN_DATE_POSITION),
        ),
        chain=ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            slot_sets=(
                _word("year_anchor"),
                _phrase("class_anchor"),
                _word("verb"),
                _word("core_head"),
                _sent("sentences"),
            ),
            root=Within(all6, SlotRef("sentences")),
        ),
    )


def build_verb_negation_form(spec: ClassSpec, op_mode: str) -> DerivedClassForm:
    """Build operator-bound verb/negation form (nonuse_hold | not_designated | modal_permission | none_at_anchor)."""
    rc, ap, core = spec.risk_class, spec.anchor_phrase, spec.strict_core
    if op_mode == "nonuse_hold":
        return DerivedClassForm(
            form_id=f"{rc}_nonuse_did_not_hold",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="nonuse_did_not_hold",
            leaf=EFTSLeafIR(
                legs=(PhraseLeg(ap), PhraseLeg("did not use")), role="nonuse"
            ),
            chain=ChainSpec(
                target_state=TargetState.NONUSE_DID_NOT_HOLD,
                slot_sets=(
                    _word("subject"),
                    _word("neg_op"),
                    _word("use_verb"),
                    _phrase("class_instrument"),
                    _sent("sentences"),
                ),
                root=Within(
                    OrderedJoin(
                        (
                            SlotRef("subject"),
                            SlotRef("neg_op"),
                            SlotRef("use_verb"),
                            SlotRef("class_instrument"),
                        ),
                        (2, 2, 4),
                    ),
                    SlotRef("sentences"),
                ),
            ),
        )
    if op_mode == "not_designated":
        return DerivedClassForm(
            form_id=f"{rc}_not_designated_flag",
            risk_class=rc,
            eras=spec.post_133_eras,
            prose_type="not_designated",
            leaf=EFTSLeafIR(legs=(PhraseLeg(ap), PhraseLeg("not designated"))),
            chain=ChainSpec(
                target_state=TargetState.NOT_DESIGNATED,
                slot_sets=(
                    _word("not_op"),
                    _word("designate_verb"),
                    _phrase("class_instrument"),
                    _sent("sentences"),
                ),
                root=Within(
                    OrderedJoin(
                        (
                            SlotRef("not_op"),
                            SlotRef("designate_verb"),
                            SlotRef("class_instrument"),
                        ),
                        (2, 14),
                    ),
                    SlotRef("sentences"),
                ),
            ),
        )
    if op_mode == "modal_permission":
        return DerivedClassForm(
            form_id=f"{rc}_modal_permission_fence",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="policy_boilerplate",
            leaf=EFTSLeafIR(
                legs=(PhraseLeg(ap), NearLeg("may", core, 8)), role="nonuse"
            ),
            chain=ChainSpec(
                target_state=TargetState.NONUSE_PERMISSION,
                slot_sets=(
                    _word("may_op"),
                    _word("action_verb"),
                    _phrase("class_instrument"),
                    _sent("sentences"),
                ),
                root=Within(
                    OrderedJoin(
                        (
                            SlotRef("may_op"),
                            SlotRef("action_verb"),
                            SlotRef("class_instrument"),
                        ),
                        (2, 4),
                    ),
                    SlotRef("sentences"),
                ),
            ),
        )
    if op_mode == "none_at_anchor":
        return DerivedClassForm(
            form_id=f"{rc}_none_at_anchor",
            risk_class=rc,
            eras=spec.default_eras,
            prose_type="zero_at_year_end",
            leaf=EFTSLeafIR(
                legs=(PhraseLeg(ap), NearLeg("no", "outstanding", 8)), role="nonuse"
            ),
            chain=ChainSpec(
                target_state=TargetState.NONE_AT_ANCHOR,
                slot_sets=(
                    _word("neg_quant"),
                    _phrase("class_instrument"),
                    _word("anchor_state"),
                    _phrase("carveout_phrase"),
                    _sent("sentences"),
                ),
                root=Difference(
                    Within(
                        OrderedJoin(
                            (
                                SlotRef("neg_quant"),
                                SlotRef("class_instrument"),
                                SlotRef("anchor_state"),
                            ),
                            (10, 12),
                        ),
                        SlotRef("sentences"),
                    ),
                    Within(
                        OrderedJoin(
                            (
                                SlotRef("neg_quant"),
                                SlotRef("class_instrument"),
                                SlotRef("carveout_phrase"),
                            ),
                            (10, 16),
                        ),
                        SlotRef("sentences"),
                    ),
                ),
            ),
        )
    raise ValueError(f"Unknown op_mode: {op_mode}")


def build_bzero_fence_form(spec: ClassSpec) -> DerivedClassForm:
    """B-zero never stands alone as non-use: must subtract explicit live position cues (<=8-token NearJoin)."""
    rc, ap = spec.risk_class, spec.anchor_phrase
    return DerivedClassForm(
        form_id=f"{rc}_bzero_position_fence",
        risk_class=rc,
        eras=spec.default_eras,
        prose_type="bzero_table_fence",
        leaf=EFTSLeafIR(
            legs=(PhraseLeg(ap), PhraseLeg("notional amount")), role="nonuse"
        ),
        chain=ChainSpec(
            target_state=TargetState.NONE_AT_ANCHOR,
            slot_sets=(
                _phrase("class_instrument"),
                _word("zero_cell"),
                _word("bzero_nonzero_cell"),
                _sent("sentences"),
            ),
            root=Difference(
                Within(
                    NearJoin(SlotRef("class_instrument"), SlotRef("zero_cell"), 8),
                    SlotRef("sentences"),
                ),
                Within(
                    NearJoin(
                        SlotRef("class_instrument"), SlotRef("bzero_nonzero_cell"), 8
                    ),
                    SlotRef("sentences"),
                ),
            ),
        ),
    )


def build_exited_termination_form(spec: ClassSpec) -> DerivedClassForm:
    """EXITED_YE requires explicit termination/settlement/sale verb bound to class_instrument."""
    rc, ap, core = spec.risk_class, spec.anchor_phrase, spec.strict_core
    return DerivedClassForm(
        form_id=f"{rc}_exited_termination",
        risk_class=rc,
        eras=spec.default_eras,
        prose_type="exit_termination",
        leaf=EFTSLeafIR(legs=(PhraseLeg(ap), NearLeg("terminated", core, 8))),
        chain=ChainSpec(
            target_state=TargetState.EXITED_YE,
            slot_sets=(
                _phrase("class_instrument"),
                _word("exit_verb"),
                _word("fut_yr"),
                _sent("sentences"),
            ),
            root=Within(
                NearJoin(
                    SlotRef("class_instrument"),
                    Difference(
                        SlotRef("exit_verb"),
                        NearJoin(
                            SlotRef("exit_verb"),
                            Within(
                                NearJoin(SlotRef("exit_verb"), SlotRef("fut_yr"), 8),
                                SlotRef("sentences"),
                            ),
                            0,
                        ),
                    ),
                    8,
                ),
                SlotRef("sentences"),
            ),
        ),
    )


def build_para_year_bind_form(spec: ClassSpec) -> DerivedClassForm:
    """Strict paragraph-level year inheritance: concrete_verb + (class_anchor <-<=8-> core_head)
    within the same sentence inside a 2-sentence Level.PARAGRAPH_TABLE year-only window (para_yr_strict)."""
    rc, ap, core, py_slot = (
        spec.risk_class,
        spec.anchor_phrase,
        spec.strict_core,
        spec.para_year_slot,
    )
    c_core = NearJoin(SlotRef("class_anchor"), SlotRef("core_head"), 8)
    cv = SlotRef("concrete_verb")
    return DerivedClassForm(
        form_id=f"{rc}_para_year_bind",
        risk_class=rc,
        eras=spec.default_eras,
        prose_type="para_year_inherited",
        leaf=EFTSLeafIR(
            legs=(PhraseLeg(ap), TokenLeg(core)),
            lock=PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD),
        ),
        chain=ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            slot_sets=(
                _phrase("class_anchor"),
                _word("core_head"),
                _word("concrete_verb"),
                _sent("sentences"),
                _para(py_slot),
                _sent("sent_modal_fence"),
                _word("neg_fence"),
                _word("modal_fence"),
                _word("exit_fence"),
            ),
            root=Difference(
                Difference(
                    Within(
                        Within(
                            Union(
                                OrderedJoin((cv, c_core), (12,)),
                                OrderedJoin((c_core, cv), (12,)),
                            ),
                            SlotRef("sentences"),
                        ),
                        SlotRef(py_slot),
                    ),
                    Within(
                        Within(
                            Union(
                                OrderedJoin((cv, c_core), (12,)),
                                OrderedJoin((c_core, cv), (12,)),
                            ),
                            SlotRef("sentences"),
                        ),
                        SlotRef("sent_modal_fence"),
                    ),
                ),
                Within(
                    Union(
                        _same_sent_near(c_core, SlotRef("neg_fence"), 8),
                        Union(
                            _same_sent_near(c_core, SlotRef("modal_fence"), 8),
                            _same_sent_near(c_core, SlotRef("exit_fence"), 8),
                        ),
                    ),
                    SlotRef("sentences"),
                ),
            ),
        ),
    )


def build_standard_class_forms(spec: ClassSpec) -> tuple[DerivedClassForm, ...]:
    """Build the full modular set of span-bound forms for any risk class from its ClassSpec."""
    forms = (
        build_list_bridge_form(spec),
        build_year_three_way_form(spec),
        build_para_year_bind_form(spec),
        build_verb_negation_form(spec, "nonuse_hold"),
        build_verb_negation_form(spec, "not_designated"),
        build_verb_negation_form(spec, "modal_permission"),
        build_verb_negation_form(spec, "none_at_anchor"),
        build_bzero_fence_form(spec),
        build_exited_termination_form(spec),
    )
    for f in forms:
        validate_leaf(f.leaf)
    return forms
