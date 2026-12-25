"""Stage B HTML Table-Cell Binding Evaluator using Pure ChainSpec ASTs.

Evaluates real Stage B ChainSpec (OrderedJoin + Difference + Within)
over `table_row` blocks produced by `split_sections_and_blocks`.
"""

from __future__ import annotations

from collections.abc import Sequence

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
    evaluate_chain,
)
from production.efts_token_matcher import (
    compile_phrase,
    tokenize_alnum,
    tokenize_with_spans,
)
from production.two_stage_compiler import split_sections_and_blocks


def _strip_num_wrappers(cell: str) -> str:
    s = cell.strip()
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1].strip()
    for sym in ("$", "€", "£"):
        s = s.replace(sym, "")
    return s.strip().replace(",", "")


def _is_nonzero_cell(cell: str) -> bool:
    for part in cell.strip().split():
        s = _strip_num_wrappers(part)
        if not s or s.count(".") > 1:
            continue
        if all(ch.isdigit() or ch == "." for ch in s) and any(ch.isdigit() for ch in s):
            try:
                if float(s) > 0.0:
                    return True
            except ValueError:
                pass
    return False


def _is_zero_cell(cell: str) -> bool:
    s = _strip_num_wrappers(cell).lower()
    if not s:
        return False
    if s in {"0", "0.0", "0.00", "nil", "none", "—", "–"}:
        return True
    if set(s) == {"-"}:
        return True
    if s.count(".") <= 1 and all(ch == "0" or ch == "." for ch in s) and "0" in s:
        return True
    return False


_FLOW_ROW_RE = compile_phrase(
    r"\b(?:gains?[\s/]+(?:and[\s/]+|or[\s/]+)?loss(?:es)?|net\s+(?:realized|unrealized)\s+(?:gain|loss)|"
    r"realized\s+(?:gain|loss)|unrealized\s+(?:gain|loss)|"
    r"(?:change|increase|decrease)\s+in\s+(?:the\s+)?fair\s+value|"
    r"mark[\s-]+to[\s-]+market\s+(?:gains?|losses?)|change\s+in\s+mark[\s-]+to[\s-]+market|"
    r"settlements?\s+of|"
    r"changes?\s+in\s+(?:the\s+)?fair\s+value\s+of\s+(?:the\s+)?(?:warrant|derivative)\s+liabilit(?:y|ies)|"
    r"(?:gain|loss)\s+on|gains?\s+in\s+value|(?:unrealized|realized)\s+(?:appreciation|depreciation)|"
    r"termination\s+of|unamortized|proceeds\s+from|on\s+(?:the\s+)?date\s+of\s+issuance|initial\s+fair\s+value|prior\s+to\s+(?:the\s+)?ipo|"
    r"amortization|reclassified\s+from\s+aoci|other\s+comprehensive\s+(?:income|loss)|"
    r"interest\s+expense|cost\s+of\s+sales|operating\s+expenses|other\s+operating\s+income|net\s+income|deferred\s+(?:expenses?|revenue|costs?))\b"
)
_POS_ROW_RE = compile_phrase(
    r"\b(?:notional|fair\s+value|carrying\s+(?:amount|value)|balance\s+sheet|"
    r"asset\s+derivatives?|liability\s+derivatives?|derivative\s+assets?|derivative\s+liabilities|"
    r"outstanding|open\s+positions?)\b"
)
_SCOPE_FENCE_RE = compile_phrase(
    r"\b(?:fasb|asu\s+no|accounting\s+standards\s+update|asc\s+718|stock\s+based\s+compensation|"
    r"share\s+based\s+compensation|normal\s+purchases|translation\s+adjustment|"
    r"shares\s+issued|shares\s+reserved|weighted\s+average\s+shares|dilutive\s+effect|"
    r"pension\s+plans?|post[\s-]?retirement\s+benefit\s+plans?)\b"
)


def _has_early_jan_feb_next_fy(hdr_txt: str, fy: int) -> bool:
    toks = tokenize_alnum(hdr_txt)
    target = str(fy + 1)
    for i in range(len(toks) - 2):
        if (
            toks[i] in ("january", "february")
            and toks[i + 1].isdigit()
            and 1 <= int(toks[i + 1]) <= 31
            and toks[i + 2] == target
        ):
            return True
    return False


_TBL_POS_HDR_BASE = compile_phrase(
    r"\b(?:balance\s+sheets?|notional|outstanding|carrying\s+(?:amount|value)|assets|liabilities)\b"
)
_TBL_POS_FV_EXCL = frozenset({"gain", "gains", "loss", "losses", "change", "changes"})


def _is_tbl_pos_hdr(hdr_txt: str) -> bool:
    if _TBL_POS_HDR_BASE.search(hdr_txt) is not None:
        return True
    toks = tokenize_alnum(hdr_txt)
    for i in range(len(toks) - 1):
        if toks[i] == "fair" and toks[i + 1] == "value":
            if i + 2 >= len(toks) or toks[i + 2] not in _TBL_POS_FV_EXCL:
                return True
    return False


_TBL_FLOW_HDR_MATCHER = compile_phrase(
    r"\b(?:statements?\s+of\s+(?:operations|income|comprehensive\s+income|cash\s+flows)|"
    r"gains?\s+(?:and\s+|or\s+)?loss(?:es)?|gain\s+loss|loss\s+on\s+derivatives?|"
    r"reclassified\s+from\s+(?:aoci|accumulated\s+oci|accumulated\s+other\s+comprehensive\s+(?:income|loss))|"
    r"recognized\s+in\s+(?:oci|other\s+comprehensive\s+(?:income|loss)|income|earnings)|"
    r"fair\s+value\s+changes?|change\s+in\s+fair\s+value|hedging\s+(?:gains?|losses?)|"
    r"hedge\s+ineffectiveness)\b"
)

_SEC_HDR_DOMAIN_RE = compile_phrase(
    r"\b(?:interest\s+rate|foreign\s+(?:currency|exchange)|commodity|credit|equity)\b"
)
_HDR_CR_COMMIT = compile_phrase(r"\bcommitments?\s+to\s+extend\s+credit\b")
_HDR_PENSION = compile_phrase(
    r"\b(?:pension\s+plans?|post[\s-]?retirement\s+benefit\s+plans?)\b"
)
_HDR_FV_GAINS = compile_phrase(r"\bfair\s+value\s+gains\b")
_HDR_AMOUNT_OF = compile_phrase(r"\bamount\s+of\b")
_TOTAL_ROW_RE = compile_phrase(r"\btotal\b")
_HDR_SHARE_RE = compile_phrase(
    r"\b(?:shares\s+issued|shares\s+reserved|weighted\s+average\s+shares|per\s+share\s+amounts|diluted\s+shares|deferred\s+(?:income\s+)?tax|internal\s+credit\s+reserves?|united\s+states\s+treasury\s+obligations)\b"
)

# Strict class-specific table anchors (CP excludes bare commodity/PPA contracts; CR & EQ disambiguate TRS via ChainSpec)
TBL_ANCHOR_RE: dict[str, object] = {
    "ir": compile_phrase(
        r"\b(?:interest\s+rate\s+(?:swaps?|caps?|collars?|floors?|swaptions?|locks?|futures|derivatives?|contracts?|agreements?)|"
        r"treasury\s+(?:locks?|futures)|forward\s+rate\s+agreements?|cross\s+currency\s+(?:interest\s+rate\s+)?swaps?)\b",
    ),
    "fx": compile_phrase(
        r"\b(?:foreign\s+(?:currency|exchange)\s+(?:contracts?|forwards?|swaps?|options?|derivatives?|hedges?)|"
        r"currency\s+(?:forwards?|swaps?|options?|contracts?|derivatives?)|"
        r"cross\s+currency\s+(?:interest\s+rate\s+)?swaps?|non\s+deliverable\s+forwards?|participating\s+forwards?)\b",
    ),
    "cp": compile_phrase(
        r"\b(?:commodit(?:y|ies)\s+(?:price\s+)?(?:swaps?|forwards?|futures|options?|collars?|derivatives?|hedges?)|"
        r"(?:natural\s+gas|crude\s+oil|heating\s+oil|diesel|jet\s+fuel|fuel|gasoline|petroleum|energy|electricity|power|propane|ethanol|coal|"
        r"aluminum|copper|steel|gold|silver|platinum|corn|soybeans?|wheat|sugar|lumber|pulp)\s+"
        r"(?:swaps?|forwards?|futures|options?|collars?|derivatives?))\b",
    ),
    "cr": compile_phrase(
        r"\b(?:credit\s+derivatives?|credit\s+default\s+swaps?|risk\s+participation\s+(?:agreements?|transactions?|arrangements?)|"
        r"swap\s+participations?|swap\s+guarantees?|credit\s+risk\s+transfer|"
        r"first\s+to\s+default|credit\s+protection\s+(?:swaps?|contracts?|derivatives?))\b",
    ),
    "eq": compile_phrase(
        r"\b(?:equity\s+(?:swaps?|contracts?|derivatives?|forwards?|options?|collars?|(?:call|put)\s+options?|(?:put\s+and\s+call|call\s+and\s+put)\s+options?|hedges?|futures)|"
        r"(?:equity|stock)\s+index\s+(?:swaps?|forwards?|futures|options?|derivatives?)|"
        r"index\s+futures?|collar\s+strateg(?:y|ies)|prepaid\s+forwards?|"
        r"(?:preferred\s+stock\s+|common\s+stock\s+|derivative\s+)?warrant\s+liabilit(?:y|ies)|"
        r"derivative\s+warrants?|warrant\s+derivatives?)\b",
    ),
}

_TBL_TRS_RE = compile_phrase(r"\btotal\s+return\s+swaps?\b")
_TBL_TRS_CTX_RE: dict[str, object] = {
    "cr": compile_phrase(
        r"\b(?:loan|credit|reference\s+obligation|senior\s+secured|credit\s+default)\b"
    ),
    "eq": compile_phrase(
        r"\b(?:common\s+stock|share\s+price|equity\s+securities|equity\s+index|deferred\s+compensation|share\s+repurchase|equity\s+investments?|foreign\s+equity|equity\s+exposure|stock\s+price|class\s+[a-z]\s+shares?)\b"
    ),
}

_CROSS_RC_FENCE_RE: dict[str, object] = {
    "ir": compile_phrase(
        r"\b(?:commodity|natural\s+gas|crude\s+oil|credit\s+default)\b"
    ),
    "fx": compile_phrase(
        r"\b(?:commodity|natural\s+gas|crude\s+oil|credit\s+default)\b"
    ),
    "cp": compile_phrase(
        r"\b(?:u\s*s\s+treasury\s+futures|foreign\s+currency\s+forward)\b"
    ),
    "cr": compile_phrase(
        r"\b(?:equity|stock|shares?|s\s+p\s+500|index|u\s*s\s+treasury|treasury\s+bonds?|municipal\s+bonds?|commitments?\s+to\s+extend\s+credit|off[\s-]balance\s+sheet\s+arrangements)\b"
    ),
    "eq": compile_phrase(
        r"\b(?:natural\s+gas|crude\s+oil|mmbtu|commodity|credit\s+default|reference\s+obligation|hedge\s+funds?|private\s+equity)\b"
    ),
}


def _tbl_rows_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.PARAGRAPH_TABLE)


def _phrase_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.PHRASE)


def _word_slot(n: str) -> SlotSet:
    return SlotSet(n, SetKind.SPANS, Level.WORD)


def _table_anchor_expr(rc: str):
    anchor = f"tbl_anchor_{rc}"
    if rc in ("cr", "eq"):
        return Union(
            SlotRef(anchor),
            NearJoin(
                SlotRef("tbl_trs_anchor"),
                Union(SlotRef("tbl_trs_ctx"), SlotRef("tbl_hdr_trs_ctx")),
                64,
            ),
        )
    return SlotRef(anchor)


def _all_fences_expr():
    hdr_flow_fence = Difference(
        SlotRef("tbl_hdr_flow"),
        NearJoin(
            SlotRef("tbl_hdr_flow"),
            Union(SlotRef("tbl_hdr_pos"), SlotRef("tbl_pos_row")),
            64,
        ),
    )
    hdr_share_fence = Difference(
        SlotRef("tbl_hdr_share"),
        NearJoin(SlotRef("tbl_hdr_share"), SlotRef("tbl_pos_row"), 64),
    )
    return Union(
        Union(
            SlotRef("tbl_flow_fence"),
            Union(SlotRef("tbl_scope_fence"), SlotRef("tbl_member_fence")),
        ),
        Union(hdr_flow_fence, hdr_share_fence),
    )


def build_table_pos_chain(rc: str) -> ChainSpec:
    anchor = f"tbl_anchor_{rc}"
    anchor_expr = _table_anchor_expr(rc)
    pos_oj = OrderedJoin((anchor_expr, SlotRef("tbl_pos_cell")), (64,))
    slots = [
        _phrase_slot(anchor),
        _word_slot("tbl_pos_cell"),
        _phrase_slot("tbl_flow_fence"),
        _phrase_slot("tbl_scope_fence"),
        _tbl_rows_slot("tbl_member_fence"),
        _tbl_rows_slot("tbl_hdr_flow"),
        _tbl_rows_slot("tbl_hdr_pos"),
        _tbl_rows_slot("tbl_hdr_share"),
        _phrase_slot("tbl_pos_row"),
        _tbl_rows_slot("table_rows"),
    ]
    if rc in ("cr", "eq"):
        slots.extend(
            [
                _phrase_slot("tbl_trs_anchor"),
                _phrase_slot("tbl_trs_ctx"),
                _tbl_rows_slot("tbl_hdr_trs_ctx"),
            ]
        )
    return ChainSpec(
        target_state=TargetState.ACTIVE_YE,
        slot_sets=tuple(slots),
        root=Within(
            Difference(
                pos_oj,
                NearJoin(pos_oj, _all_fences_expr(), 64),
            ),
            SlotRef("table_rows"),
        ),
    )


def build_table_zero_chain(rc: str) -> ChainSpec:
    anchor = f"tbl_anchor_{rc}"
    anchor_expr = _table_anchor_expr(rc)
    zero_oj = OrderedJoin((anchor_expr, SlotRef("tbl_zero_cell")), (64,))
    slots = [
        _phrase_slot(anchor),
        _word_slot("tbl_zero_cell"),
        _word_slot("tbl_pos_cell"),
        _phrase_slot("tbl_flow_fence"),
        _phrase_slot("tbl_scope_fence"),
        _tbl_rows_slot("tbl_member_fence"),
        _tbl_rows_slot("tbl_hdr_flow"),
        _tbl_rows_slot("tbl_hdr_pos"),
        _tbl_rows_slot("tbl_hdr_share"),
        _phrase_slot("tbl_pos_row"),
        _tbl_rows_slot("table_rows"),
    ]
    if rc in ("cr", "eq"):
        slots.extend(
            [
                _phrase_slot("tbl_trs_anchor"),
                _phrase_slot("tbl_trs_ctx"),
                _tbl_rows_slot("tbl_hdr_trs_ctx"),
            ]
        )
    return ChainSpec(
        target_state=TargetState.NONE_AT_ANCHOR,
        slot_sets=tuple(slots),
        root=Within(
            Difference(
                zero_oj,
                NearJoin(
                    zero_oj, Union(SlotRef("tbl_pos_cell"), _all_fences_expr()), 64
                ),
            ),
            SlotRef("table_rows"),
        ),
    )


def build_table_flow_chain(rc: str) -> ChainSpec:
    anchor = f"tbl_anchor_{rc}"
    anchor_expr = _table_anchor_expr(rc)
    pos_oj = OrderedJoin((anchor_expr, SlotRef("tbl_pos_cell")), (64,))
    hdr_flow_only = Difference(
        SlotRef("tbl_hdr_flow"),
        NearJoin(
            SlotRef("tbl_hdr_flow"),
            Union(SlotRef("tbl_hdr_pos"), SlotRef("tbl_pos_row")),
            64,
        ),
    )
    flow_gate = Union(SlotRef("tbl_flow_fence"), hdr_flow_only)
    slots = [
        _phrase_slot(anchor),
        _word_slot("tbl_pos_cell"),
        _phrase_slot("tbl_flow_fence"),
        _tbl_rows_slot("tbl_hdr_flow"),
        _tbl_rows_slot("tbl_hdr_pos"),
        _phrase_slot("tbl_pos_row"),
        _tbl_rows_slot("table_rows"),
    ]
    if rc in ("cr", "eq"):
        slots.extend(
            [
                _phrase_slot("tbl_trs_anchor"),
                _phrase_slot("tbl_trs_ctx"),
                _tbl_rows_slot("tbl_hdr_trs_ctx"),
            ]
        )
    return ChainSpec(
        target_state=TargetState.INACTIVE,
        slot_sets=tuple(slots),
        root=Within(
            NearJoin(pos_oj, flow_gate, 64),
            SlotRef("table_rows"),
        ),
    )


TABLE_POS_CHAINS: dict[str, ChainSpec] = {
    rc: build_table_pos_chain(rc) for rc in ("ir", "fx", "cp", "cr", "eq")
}
TABLE_ZERO_CHAINS: dict[str, ChainSpec] = {
    rc: build_table_zero_chain(rc) for rc in ("ir", "fx", "cp", "cr", "eq")
}
TABLE_FLOW_CHAINS: dict[str, ChainSpec] = {
    rc: build_table_flow_chain(rc) for rc in ("ir", "fx", "cp", "cr", "eq")
}


def _match_tok_spans(
    pat, text: str, tb: list[tuple[int, int]], doc_id: str
) -> frozenset:
    out = []
    for m in pat.finditer(text):
        cs, ce = m.start(), m.end()
        s_i = e_i = None
        for idx, (ts, te) in enumerate(tb):
            if te > cs and ts < ce:
                if s_i is None:
                    s_i = idx
                e_i = idx + 1
        if s_i is not None:
            out.append((doc_id, s_i, e_i))
    return frozenset(out)


def extract_table_blocks(raw_html: str) -> list[dict[str, object]]:
    """Extract non-exhibit table_row blocks with col_year_map from raw HTML/text."""
    if "<table" not in raw_html.lower() and "|" not in raw_html:
        return []
    blocks = split_sections_and_blocks(raw_html)
    out: list[dict[str, object]] = []
    for blk in blocks:
        if blk.get("kind") != "table_row":
            continue
        if blk.get("is_exhibit"):
            continue
        if not blk.get("col_year_map"):
            continue
        out.append(blk)
    return out


def eval_table_blocks_for_class(
    table_blocks: Sequence[dict[str, object]],
    doc_id: str,
    fy: int,
    rc: str,
) -> dict[str, int]:
    """Evaluate Stage B ChainSpec table-cell bindings for one risk class."""
    pos_chain = TABLE_POS_CHAINS[rc]
    zero_chain = TABLE_ZERO_CHAINS[rc]
    flow_chain = TABLE_FLOW_CHAINS[rc]
    anchor_re = TBL_ANCHOR_RE[rc]
    cross_re = _CROSS_RC_FENCE_RE[rc]
    anchor_slot = f"tbl_anchor_{rc}"

    pos_nz = pos_z = prior_only = flow_nz = tbl_cnt = 0
    seen_tbl_hdrs = set()
    cur_hdr = None
    cur_sec_row = ""

    for blk in table_blocks:
        hdr_txt = str(blk.get("hdr_txt", ""))
        if hdr_txt != cur_hdr:
            cur_hdr = hdr_txt
            cur_sec_row = ""
        cells: list[str] = list(blk.get("cells", []))  # type: ignore[arg-type]
        if not cells or any(len(c) > 120 for c in cells):
            continue
        rt = str(blk.get("text", ""))
        has_num_cell = any(
            _is_nonzero_cell(c) or _is_zero_cell(c) for c in cells if c.strip()
        )
        if not has_num_cell and len(rt) < 80:
            if (
                anchor_re.search(rt) or (rc in ("cr", "eq") and _TBL_TRS_RE.search(rt))
            ) and "[Member]" not in rt:
                cur_sec_row = rt
            elif _SEC_HDR_DOMAIN_RE.search(rt):
                cur_sec_row = ""
            continue
        if cur_sec_row and not anchor_re.search(rt) and not _TOTAL_ROW_RE.search(rt):
            rt = f"{cur_sec_row} {rt}"
            cells[0] = f"{cur_sec_row} {cells[0]}"
        if _TOTAL_ROW_RE.search(str(blk.get("text", ""))):
            cur_sec_row = ""

        has_early = _has_early_jan_feb_next_fy(hdr_txt, fy)
        eff_cur = str(fy + 1 if has_early else fy)
        col_year_map: dict[int, str] = dict(blk.get("col_year_map", {}))  # type: ignore[arg-type]
        hdr_pos = bool(blk.get("hdr_pos", False)) or _is_tbl_pos_hdr(hdr_txt)
        hdr_flow = bool(blk.get("hdr_flow", False)) or (
            bool(_TBL_FLOW_HDR_MATCHER.search(hdr_txt)) and not hdr_pos
        )
        is_matur_tbl = (
            any(t.startswith("matur") for t in tokenize_alnum(hdr_txt))
            or sum(
                1
                for _y in set(col_year_map.values())
                if _y.isdigit() and fy + 1 <= int(_y) <= fy + 5
            )
            >= 3
        ) and not hdr_flow
        single_yr_cur = (
            (not hdr_flow)
            and len(set(col_year_map.values())) == 1
            and eff_cur in col_year_map.values()
        )
        matur_futs = {str(fy + _k) for _k in range(1, 6)} if is_matur_tbl else set()
        # hdr_pos computed above

        tb = [(ts, te) for ts, te, _ in tokenize_with_spans(rt)]
        if not tb:
            continue
        row_span = (doc_id, 0, len(tb))
        row_set = frozenset([row_span])

        anchor_spans = _match_tok_spans(anchor_re, rt, tb, doc_id)
        trs_spans = (
            _match_tok_spans(_TBL_TRS_RE, rt, tb, doc_id)
            if rc in ("cr", "eq")
            else frozenset()
        )
        trs_ctx_spans = (
            _match_tok_spans(_TBL_TRS_CTX_RE[rc], rt, tb, doc_id)
            if rc in ("cr", "eq")
            else frozenset()
        )
        hdr_trs_ctx_spans = (
            row_set
            if (rc in ("cr", "eq") and _TBL_TRS_CTX_RE[rc].search(hdr_txt))
            else frozenset()
        )

        pos_cell_spans = set()
        zero_cell_spans = set()
        has_prior = False
        offset = 0
        for c_i, cell in enumerate(cells):
            cs = cell.strip()
            if not cs:
                continue
            pos_in_rt = rt.find(cs, offset)
            c_start = pos_in_rt if pos_in_rt >= 0 else offset
            c_end = c_start + len(cs)
            offset = c_end
            yr = col_year_map.get(c_i)
            if yr is None and cs and cs not in ("$", "€", "£", "(", ")"):
                for _off in (1, 2):
                    _j = c_i - _off
                    if _j < 0:
                        break
                    if _j in col_year_map:
                        yr = col_year_map[_j]
                        break
                    if cells[_j].strip() not in ("", "$", "€", "£", "("):
                        break
            if (
                yr == eff_cur
                or (single_yr_cur and c_i >= 1)
                or (is_matur_tbl and yr in matur_futs)
            ):
                cs_eval = cs
                if cs_eval.startswith("(") and not cs_eval.endswith(")"):
                    if any(
                        cells[k].strip().startswith(")")
                        for k in range(c_i + 1, min(len(cells), c_i + 3))
                    ):
                        cs_eval = cs_eval + ")"
                is_nz = _is_nonzero_cell(cs_eval)
                is_z = (not is_nz) and _is_zero_cell(cs_eval)
                if is_nz or is_z:
                    t_s = t_e = None
                    for idx, (ts, te) in enumerate(tb):
                        if te > c_start and ts < c_end:
                            if t_s is None:
                                t_s = idx
                            t_e = idx + 1
                    if t_s is not None:
                        sp = (doc_id, t_s, t_e)
                    else:
                        prev_idx = sum(1 for _, te in tb if te <= c_start)
                        sp = (doc_id, prev_idx, prev_idx)
                    if is_nz:
                        pos_cell_spans.add(sp)
                    else:
                        zero_cell_spans.add(sp)
            elif yr is not None and yr.isdigit() and int(yr) < int(eff_cur):
                if _is_nonzero_cell(cs):
                    has_prior = True

        scope_spans = _match_tok_spans(
            _SCOPE_FENCE_RE, rt, tb, doc_id
        ) | _match_tok_spans(cross_re, rt, tb, doc_id)
        if rc == "cr" and _HDR_CR_COMMIT.search(hdr_txt):
            scope_spans = scope_spans | row_set
        if _HDR_PENSION.search(hdr_txt):
            scope_spans = scope_spans | row_set
        if _HDR_FV_GAINS.search(hdr_txt) and "losses" in hdr_txt.lower():
            scope_spans = scope_spans | row_set
        if _HDR_AMOUNT_OF.search(hdr_txt) and (
            "gain" in hdr_txt.lower() or "loss" in hdr_txt.lower()
        ):
            scope_spans = scope_spans | row_set
        flow_spans = _match_tok_spans(_FLOW_ROW_RE, rt, tb, doc_id)
        pos_row_spans = _match_tok_spans(_POS_ROW_RE, rt, tb, doc_id)

        sets = {
            "table_rows": row_set,
            anchor_slot: anchor_spans,
            "tbl_pos_cell": frozenset(pos_cell_spans),
            "tbl_zero_cell": frozenset(zero_cell_spans),
            "tbl_flow_fence": flow_spans,
            "tbl_scope_fence": scope_spans,
            "tbl_member_fence": row_set if "[Member]" in rt else frozenset(),
            "tbl_hdr_flow": row_set if hdr_flow else frozenset(),
            "tbl_hdr_pos": row_set if hdr_pos else frozenset(),
            "tbl_hdr_share": row_set if _HDR_SHARE_RE.search(hdr_txt) else frozenset(),
            "tbl_pos_row": pos_row_spans,
        }
        if rc in ("cr", "eq"):
            sets["tbl_trs_anchor"] = trs_spans
            sets["tbl_trs_ctx"] = trs_ctx_spans
            sets["tbl_hdr_trs_ctx"] = hdr_trs_ctx_spans

        pos_res = evaluate_chain(
            pos_chain, {ss.name: sets[ss.name] for ss in pos_chain.slot_sets}
        )
        if pos_res.value:
            pos_nz += 1
            seen_tbl_hdrs.add(hdr_txt[:80])
        else:
            flow_res = evaluate_chain(
                flow_chain, {ss.name: sets[ss.name] for ss in flow_chain.slot_sets}
            )
            if flow_res.value:
                flow_nz += 1
            zero_res = evaluate_chain(
                zero_chain, {ss.name: sets[ss.name] for ss in zero_chain.slot_sets}
            )
            if zero_res.value:
                pos_z += 1
            if has_prior:
                prior_only += 1

    tbl_cnt = len(seen_tbl_hdrs)
    tz = 1 if (pos_z > 0 and pos_nz == 0) else 0
    return {
        "pos_nz": pos_nz,
        "pos_z": pos_z,
        "prior_only": prior_only,
        "flow_nz": flow_nz,
        "tbl_cnt": tbl_cnt,
        "tz": tz,
    }
