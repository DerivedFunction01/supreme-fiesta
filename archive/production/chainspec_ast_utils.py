"""Shared Pure ChainSpec AST builders and EFTS-safe slot matchers.
Every fence is a ChainSpec AST node; doc-level forms only
(CHECKLIST 11.R10), no wide Difference fences, no Python-only
regex workarounds.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import (
    Iterable,
    Sequence,
)

from derivative_user.engine.families.chainspec import (
    ChainExpr,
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
)
from derivative_user.engine.families.eftsleaf import EFTSLeafIR
from production.class_compiler import (
    DerivedClassForm,
    local_near_fence,
)
from production.efts_token_matcher import (
    TokenMatch,
    compile_phrase,
    tokenize_with_spans,
)


class _PureTokenFinder:
    def finditer(self, text: str):
        return [TokenMatch(s, e, text[s:e]) for s, e, _ in tokenize_with_spans(text)]

    def findall(self, text: str):
        return [text[s:e] for s, e, _ in tokenize_with_spans(text)]


TOKEN_RE = _PureTokenFinder()


def para_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.PARAGRAPH_TABLE)


def phrase_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.PHRASE)


def word_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.WORD)


def match_tok_spans(
    pat,
    sent: str,
    tb: Sequence[tuple[int, int]],
    doc_id: str,
    base_tok: int = 0,
) -> frozenset:
    if not tb:
        return frozenset()
    out = []
    tb_starts = None
    tb_ends = None
    for m in pat.finditer(sent):
        if tb_starts is None:
            tb_starts = [t[0] for t in tb]
            tb_ends = [t[1] for t in tb]
        cs, ce = m.start(), m.end()
        s_i = bisect_right(tb_ends, cs)
        e_i = bisect_right(tb_starts, ce - 1) if ce > cs else s_i
        if s_i < e_i:
            out.append((doc_id, base_tok + s_i, base_tok + e_i))
    return frozenset(out)


def build_fenced_root(
    base_expr: ChainExpr,
    *,
    extra_fence_slots: Sequence[str] = (),
    use_carveout: bool = True,
    use_fut_yr_exit_override: bool = True,
    fence_window: int = 15,
) -> tuple[ChainExpr, tuple[SlotSet, ...]]:
    """Wrap `base_expr` in local Difference/NearJoin fences (width <= 15)
    inside ChainSpec. Doc-level only: the fences bind by token width
    through the one local fence form (class_compiler.local_near_fence)."""
    if fence_window >= 100:
        raise ValueError(
            f"Wide fence_window={fence_window} >= 100 is disallowed; use local <= 15"
        )

    slot_sets: list[SlotSet] = [
        word_slot("neg_fence"),
        word_slot("modal_fence"),
        word_slot("exit_fence"),
    ]

    neg_expr: ChainExpr = SlotRef("neg_fence")
    if use_carveout:
        slot_sets.append(phrase_slot("carveout"))
        neg_expr = Difference(
            SlotRef("neg_fence"),
            local_near_fence(SlotRef("neg_fence"), SlotRef("carveout"), 12),
        )

    exit_expr: ChainExpr = SlotRef("exit_fence")
    if use_fut_yr_exit_override:
        slot_sets.append(word_slot("fut_yr"))
        slot_sets.append(word_slot("mature_exit"))
        exit_expr = Difference(
            SlotRef("exit_fence"),
            local_near_fence(SlotRef("mature_exit"), SlotRef("fut_yr"), 15),
        )

    combined_fence: ChainExpr = Union(
        neg_expr,
        Union(SlotRef("modal_fence"), exit_expr),
    )
    for fn in extra_fence_slots:
        slot_sets.append(phrase_slot(fn))
        combined_fence = Union(combined_fence, SlotRef(fn))

    root = Difference(
        base_expr,
        local_near_fence(base_expr, combined_fence, fence_window),
    )
    return root, tuple(slot_sets)


def build_custom_multi_state_forms(
    *,
    form_id: str,
    risk_class: str,
    eras: tuple[str, ...],
    prose_type: str,
    leaf: EFTSLeafIR,
    base_expr: ChainExpr,
    base_slots: Sequence[SlotSet],
    extra_fence_slots: Sequence[str] = (),
    fence_window: int = 15,
) -> list[DerivedClassForm]:
    """Emit ACTIVE_YE, EXITED_YE, and NONE_AT_ANCHOR forms for a custom ChainSpec pattern
    so no custom form family is ACTIVE_YE-only."""
    root_act, fsets_act = build_fenced_root(
        base_expr,
        extra_fence_slots=extra_fence_slots,
        fence_window=fence_window,
    )
    act_form = DerivedClassForm(
        form_id=form_id,
        risk_class=risk_class,
        eras=eras,
        prose_type=prose_type,
        leaf=leaf,
        chain=ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            slot_sets=dedup_slot_sets(list(base_slots) + list(fsets_act)),
            root=root_act,
        ),
    )

    exit_root = Difference(
        local_near_fence(base_expr, SlotRef("exit_verb"), fence_window),
        local_near_fence(base_expr, SlotRef("fut_yr"), fence_window),
    )
    exit_form = DerivedClassForm(
        form_id=f"{form_id}_exited",
        risk_class=risk_class,
        eras=eras,
        prose_type=prose_type,
        leaf=leaf,
        chain=ChainSpec(
            target_state=TargetState.EXITED_YE,
            slot_sets=dedup_slot_sets(
                list(base_slots) + [word_slot("exit_verb"), word_slot("fut_yr")]
            ),
            root=exit_root,
        ),
    )

    none_root = Difference(
        local_near_fence(base_expr, SlotRef("neg_quant"), fence_window),
        local_near_fence(base_expr, SlotRef("carveout_phrase"), fence_window),
    )
    none_form = DerivedClassForm(
        form_id=f"{form_id}_none",
        risk_class=risk_class,
        eras=eras,
        prose_type=prose_type,
        leaf=leaf,
        chain=ChainSpec(
            target_state=TargetState.NONE_AT_ANCHOR,
            slot_sets=dedup_slot_sets(
                list(base_slots)
                + [
                    word_slot("neg_quant"),
                    phrase_slot("carveout_phrase"),
                ]
            ),
            root=none_root,
        ),
    )
    return [act_form, exit_form, none_form]


def dedup_slot_sets(slot_sets: Iterable[SlotSet]) -> tuple[SlotSet, ...]:
    seen: dict[str, SlotSet] = {}
    for ss in slot_sets:
        if ss.name not in seen:
            seen[ss.name] = ss
    return tuple(seen.values())


# Concise, generalizable, EFTS-expressible patterns (<= 20 alternations, zero boilerplate)
RE_COMMON_NEG = compile_phrase(
    r"\b(?:did\s+not|does\s+not|do\s+not|have\s+not|has\s+not|had\s+not|"
    r"were\s+not\s+party|was\s+not\s+party|not\s+(?:a\s+)?party\s+to|nor\s+is\s+it\s+a\s+party\s+to|"
    r"not\s+(?:currently\s+)?using|do\s+not\s+currently\s+use|"
    r"(?:there\s+)?(?:were|are|was)\s+no|(?:had|has|have)\s+no|"
    r"held\s+no|engaged\s+in\s+no|neither|never|none|"
    r"shall\s+not|may\s+not|not\s+permitted\s+to|"
    r"in\s+prior\s+(?:periods|years)|subsequent\s+to\s+year[\s-]+end|"
    r"previously|prior[\s-]+year\s+(?:gain|loss|balance|change)|in\s+the\s+past)\b"
)

RE_COMMON_NEG_EXT = compile_phrase(
    r"\b(?:(?:were|was)\s+not\s+(?:used|held|entered|purchased|outstanding)|"
    r"for\s+example|unconsolidated\s+affiliates?|"
    r"prior\s+(?:senior\s+|secured\s+|term\s+loan\s+)*credit\s+facilit(?:y|ies)|"
    r"executed\s+on\s+(?:cboe|sef|swap\s+execution)|"
    r"calculation\s+of\s+(?:mffo|ffo|ebitda)|"
    r"would\s+have\s+resulted\s+in|provided\s+facilities\s+for|"
    r"credit\s+enhancement\s+is\s+provided\s+in\s+credit\s+default\s+swap|"
    r"fgic\s+credit\s+products|credit\s+valuation\s+adjustment\s+(?:gains(?:\s+or\s+losses)?|losses)|"
    r"credit\s+default\s+swap\s+valuation\s+model|"
    r"following\s+significant\s+inputs:\s+the\s+contractual\s+terms\s+of\s+the\s+swap|"
    r"registration\s+rights\s+agreement|"
    r"the\s+following\s+table\s+summarizes\s+our\s+hedging\s+instruments|"
    r"rate\s+management\s+agreement|"
    r"at\s+the\s+time\s+of\s+settlement|"
    r"to\s+reduce\s+the\s+risk\s+of\s+future\s+price\s+fluctuations|"
    r"without\s+the\s+exchange\s+of|"
    r"subject\s+to\s+an\s+interest\s+rate\s+floor)\b"
)


RE_COMMON_MODAL = compile_phrase(
    r"\b(?:may\s+(?:use|utilize|enter|execute|choose|be\s+used|be\s+entered|also\s+use|also\s+enter|seek|manage)|"
    r"may\s+include\s+entering\s+into|could\s+(?:enter|be\s+used)|might\s+enter|"
    r"plans?\s+to\s+(?:purchase|enter|use)|expects?\s+to\s+enter|"
    r"in\s+the\s+future|would\s+consider|if\s+any|from\s+time[\s-]+to[\s-]+time|selectively|on\s+a\s+selective\s+basis|"
    r"allows?\s+(?:for\s+)?the\s+use\s+of|policy\s+(?:allows|permits)|"
    r"sensitivity\s+analysis|hypothetical|value\s+at\s+risk|10%\s+increase\s+in\s+interest|"
    r"may\s+hold|may\s+elect\s+to|newly\s+issued\s+accounting|forward[\s-]+looking\s+statements)\b"
)

RE_COMMON_POLICY_MODAL = compile_phrase(
    r"\b(?:fasb\s+issued|accounting\s+standards\s+update|fsp\s+fas|subsequent\s+events?|"
    r"can\s+be\s+used|involve\s+the\s+exchange\s+of|policy\s+that\s+prohibits|"
    r"our\s+policy\s+is\s+to|expects?\s+to\s+(?:use|utilize)|"
    r"mandatory\s+clearing\s+determinations?|protection\s+seller\s+pays|"
    r"such\s+contracts\s+may\s+include|"
    r"can\s+also\s+be\s+used|not\s+used\s+for\s+hedging\s+purposes|"
    r"could,?\s+under\s+future|we\s+may\s+(?:hedge|enter|use|utilize)|"
    r"authorized\s+to\s+hedge|may\s+also\s+(?:hedge|purchase)|the\s+fsp\s+requires|"
    r"evaluat(?:e|es|ing)\s+the\s+use\s+of|in\s+an\s+attempt\s+to\s+reduce|ability\s+to\s+enter\s+into|involve\s+the\s+use\s+of|"
    r"was\s+not\s+material|regularly\s+uses?|plan\s+to\s+reduce|such\s+as\s+entering\s+into)\b"
)

RE_MATURE_EXIT = compile_phrase(r"\b(?:matur(?:e|ed|es|ing)|expir(?:e|ed|es|ing))\b")
RE_COMMON_EXIT = compile_phrase(
    r"\b(?:terminate|terminates|terminated|terminating|"
    r"settle|settles|settled|settling|"
    r"expire|expires|expired|expiring|matured|"
    r"extinguished|unwound|cancelled|canceled|exercised|redeemed|repaid|buy\s*out|bought\s+out)\b"
)


RE_CARVEOUT = compile_phrase(
    r"\b(?:other\s+than|except\s+for|excluding|not\s+material|immaterial|"
    r"did\s+not\s+apply\s+(?:cash\s+flow\s+|fair\s+value\s+)?hedg)\b"
)

# Auxiliary-chain slot matchers for build_standard_class_forms (OrderedJoin)
RE_SUBJECT = compile_phrase(
    r"\b(?:we|the\s+company|the\s+partnership|the\s+trust|the\s+corporation|the\s+bank|"
    r"the\s+registrant|the\s+subsidiary|management|the\s+fund|the\s+firm)\b"
)
RE_USE_PRES = compile_phrase(r"\b(?:uses|utilize|utilizes)\b")
