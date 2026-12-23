#!/usr/bin/env python3
"""Two-Stage Query Compiler & Optimizer.
Stage A lowers templates into deduplicated, Gate-valid flat EFTS
candidate leaves; Stage B matches locally across section, paragraph
or table row, sentence, and token spans.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from html.parser import HTMLParser

from derivative_user.engine.families.eftsleaf import PRICED_WIDTHS

_WS_RE = re.compile(r"\s+")
_NEAR_STRIP_RE = re.compile(r"\bNEAR\(\d+\)")
_TAG_RE = re.compile(r"<[^>]+>")
_SEP_CELL_RE = re.compile(r"[-:\s]+")
_PARA_SPLIT_RE = re.compile(r"(?<!\d)\.(?!\d)\s+|;\s+|\n+")


# ---------------------------------------------------------------------------
# Constants, Tokenization & Defaults
# ---------------------------------------------------------------------------

HIGH_CARDINALITY_PRUNE: set[str] = {
    "we",
    "our",
    "the",
    "a",
    "an",
    "any",
    "such",
    "company",
    "registrant",
    "may",
    "might",
    "could",
    "would",
    "can",
    "will",
    "do",
    "does",
    "did",
    "not",
    "no",
    "never",
    "neither",
    "nor",
    "have",
    "has",
    "had",
    "were",
    "was",
    "are",
    "is",
    "be",
    "been",
    "into",
    "of",
    "for",
    "with",
    "to",
    "from",
    "on",
    "at",
    "in",
    "by",
    "as",
}

MODAL_TOKENS: set[str] = {"may", "might", "could", "would", "can"}
NEGATION_PHRASES: tuple[tuple[str, ...], ...] = (
    ("do", "not"),
    ("does", "not"),
    ("did", "not"),
    ("have", "not"),
    ("has", "not"),
    ("had", "not"),
    ("no", "longer"),
    ("not",),
    ("never",),
    ("none",),
    ("without",),
)
PAST_EXIT_VERBS: set[str] = {
    "terminated",
    "settled",
    "expired",
    "extinguished",
    "unwound",
    "closed",
    "cancelled",
    "canceled",
    "redeemed",
    "reclassified",
    "mature",
    "matured",
    "discontinued",
}
PAST_TIME_PREFIXES: set[str] = {"last", "prior", "previous", "formerly", "historically"}
CURRENT_TIME_PREFIXES: set[str] = {"this", "current", "present", "at", "as", "on"}

ZERO_TOKENS: set[str] = {"zero", "none", "nil", "0", "0.0", "0.00", "-"}

NAKED_GENERIC_SUFFIXES: set[str] = {
    "contract",
    "contracts",
    "agreement",
    "agreements",
    "instrument",
    "instruments",
    "arrangement",
    "arrangements",
    "position",
    "positions",
    "obligation",
    "obligations",
}

DEFAULT_OLD2_GAP_AFTER: dict[str, tuple[int, int]] = {
    "time_prefix": (0, 2),
    "year_anchor": (0, 3),
    "subject": (0, 0),  # 0 for actual_use; (0, 2) when modal/negation active
    "optional_aux_neg": (0, 2),
    "verb": (0, 3),
    "optional_adj": (0, 2),
    "glue_words": (0, 4),
    "instrument_prefix": (0, 0),
    "derivative_core": (0, 0),
}

SCALE_FACTORS: tuple[tuple[re.Pattern, float], ...] = (
    (re.compile(r"\bin\s+billions\b", re.I), 1e9),
    (re.compile(r"\bin\s+millions\b", re.I), 1e6),
    (re.compile(r"\bin\s+thousands\b", re.I), 1e3),
)

# Tokenizes words, hyphen/slash compounds as sub-tokens, and preserves numeric decimals/commas
TOKEN_RE = re.compile(
    r"\$?[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?|[a-zA-Z0-9]+(?:'[a-zA-Z0-9]+)?"
)
NUM_RE = re.compile(r"^\$?([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)$")
YEAR_RE = re.compile(r"\b(19[89][0-9]|20[0-3][0-9])\b")
DATE_RE = re.compile(
    r"\b(?:december|january|march|june|september|\d{1,2}/\d{1,2}/)\s*\d{0,2},?\s*(19[89][0-9]|20[0-3][0-9])\b",
    re.I,
)


def normalize_token(tok: str) -> str:
    t = tok.lower().replace("\u2019", "'").replace("\u2018", "'")
    if t.startswith("$"):
        t = t[1:]
    # Strip possessive 's while keeping core word; keep contraction stem
    if t.endswith("'s") and len(t) > 2:
        t = t[:-2]
    return t


def tokenize_with_offsets(text: str) -> tuple[list[str], list[int]]:
    """Return normalized tokens and their character start offsets."""
    toks: list[str] = []
    offs: list[int] = []
    for m in TOKEN_RE.finditer(text):
        nt = normalize_token(m.group(0))
        if nt:
            toks.append(nt)
            offs.append(m.start())
    return toks, offs


def parse_amount_token(tok: str, scale: float = 1.0) -> float | None:
    t = normalize_token(tok)
    if t in ZERO_TOKENS:
        return 0.0
    m = NUM_RE.match(t)
    if not m:
        return None
    val = float(m.group(1).replace(",", ""))
    return val * scale


# ---------------------------------------------------------------------------
# Stage A: Schemas, Gate 2/7 Validator, CSE & Superset-First LeafRegistry
# ---------------------------------------------------------------------------


@dataclass
class SlotSpec:
    name: str
    terms: list[str]
    optional: bool = False
    gap_after: tuple[int, int] | None = None
    preserve_local: bool = False
    role: str = (
        "core"  # core | subject | aux_neg | verb | adj | glue | prefix | time | year
    )


@dataclass
class EFTSLeafIR:
    leaf_id: str
    canonical_key: str
    query_str: str
    near_pairs: list[tuple[str, str, int]] = field(default_factory=list)
    and_terms: list[str] = field(default_factory=list)
    or_group: list[str] = field(default_factory=list)
    not_terms: list[str] = field(default_factory=list)
    max_near_d: int = 0
    risk_class: str = "shared"


@dataclass
class LocalSpanIR:
    template_id: str
    risk_class: str
    boundary: str = "sentence"  # sentence | table_row | section_cross_para
    slots: list[SlotSpec] = field(default_factory=list)
    max_total_span: int = 14
    intent: str = "ACTIVE"  # ACTIVE | HYPOTHETICAL_POLICY | EXPRESS_NON_USE | EXITED
    require_year_bind: bool = False
    naked_suffix_ban: bool = True
    stage_a_keys: list[str] = field(default_factory=list)


def validate_efts_leaf(
    leaf: EFTSLeafIR, width_basis: dict[int, str] | None = None
) -> list[str]:
    """Enforce Gate 2/7 EFTS syntax & anti-loose-chain assertions (unified with families.eftsleaf.PRICED_WIDTHS)."""
    errs: list[str] = []
    q = leaf.query_str.strip()
    if "(" in q or ")" in q:
        # Only NEAR(d) parentheses are allowed
        stripped = _NEAR_STRIP_RE.sub("", q)
        if "(" in stripped or ")" in stripped:
            errs.append("grouping_parentheses_disallowed")
    if "'" in q or "\u2019" in q:
        errs.append("apostrophe_disallowed_in_efts")
    for a, b, d in leaf.near_pairs:
        if d not in PRICED_WIDTHS and not (width_basis and width_basis.get(d)):
            errs.append(f"near_width_unpriced:{d}")
        if " " in a or " " in b or '"' in a or '"' in b:
            errs.append(f"near_requires_two_bare_tokens:{a},{b}")
    if leaf.near_pairs and (leaf.or_group or leaf.and_terms):
        # Gate 2/7 rule: NEAR(w) cannot mix with quoted phrases / AND / OR in one leaf
        if any('"' in t or " " in t for t in leaf.and_terms) or leaf.or_group:
            errs.append("near_cannot_mix_with_quotes_or_boolean")
    if leaf.not_terms:
        errs.append("document_level_not_disallowed_for_local_negation")
    # Naked generic suffix ban
    core_tokens = set()
    for a, b, _ in leaf.near_pairs:
        core_tokens.update((a.lower(), b.lower()))
    for t in leaf.and_terms + leaf.or_group:
        core_tokens.update(t.lower().strip('"').split())
    if core_tokens and core_tokens.issubset(NAKED_GENERIC_SUFFIXES):
        errs.append("naked_generic_suffix_banned")
    return errs


def canonicalize_leaf_ast(
    near_pairs: Sequence[tuple[str, str, int]],
    and_terms: Sequence[str],
    or_group: Sequence[str],
) -> str:
    payload = {
        "near": sorted((a.lower(), b.lower(), int(d)) for a, b, d in near_pairs),
        "and": sorted(t.lower().strip() for t in and_terms),
        "or": sorted(t.lower().strip() for t in or_group),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class LeafRegistry:
    """Deduplicates Stage A EFTS leaves via CSE and supports superset-first local lookup."""

    def __init__(self) -> None:
        self.leaves: dict[str, EFTSLeafIR] = {}
        self.cache: dict[
            str, dict
        ] = {}  # canonical_key -> {query_str, total_hits, capped_at_10k, doc_ids, postings}

    def register(self, leaf: EFTSLeafIR) -> EFTSLeafIR:
        errs = validate_efts_leaf(leaf)
        if errs:
            raise ValueError(f"Gate 2/7 violation for {leaf.leaf_id}: {errs}")
        if leaf.canonical_key in self.leaves:
            return self.leaves[leaf.canonical_key]
        self.leaves[leaf.canonical_key] = leaf
        return leaf

    def store_hits(
        self,
        canonical_key: str,
        doc_ids: set[str],
        postings: dict[str, list[int]] | None = None,
        capped: bool = False,
    ) -> None:
        leaf = self.leaves[canonical_key]
        self.cache[canonical_key] = {
            "query_str": leaf.query_str,
            "total_hits": len(doc_ids),
            "capped_at_10k": capped or len(doc_ids) >= 10000,
            "doc_ids": set(doc_ids),
            "postings": postings or {},
        }

    def find_superset_for(self, a: str, b: str, d: int) -> str | None:
        """Return canonical_key of an already-cached broader NEAR(d_sup >= d) leaf if available."""
        al, bl = a.lower(), b.lower()
        best_k = None
        best_d = 10**9
        for ck, lf in self.leaves.items():
            if len(lf.near_pairs) == 1 and not lf.and_terms and not lf.or_group:
                la, lb, ld = lf.near_pairs[0]
                if (
                    la.lower() == al
                    and lb.lower() == bl
                    and ld >= d
                    and ck in self.cache
                ):
                    if ld < best_d:
                        best_d, best_k = ld, ck
        return best_k


def compile_old2_template(
    template_id: str,
    risk_class: str,
    slot_values: Sequence[str],
    intent: str = "ACTIVE",
    boundary: str = "sentence",
    require_year_bind: bool = False,
    registry: LeafRegistry | None = None,
) -> tuple[list[EFTSLeafIR], LocalSpanIR]:
    """
    Compile a 9-slot `old2` array into Stage A `EFTSLeafIR` leaves
    (CSE-deduplicated) + Stage B `LocalSpanIR`.
    """
    if len(slot_values) != 9:
        raise ValueError(f"Expected 9 old2 slots, got {len(slot_values)}")

    names = [
        "time_prefix",
        "year_anchor",
        "subject",
        "optional_aux_neg",
        "verb",
        "optional_adj",
        "glue_words",
        "instrument_prefix",
        "derivative_core",
    ]
    roles = [
        "time",
        "year",
        "subject",
        "aux_neg",
        "verb",
        "adj",
        "glue",
        "prefix",
        "core",
    ]
    optional_flags = [True, True, True, True, False, True, True, False, False]

    has_aux_neg = bool(slot_values[3].strip())
    slots: list[SlotSpec] = []
    for idx, (nm, val, opt, rl) in enumerate(
        zip(names, slot_values, optional_flags, roles)
    ):
        toks = [normalize_token(t) for t in TOKEN_RE.findall(val) if normalize_token(t)]
        gap = DEFAULT_OLD2_GAP_AFTER[nm]
        if nm == "subject" and has_aux_neg:
            gap = (0, 2)
        if boundary == "section_cross_para" and nm == "verb":
            gap = (0, 8)
        slots.append(
            SlotSpec(
                name=nm,
                terms=toks,
                optional=opt,
                gap_after=gap,
                preserve_local=(
                    nm in ("optional_aux_neg", "time_prefix", "year_anchor")
                ),
                role=rl,
            )
        )

    # Naked generic suffix ban at compile time
    core_toks = set(slots[8].terms)
    prefix_toks = set(slots[7].terms)
    if not core_toks:
        raise ValueError(f"Template {template_id} has empty derivative_core")
    if core_toks.issubset(NAKED_GENERIC_SUFFIXES) and not prefix_toks:
        raise ValueError(f"Naked generic suffix banned in {template_id}: {core_toks}")

    # Stage A lowering: prune high-cardinality slots, build tight 2-token NEAR links
    pref_tok = next(
        (t for t in slots[7].terms if t not in HIGH_CARDINALITY_PRUNE), None
    )
    core_tok = next(
        (t for t in slots[8].terms if t not in HIGH_CARDINALITY_PRUNE), None
    )
    verb_tok = next(
        (t for t in slots[4].terms if t not in HIGH_CARDINALITY_PRUNE), None
    )

    stage_a_leaves: list[EFTSLeafIR] = []
    if pref_tok and core_tok and pref_tok != core_tok:
        d_pc = 6
        q = f"{pref_tok} NEAR({d_pc}) {core_tok}"
        ck = canonicalize_leaf_ast([(pref_tok, core_tok, d_pc)], [], [])
        lf = EFTSLeafIR(
            leaf_id=f"{risk_class}_{pref_tok}_{core_tok}_n{d_pc}",
            canonical_key=ck,
            query_str=q,
            near_pairs=[(pref_tok, core_tok, d_pc)],
            max_near_d=d_pc,
            risk_class=risk_class,
        )
        if registry is not None:
            lf = registry.register(lf)
        stage_a_leaves.append(lf)

    if verb_tok and core_tok and verb_tok != core_tok:
        d_vc = 15
        q = f"{verb_tok} NEAR({d_vc}) {core_tok}"
        ck = canonicalize_leaf_ast([(verb_tok, core_tok, d_vc)], [], [])
        lf = EFTSLeafIR(
            leaf_id=f"{risk_class}_{verb_tok}_{core_tok}_n{d_vc}",
            canonical_key=ck,
            query_str=q,
            near_pairs=[(verb_tok, core_tok, d_vc)],
            max_near_d=d_vc,
            risk_class=risk_class,
        )
        if registry is not None:
            lf = registry.register(lf)
        stage_a_leaves.append(lf)

    span_ir = LocalSpanIR(
        template_id=template_id,
        risk_class=risk_class,
        boundary=boundary,
        slots=slots,
        max_total_span=14,
        intent=intent,
        require_year_bind=require_year_bind,
        naked_suffix_ban=True,
        stage_a_keys=[lf.canonical_key for lf in stage_a_leaves],
    )
    return stage_a_leaves, span_ir


# ---------------------------------------------------------------------------
# Stage B: Hierarchical Document Parser, Numeric/Year-Chain & LocalSpanIR Matcher
# ---------------------------------------------------------------------------


@dataclass
class SpanMatch:
    template_id: str
    matched: bool
    intent: str
    boundary: str
    polarity: str  # affirmative | negated
    modality: str  # actual | modal
    tense: str  # current | past_exited
    slot_positions: dict[str, int] = field(default_factory=dict)
    total_span: int = 0
    bound_year: str | None = None
    amounts: list[float] = field(default_factory=list)
    rejection_reason: str | None = None


class _HTMLBlockAndTableParser(HTMLParser):
    """Parse HTML into ordered paragraph text chunks and structured <table> matrices (with colspan & rowspan)."""

    _BLOCK_BREAK_TAGS = frozenset(
        {"p", "div", "br", "h1", "h2", "h3", "h4", "h5", "h6", "li", "hr", "blockquote"}
    )

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.events: list[
            tuple[str, object]
        ] = []  # ("text", str) | ("table", List[List[str]])
        self._para_buf: list[str] = []
        self._in_table = 0
        self._in_row = False
        self._in_cell = False
        self._in_skip = 0
        self._cur_table: list[list[str]] = []
        self._cur_row: list[str] = []
        self._cur_cell: list[str] = []
        self._cur_colspan = 1
        self._cur_rowspan = 1
        self._col_idx = 0
        self._pending_rowspans: dict[int, tuple[int, str]] = {}

    def _flush_para(self) -> None:
        if self._para_buf:
            txt = _WS_RE.sub(" ", "".join(self._para_buf)).strip()
            if txt:
                self.events.append(("text", txt))
            self._para_buf = []

    def _consume_pending_rowspans(self, limit_to_existing: bool = True) -> None:
        while self._col_idx in self._pending_rowspans:
            rem, rtxt = self._pending_rowspans[self._col_idx]
            self._cur_row.append(rtxt)
            if rem > 1:
                self._pending_rowspans[self._col_idx] = (rem - 1, rtxt)
            else:
                del self._pending_rowspans[self._col_idx]
            self._col_idx += 1
        if not limit_to_existing and self._pending_rowspans:
            max_c = max(self._pending_rowspans)
            while self._col_idx <= max_c:
                if self._col_idx in self._pending_rowspans:
                    rem, rtxt = self._pending_rowspans[self._col_idx]
                    self._cur_row.append(rtxt)
                    if rem > 1:
                        self._pending_rowspans[self._col_idx] = (rem - 1, rtxt)
                    else:
                        del self._pending_rowspans[self._col_idx]
                else:
                    self._cur_row.append("")
                self._col_idx += 1

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._in_skip += 1
            return
        if self._in_skip:
            return
        if t == "table":
            if self._in_table == 0:
                self._flush_para()
                self._cur_table = []
                self._pending_rowspans = {}
            self._in_table += 1
        elif self._in_table > 0:
            if t == "tr":
                self._in_row = True
                self._cur_row = []
                self._col_idx = 0
            elif t in ("td", "th") and self._in_row:
                self._in_cell = True
                self._cur_cell = []
                cs = 1
                rs = 1
                for k, v in attrs:
                    kl = k.lower()
                    if kl == "colspan" and v:
                        try:
                            cs = max(1, min(32, int(str(v).strip())))
                        except ValueError:
                            cs = 1
                    elif kl == "rowspan" and v:
                        try:
                            rs = max(1, min(32, int(str(v).strip())))
                        except ValueError:
                            rs = 1
                self._cur_colspan = cs
                self._cur_rowspan = rs
            elif t == "br" and self._in_cell:
                self._cur_cell.append(" ")
        else:
            if t in self._BLOCK_BREAK_TAGS:
                self._flush_para()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style") and self._in_skip > 0:
            self._in_skip -= 1
            return
        if self._in_skip:
            return
        if t == "table" and self._in_table > 0:
            self._in_table -= 1
            if self._in_table == 0:
                if self._in_cell:
                    self._finish_cell()
                if self._in_row:
                    self._consume_pending_rowspans(limit_to_existing=False)
                    if self._cur_row:
                        self._cur_table.append(self._cur_row)
                    self._cur_row = []
                self._in_row = False
                self._pending_rowspans = {}
                if self._cur_table:
                    self.events.append(("table", self._cur_table))
                self._cur_table = []
        elif self._in_table > 0:
            if t in ("td", "th") and self._in_cell:
                self._finish_cell()
            elif t == "tr" and self._in_row:
                if self._in_cell:
                    self._finish_cell()
                self._consume_pending_rowspans(limit_to_existing=False)
                if any(c.strip() for c in self._cur_row):
                    self._cur_table.append(self._cur_row)
                self._cur_row = []
                self._in_row = False
        else:
            if t in self._BLOCK_BREAK_TAGS:
                self._flush_para()

    def _finish_cell(self) -> None:
        self._consume_pending_rowspans(limit_to_existing=True)
        txt = _WS_RE.sub(" ", "".join(self._cur_cell)).strip()
        pad = (
            txt
            if (
                self._cur_colspan > 1
                and YEAR_RE.search(txt)
                and not NUM_RE.match(normalize_token(txt).lstrip("$"))
            )
            else ""
        )
        for k in range(self._cur_colspan):
            val = txt if k == 0 else pad
            self._cur_row.append(val)
            if self._cur_rowspan > 1:
                self._pending_rowspans[self._col_idx] = (self._cur_rowspan - 1, val)
            self._col_idx += 1
        self._cur_cell = []
        self._in_cell = False
        self._cur_colspan = 1
        self._cur_rowspan = 1

    def handle_data(self, data: str) -> None:
        if self._in_skip:
            return
        if self._in_table > 0:
            if self._in_cell:
                self._cur_cell.append(data)
        else:
            self._para_buf.append(data)

    def close(self) -> None:
        super().close()
        self._flush_para()


_TBL_EXHIBIT_RE = re.compile(
    r"\b(?:exhibit\s+no\.?|exhibit\s+index|incorporated\s+by\s+reference)\b", re.I
)
_TBL_EXH_NUM_RE = re.compile(r"^(?:3|4|10|21|23|24|31|32|99|101)\.\d+$")
_TBL_PERIOD_ENDED_RE = re.compile(
    r"\b(?:years?\s+ended|three\s+months\s+ended|twelve\s+months\s+ended|for\s+the\s+(?:year|period)s?\s+ended)\b",
    re.I,
)
_TBL_AS_OF_RE = re.compile(
    r"\b(?:as\s+of|at\s+(?:december|january|february|march|june|september))\b", re.I
)
_TBL_POS_HDR_RE = re.compile(
    r"\b(?:balance\s+sheets?|fair\s+value(?!\s+(?:gains?|loss(?:es)?|changes?))|notional|outstanding|carrying\s+(?:amount|value)|assets|liabilities)\b",
    re.I,
)
_TBL_FLOW_HDR_RE = re.compile(
    r"\b(?:statements?\s+of\s+(?:operations|income|comprehensive\s+income|cash\s+flows)|"
    r"gains?\s*(?:or\s+)?\(?loss(?:es)?\)?|realized|unrealized|amortization|"
    r"reclassified\s+from\s*(?:aoci|accumulated\s+oci))\b",
    re.I,
)


def _header_row_limit(tbl: list[list[str]]) -> int:
    """Return index after all leading header rows (handles >5 header rows)."""
    limit = 0
    for idx, row in enumerate(tbl[:25]):
        non_empty = [c.strip() for c in row if c.strip()]
        if not non_empty:
            limit = idx + 1
            continue
        has_data_num = any(
            NUM_RE.match(normalize_token(c).lstrip("$"))
            and not YEAR_RE.fullmatch(c.strip())
            for c in non_empty
        )
        if has_data_num and idx >= 1:
            break
        limit = idx + 1
    return max(min(len(tbl), 5), limit)


def _extract_table_col_years(tbl: list[list[str]]) -> tuple[dict[int, str], list[str]]:
    col_year_map: dict[int, str] = {}
    hdr_end = _header_row_limit(tbl)
    for row in tbl[:hdr_end]:
        for c_i, cell in enumerate(row):
            yrs = YEAR_RE.findall(cell)
            if yrs:
                col_year_map[c_i] = yrs[-1]
    seen: set[str] = set()
    col_years: list[str] = []
    for c_i in sorted(col_year_map):
        yr = col_year_map[c_i]
        if yr not in seen:
            seen.add(yr)
            col_years.append(yr)
    return col_year_map, col_years


def split_sections_and_blocks(text: str) -> list[dict[str, object]]:
    """
    Parse raw/HTML/Markdown filing text into sections -> paragraphs & table rows,
    parsing actual HTML <table><tr><td>/<th> blocks (with colspan) and Markdown
    pipe tables, inheriting table caption/header scale multipliers and column date headers.
    """
    clean = html.unescape(text)
    blocks: list[dict[str, object]] = []
    cur_scale = 1.0
    cur_col_years: list[str] = []

    if "<table" in clean.lower():
        parser = _HTMLBlockAndTableParser()
        try:
            parser.feed(clean)
            parser.close()
        except Exception:
            parser = None
        if parser is not None and parser.events:
            for kind, payload in parser.events:
                if kind == "text":
                    txt = str(payload)
                    for pat, fac in SCALE_FACTORS:
                        if pat.search(txt):
                            cur_scale = fac
                    blocks.append(
                        {
                            "kind": "paragraph",
                            "text": txt,
                            "scale": cur_scale,
                            "col_years": list(cur_col_years),
                        }
                    )
                elif kind == "table":
                    tbl = payload  # type: ignore[assignment]
                    if not tbl:
                        continue
                    hdr_end = _header_row_limit(tbl)
                    hdr_txt = " ".join(" ".join(r) for r in tbl[:hdr_end])
                    tbl_scale = cur_scale
                    for pat, fac in SCALE_FACTORS:
                        if pat.search(hdr_txt):
                            tbl_scale = fac
                    col_year_map, col_years = _extract_table_col_years(tbl)
                    if col_years:
                        cur_col_years = col_years
                    is_exhibit = bool(_TBL_EXHIBIT_RE.search(hdr_txt)) or (
                        sum(
                            1
                            for r in tbl[:25]
                            if r and _TBL_EXH_NUM_RE.match(r[0].strip())
                        )
                        >= 2
                    )
                    has_pe = bool(_TBL_PERIOD_ENDED_RE.search(hdr_txt))
                    has_ao = bool(_TBL_AS_OF_RE.search(hdr_txt))
                    hdr_flow = (has_pe and not has_ao) or (
                        bool(_TBL_FLOW_HDR_RE.search(hdr_txt))
                        and not bool(_TBL_POS_HDR_RE.search(hdr_txt))
                    )
                    hdr_pos = bool(_TBL_POS_HDR_RE.search(hdr_txt)) and not (
                        has_pe and not has_ao
                    )
                    for row in tbl:
                        if not any(c.strip() for c in row):
                            continue
                        # Skip pure header year rows when emitting data rows
                        row_yrs = [
                            YEAR_RE.search(c).group(1) for c in row if YEAR_RE.search(c)
                        ]
                        if row_yrs and all(
                            not NUM_RE.match(normalize_token(c).lstrip("$"))
                            or YEAR_RE.fullmatch(c.strip())
                            for c in row
                            if c.strip()
                        ):
                            continue
                        row_text = " ".join(c for c in row if c.strip())
                        blocks.append(
                            {
                                "kind": "table_row",
                                "text": row_text,
                                "cells": list(row),
                                "scale": tbl_scale,
                                "col_years": list(col_years),
                                "col_year_map": dict(col_year_map),
                                "hdr_flow": hdr_flow,
                                "hdr_pos": hdr_pos,
                                "is_exhibit": is_exhibit,
                                "hdr_txt": hdr_txt,
                            }
                        )
            return blocks

    lines = clean.splitlines()
    cur_para: list[str] = []

    def flush_para() -> None:
        nonlocal cur_para
        if cur_para:
            joined = " ".join(cur_para).strip()
            if joined:
                blocks.append(
                    {
                        "kind": "paragraph",
                        "text": joined,
                        "scale": cur_scale,
                        "col_years": list(cur_col_years),
                    }
                )
            cur_para = []

    for raw_line in lines:
        line = _TAG_RE.sub(" ", raw_line).strip()
        for pat, fac in SCALE_FACTORS:
            if pat.search(line):
                cur_scale = fac
        if "|" in raw_line and raw_line.strip().startswith("|"):
            flush_para()
            cells = [c.strip() for c in raw_line.strip().strip("|").split("|")]
            if all(_SEP_CELL_RE.fullmatch(c or "-") for c in cells):
                continue
            yrs = [YEAR_RE.search(c).group(1) for c in cells if YEAR_RE.search(c)]
            if (
                yrs
                and len(yrs) >= 1
                and all(
                    not NUM_RE.match(normalize_token(c).lstrip("$"))
                    or YEAR_RE.fullmatch(c.strip())
                    for c in cells
                    if c.strip()
                )
            ):
                cur_col_years = yrs
                continue
            row_text = " ".join(cells)
            col_year_map = {1 + idx: yr for idx, yr in enumerate(cur_col_years)}
            blocks.append(
                {
                    "kind": "table_row",
                    "text": row_text,
                    "cells": cells,
                    "scale": cur_scale,
                    "col_years": list(cur_col_years),
                    "col_year_map": col_year_map,
                    "hdr_flow": False,
                    "hdr_pos": False,
                    "is_exhibit": False,
                    "hdr_txt": "",
                }
            )
        elif not line:
            flush_para()
        else:
            cur_para.append(line)
    flush_para()
    return blocks


def split_sentences(para_text: str) -> list[str]:
    # Protect decimals like 1,450.50 or 0.45 from sentence splitting
    parts = _PARA_SPLIT_RE.split(para_text)
    return [p.strip() for p in parts if p.strip()]


def _find_subseq_positions(
    tokens: list[str], phrase_toks: list[str], start_pos: int = 0
) -> list[int]:
    """Return all start indices >= start_pos where phrase_toks matches contiguously."""
    if not phrase_toks:
        return []
    m = len(phrase_toks)
    out: list[int] = []
    for i in range(start_pos, len(tokens) - m + 1):
        if tokens[i : i + m] == phrase_toks:
            out.append(i)
    return out


def match_span_in_tokens(tokens: list[str], ir: LocalSpanIR) -> SpanMatch:
    """
    Monotonic ordered slot-chain matcher over a single boundary's token list.
    Enforces per-slot `gap_after`, `max_total_span`, polarity/modality, and naked-suffix ban.
    """
    active_slots = [s for s in ir.slots if s.terms]
    if not active_slots:
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            "affirmative",
            "actual",
            "current",
            rejection_reason="empty_slots",
        )

    # Quick check: required non-optional slots must appear
    for s in active_slots:
        if not s.optional and not _find_subseq_positions(tokens, s.terms, 0):
            return SpanMatch(
                ir.template_id,
                False,
                ir.intent,
                ir.boundary,
                "affirmative",
                "actual",
                "current",
                rejection_reason=f"missing_required_slot:{s.name}",
            )

    # Backtracking monotonic alignment
    def _align(
        idx: int,
        min_pos: int,
        prev_end: int | None,
        prev_gap: tuple[int, int] | None,
        matched_pos: dict[str, tuple[int, int]],
    ) -> dict[str, tuple[int, int]] | None:
        if idx == len(active_slots):
            return matched_pos
        s = active_slots[idx]
        cands = _find_subseq_positions(tokens, s.terms, min_pos)
        for p in cands:
            if prev_end is not None and prev_gap is not None:
                gap = p - prev_end
                if gap < prev_gap[0] or gap > prev_gap[1]:
                    continue
            nxt = dict(matched_pos)
            nxt[s.name] = (p, p + len(s.terms))
            res = _align(idx + 1, p + len(s.terms), p + len(s.terms), s.gap_after, nxt)
            if res is not None:
                return res
        if s.optional:
            return _align(idx + 1, min_pos, prev_end, prev_gap, matched_pos)
        return None

    aligned = _align(0, 0, None, None, {})
    if aligned is None:
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            "affirmative",
            "actual",
            "current",
            rejection_reason="slot_order_or_gap_failed",
        )

    # Enforce global max_total_span between first matched core/subject and last slot
    starts = [v[0] for v in aligned.values()]
    ends = [v[1] for v in aligned.values()]
    span_lo = aligned.get("subject", (min(starts), 0))[0]
    span_hi = max(ends)
    total_span = span_hi - span_lo
    if total_span > ir.max_total_span:
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            "affirmative",
            "actual",
            "current",
            total_span=total_span,
            rejection_reason=f"exceeded_max_total_span:{total_span}>{ir.max_total_span}",
        )

    # Inspect full boundary tokens around span for polarity, modality, tense
    lo_ctx = max(0, min(starts) - 4)
    hi_ctx = min(len(tokens), max(ends) + 3)
    ctx_toks = tokens[lo_ctx:hi_ctx]
    ctx_set = set(ctx_toks)

    is_neg = any(
        _find_subseq_positions(ctx_toks, list(np_phr), 0) for np_phr in NEGATION_PHRASES
    )
    is_modal = bool(ctx_set & MODAL_TOKENS)
    is_past = bool(ctx_set & PAST_EXIT_VERBS) or bool(ctx_set & PAST_TIME_PREFIXES)

    polarity = "negated" if is_neg else "affirmative"
    modality = "modal" if is_modal else "actual"
    tense = "past_exited" if is_past else "current"

    # Intent gating: ACTIVE rejects negated, modal, or past-exited spans
    if ir.intent == "ACTIVE" and (is_neg or is_modal or is_past):
        reason = (
            "intent_negated"
            if is_neg
            else ("intent_modal" if is_modal else "intent_past_exited")
        )
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            polarity,
            modality,
            tense,
            slot_positions={k: v[0] for k, v in aligned.items()},
            total_span=total_span,
            rejection_reason=reason,
        )
    if ir.intent == "HYPOTHETICAL_POLICY" and not is_modal:
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            polarity,
            modality,
            tense,
            rejection_reason="missing_modal_for_policy",
        )
    if ir.intent == "EXPRESS_NON_USE" and not is_neg:
        return SpanMatch(
            ir.template_id,
            False,
            ir.intent,
            ir.boundary,
            polarity,
            modality,
            tense,
            rejection_reason="missing_negation_for_nonuse",
        )

    return SpanMatch(
        ir.template_id,
        True,
        ir.intent,
        ir.boundary,
        polarity,
        modality,
        tense,
        slot_positions={k: v[0] for k, v in aligned.items()},
        total_span=total_span,
    )


def evaluate_document_stage_b(
    text: str, spans: Sequence[LocalSpanIR], target_year: str | None = None
) -> list[SpanMatch]:
    """Evaluate all LocalSpanIR specs across parsed document blocks without cross-row/cross-paragraph bleed."""
    blocks = split_sections_and_blocks(text)
    results: list[SpanMatch] = []
    for ir in spans:
        best: SpanMatch | None = None
        if ir.boundary == "section_cross_para":
            # Link Paragraph i intro + Paragraph i+1 evidence within same section
            for i in range(len(blocks) - 1):
                if (
                    blocks[i]["kind"] == "paragraph"
                    and blocks[i + 1]["kind"] == "paragraph"
                ):
                    combined = str(blocks[i]["text"]) + " " + str(blocks[i + 1]["text"])
                    toks, _ = tokenize_with_offsets(combined)
                    m = match_span_in_tokens(toks, ir)
                    if m.matched:
                        best = m
                        break
        else:
            for blk in blocks:
                if ir.boundary == "table_row" and blk["kind"] != "table_row":
                    continue
                units = (
                    [str(blk["text"])]
                    if blk["kind"] == "table_row"
                    else split_sentences(str(blk["text"]))
                )
                for u in units:
                    toks, _ = tokenize_with_offsets(u)
                    m = match_span_in_tokens(toks, ir)
                    if m.matched:
                        # Extract amounts with inherited scale
                        scale = float(blk.get("scale", 1.0))
                        amts = [
                            a
                            for t in toks
                            if (a := parse_amount_token(t, scale)) is not None
                        ]
                        yrs = YEAR_RE.findall(u) or list(blk.get("col_years", []))
                        m.amounts = amts
                        m.bound_year = yrs[0] if yrs else None
                        if (
                            ir.require_year_bind
                            and target_year
                            and target_year not in yrs
                        ):
                            continue
                        best = m
                        break
                if best is not None:
                    break
        if best is not None:
            results.append(best)
    return results


def parse_comparative_year_chain(
    text: str,
) -> dict[str, list[tuple[str, dict[str, float]]]]:
    """
    Bind comparative numeric/zero amounts to (row_entity, {year: scaled_amount})
    across HTML/Markdown tables and comparative sentences.
    """
    out: dict[str, list[tuple[str, dict[str, float]]]] = {"tables": [], "sentences": []}
    for blk in split_sections_and_blocks(text):
        scale = float(blk.get("scale", 1.0))
        if blk["kind"] == "table_row":
            col_yrs = list(blk.get("col_years", []))
            cells = list(blk.get("cells", []))
            if col_yrs and len(cells) >= 1 + len(col_yrs):
                entity = cells[0].strip()
                ymap: dict[str, float] = {}
                for yr, c in zip(col_yrs, cells[1 : 1 + len(col_yrs)]):
                    val = parse_amount_token(
                        c.strip().split()[0] if c.strip() else "", scale
                    )
                    if val is not None:
                        ymap[yr] = val
                if ymap:
                    out["tables"].append((entity, ymap))
        else:
            for sent in split_sentences(str(blk["text"])):
                yrs = YEAR_RE.findall(sent)
                toks, _ = tokenize_with_offsets(sent)
                amts = [
                    a for t in toks if (a := parse_amount_token(t, scale)) is not None
                ]
                # Filter out raw year numbers from amount list
                yr_floats = {float(y) * scale for y in yrs} | {float(y) for y in yrs}
                clean_amts = [a for a in amts if a not in yr_floats]
                if len(yrs) >= 2 and len(clean_amts) >= 2:
                    ymap = {yr: val for yr, val in zip(yrs, clean_amts)}
                    out["sentences"].append((sent[:60], ymap))
    return out


# ---------------------------------------------------------------------------
# Section 6: Class-Specific Disambiguation Rules (IR, FX, CP, EQ)
# ---------------------------------------------------------------------------


def disambiguate_class_text(rc: str, text: str) -> dict[str, bool]:
    """
    Apply Section 6 hierarchical local disambiguation rules per risk
    class (IR, FX, CP, EQ counter-chain forms as coded below).
    """
    blocks = split_sections_and_blocks(text)
    flags: dict[str, bool] = {}
    sents = [
        s
        for blk in blocks
        for s in (
            [str(blk["text"])]
            if blk["kind"] == "table_row"
            else split_sentences(str(blk["text"]))
        )
    ]

    def has_local(sent: str, *words: str) -> bool:
        sl = sent.lower()
        return all(w in sl for w in words)

    if rc == "ir":
        flags["ir_active_leg"] = any(
            (
                has_local(s, "interest rate", "swap")
                or has_local(s, "rate lock", "commitment")
                or has_local(s, "interest rate", "collar")
            )
            and not any(
                neg in s.lower()
                for neg in ("did not", "no ", "settled", "amortiz", "may enter")
            )
            for s in sents
        )
        flags["ir_rd2_settled_aoci"] = any(
            has_local(s, "settled", "swap")
            and (has_local(s, "accumulated") or has_local(s, "amortiz"))
            for s in sents
        )
    elif rc == "fx":
        flags["fx_active_deriv"] = any(
            (
                has_local(s, "foreign currency", "forward")
                or has_local(s, "foreign currency", "derivative")
            )
            and not any(
                neg in s.lower()
                for neg in (
                    "did not",
                    "no ",
                    "may enter",
                    "expired",
                    "translation adjustment",
                )
            )
            for s in sents
        )
        flags["fx_cta_only"] = any(
            has_local(s, "translation adjustment") and not has_local(s, "derivative")
            for s in sents
        )
    elif rc == "cp":
        flags["cp_active_fin"] = any(
            (
                has_local(s, "commodity", "swap")
                or has_local(s, "crude", "collar")
                or has_local(s, "natural gas", "swap")
                or has_local(s, "contracts for differences")
            )
            and not any(
                neg in s.lower()
                for neg in (
                    "did not",
                    "no commodity",
                    "normal purchases",
                    "fuel adjustment",
                )
            )
            for s in sents
        )
        flags["cp_npns_or_tariff"] = any(
            has_local(s, "normal purchases and normal sales")
            or has_local(s, "fuel adjustment")
            or has_local(s, "fuel surcharge")
            for s in sents
        )
    elif rc == "eq":
        flags["eq_active_deriv"] = any(
            (
                has_local(s, "warrant", "liability")
                or has_local(s, "warrant", "affiliate")
                or has_local(s, "total return swap", "common stock")
                or has_local(s, "embedded derivative", "annuity")
            )
            and not any(
                neg in s.lower()
                for neg in (
                    "stockholders' equity",
                    "stockholders equity",
                    "asc 815-40",
                    "asc 718",
                    "reclassified to equity",
                    "not bifurcated",
                )
            )
            for s in sents
        )
        flags["eq_scopeout_equity_or_718"] = any(
            has_local(s, "warrant", "stockholders")
            or has_local(s, "asc 815-40")
            or has_local(s, "asc 718")
            for s in sents
        )
    return flags


# ---------------------------------------------------------------------------
# Phase 1: Full Checklist Template Inventory -> Compound Multi-Link Stage A + Stage B
# ---------------------------------------------------------------------------


@dataclass
class ChecklistTemplate:
    template_id: str
    risk_class: str
    intent: str  # ACTIVE | EXITED | RESIDUE_AMORT | EXPRESS_NON_USE | HYPOTHETICAL_POLICY | SCOPE_OUT
    family: str  # entryverb_pos | zero_template | exit_lifecycle | rd2_amort | modal_policy | scopeout | rescue_anchor
    slots: list[
        str
    ]  # 9-slot old2 array: [time_prefix, year_anchor, subject, optional_aux_neg, verb, optional_adj, glue_words, instrument_prefix, derivative_core]
    required_clauses: list[
        str
    ]  # Explicit Stage A compound phrases/tokens (AND-joined, Gate 2/7 safe)
    boundary: str = "sentence"
    require_year_bind: bool = False


CHECKLIST_TEMPLATES: list[ChecklistTemplate] = [
    # --- IR (Interest Rate): Active Position, Exits, R-D2 AOCI, Non-Use, Modal ---
    ChecklistTemplate(
        "chk_ir_entered_swap_notional",
        "ir",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "we", "", "entered", "", "into", "interest rate", "swaps"],
        ['"entered into"', '"interest rate"', '"notional amount"'],
    ),
    ChecklistTemplate(
        "chk_ir_enters_swap_active",
        "ir",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "company", "", "enters", "", "into", "interest rate", "swaps"],
        ['"enters into"', '"interest rate"', '"swaps"'],
    ),
    ChecklistTemplate(
        "chk_ir_pay_fixed_recv_float",
        "ir",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "we", "", "pay", "", "fixed", "interest rate", "swaps"],
        ['"pay fixed"', '"receive variable"', '"interest rate"'],
    ),
    ChecklistTemplate(
        "chk_ir_cap_collar_outstanding",
        "ir",
        "ACTIVE",
        "entryverb_pos",
        ["at year-end", "", "we", "", "held", "", "", "interest rate", "cap"],
        ['"interest rate"', '"cap"', '"notional"'],
    ),
    ChecklistTemplate(
        "chk_ir_rate_lock_commit",
        "ir",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "entered", "", "into", "interest rate", "lock"],
        ['"interest rate"', '"rate lock"', '"commitments"'],
    ),
    ChecklistTemplate(
        "chk_ir_all_swaps_terminated",
        "ir",
        "EXITED",
        "exit_lifecycle",
        ["", "", "", "", "terminated", "all", "", "interest rate", "swaps"],
        ['"terminated all"', '"interest rate"', '"swaps"'],
    ),
    ChecklistTemplate(
        "chk_ir_swaps_matured_expired",
        "ir",
        "EXITED",
        "exit_lifecycle",
        ["", "", "", "", "matured", "", "", "interest rate", "swaps"],
        ['"swaps matured"', '"interest rate"'],
    ),
    ChecklistTemplate(
        "chk_ir_rd2_settled_aoci",
        "ir",
        "RESIDUE_AMORT",
        "rd2_amort",
        ["", "", "", "", "amortized", "", "accumulated", "settled", "swaps"],
        ['"settled"', '"interest rate swaps"', '"accumulated other comprehensive"'],
    ),
    ChecklistTemplate(
        "chk_ir_nonuse_had_no_swaps",
        "ir",
        "EXPRESS_NON_USE",
        "zero_template",
        [
            "at year-end",
            "",
            "we",
            "had no",
            "outstanding",
            "",
            "",
            "interest rate",
            "swaps",
        ],
        ['"had no"', '"interest rate"', '"outstanding"'],
    ),
    ChecklistTemplate(
        "chk_ir_nonuse_nil_notional",
        "ir",
        "EXPRESS_NON_USE",
        "zero_template",
        ["", "", "we", "", "held", "", "notional", "interest rate", "swaps"],
        ['"interest rate"', '"notional"', '"nil"'],
    ),
    ChecklistTemplate(
        "chk_ir_modal_may_enter",
        "ir",
        "HYPOTHETICAL_POLICY",
        "modal_policy",
        ["", "", "we", "may", "enter", "", "into", "interest rate", "swaps"],
        ['"may enter into"', '"interest rate swaps"'],
    ),
    # --- FX (Foreign Currency): Active Forward/Option/CCIRS, Exits, Non-Use, CTA Scope-out ---
    ChecklistTemplate(
        "chk_fx_entered_fwd_notional",
        "fx",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "we", "", "entered", "", "into", "foreign currency", "forwards"],
        ['"entered into"', '"foreign currency"', '"forward contracts"'],
    ),
    ChecklistTemplate(
        "chk_fx_enters_fx_hedge",
        "fx",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "company", "", "enters", "", "into", "foreign exchange", "contracts"],
        ['"enters into"', '"foreign exchange"', '"notional"'],
    ),
    ChecklistTemplate(
        "chk_fx_deriv_liab_fv",
        "fx",
        "ACTIVE",
        "rescue_anchor",
        [
            "",
            "",
            "",
            "",
            "carried",
            "",
            "fair value",
            "foreign currency",
            "derivatives",
        ],
        ['"foreign currency"', '"derivative liabilities"', '"fair value"'],
    ),
    ChecklistTemplate(
        "chk_fx_curr_futures",
        "fx",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "held", "", "", "foreign currency", "futures"],
        ['"foreign currency"', '"futures"', '"notional"'],
    ),
    ChecklistTemplate(
        "chk_fx_all_fwd_settled",
        "fx",
        "EXITED",
        "exit_lifecycle",
        ["", "", "", "", "settled", "all", "", "foreign currency", "forwards"],
        ['"forward contracts"', '"foreign currency"', '"settled"'],
    ),
    ChecklistTemplate(
        "chk_fx_nonuse_had_no_fx",
        "fx",
        "EXPRESS_NON_USE",
        "zero_template",
        [
            "at year-end",
            "",
            "we",
            "had no",
            "outstanding",
            "",
            "",
            "foreign currency",
            "forwards",
        ],
        ['"had no"', '"foreign currency"', '"outstanding"'],
    ),
    ChecklistTemplate(
        "chk_fx_cta_translation_only",
        "fx",
        "SCOPE_OUT",
        "scopeout",
        [
            "",
            "",
            "",
            "",
            "recorded",
            "",
            "translation",
            "foreign currency",
            "adjustment",
        ],
        ['"foreign currency translation adjustment"', '"no derivatives"'],
    ),
    ChecklistTemplate(
        "chk_fx_modal_may_use",
        "fx",
        "HYPOTHETICAL_POLICY",
        "modal_policy",
        ["", "", "we", "may", "enter", "", "into", "foreign currency", "forwards"],
        ['"may enter into"', '"foreign currency"', '"forward"'],
    ),
    # --- CP (Commodity Price): Active Swaps/Collars/CfDs, Exits, NPNS/PPA/Fuel-Adj/R-B11 ---
    ChecklistTemplate(
        "chk_cp_entered_comm_swap",
        "cp",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "we", "", "entered", "", "into", "commodity", "swaps"],
        ['"entered into"', '"commodity"', '"swaps"', '"notional"'],
    ),
    ChecklistTemplate(
        "chk_cp_natgas_crude_collar",
        "cp",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "held", "", "", "natural gas", "swaps"],
        ['"natural gas"', '"crude oil"', '"swaps"'],
    ),
    ChecklistTemplate(
        "chk_cp_power_cfd_hedge",
        "cp",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "entered", "", "into", "electricity", "differences"],
        ['"contracts for differences"', '"electricity"'],
    ),
    ChecklistTemplate(
        "chk_cp_npns_scopeout",
        "cp",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "we", "", "elected", "", "normal", "purchases", "sales"],
        ['"normal purchases and normal sales"', '"commodity"'],
    ),
    ChecklistTemplate(
        "chk_cp_fuel_surcharge_tariff",
        "cp",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "recover", "", "fuel", "adjustment", "surcharge"],
        ['"fuel adjustment"', '"commodity"'],
    ),
    ChecklistTemplate(
        "chk_cp_cftc_feeder_rb11",
        "cp",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "registered", "", "master", "commodity", "pool"],
        ['"commodity pool"', '"master fund"', '"futures"'],
    ),
    ChecklistTemplate(
        "chk_cp_nonuse_no_comm",
        "cp",
        "EXPRESS_NON_USE",
        "zero_template",
        [
            "at year-end",
            "",
            "we",
            "had no",
            "outstanding",
            "",
            "",
            "commodity",
            "contracts",
        ],
        ['"no commodity"', '"outstanding"'],
    ),
    # --- EQ (Equity): Liability Warrants, R-D6 Affiliate Warrants, TRS, Annuities vs ASC 815-40 / 718 ---
    ChecklistTemplate(
        "chk_eq_warr_liab_remeas",
        "eq",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "", "", "remeasured", "", "fair value", "warrant", "liabilities"],
        ['"warrant liabilities"', '"fair value"', '"equity"'],
    ),
    ChecklistTemplate(
        "chk_eq_affil_warr_rd6",
        "eq",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "hold", "", "fair value", "affiliate", "warrants"],
        ['"warrants"', '"affiliate"', '"fair value"', '"equity"'],
    ),
    ChecklistTemplate(
        "chk_eq_trs_common_stock",
        "eq",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "entered", "", "into", "total return", "swap"],
        ['"total return swap"', '"common stock"', '"fair value"'],
    ),
    ChecklistTemplate(
        "chk_eq_annuity_emb_deriv",
        "eq",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "", "", "bifurcated", "", "", "variable annuity", "derivative"],
        ['"variable annuity"', '"embedded derivative"', '"equity"'],
    ),
    ChecklistTemplate(
        "chk_eq_capped_call_deriv",
        "eq",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "entered", "", "into", "capped", "call"],
        ['"capped call"', '"derivative"', '"equity"'],
    ),
    ChecklistTemplate(
        "chk_eq_scopeout_815_40",
        "eq",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "classified", "", "stockholders", "equity", "warrants"],
        ['"warrants"', '"stockholders equity"', '"815-40"'],
    ),
    ChecklistTemplate(
        "chk_eq_scopeout_asc718",
        "eq",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "recognized", "", "compensation", "stock", "options"],
        ['"stock options"', '"718"', '"compensation"'],
    ),
    ChecklistTemplate(
        "chk_eq_exit_warr_reclass",
        "eq",
        "EXITED",
        "exit_lifecycle",
        ["", "", "", "", "reclassified", "", "stockholders", "warrant", "liability"],
        ['"warrant liability"', '"reclassified"', '"stockholders equity"'],
    ),
    ChecklistTemplate(
        "chk_eq_nonbifurc_conv",
        "eq",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "not", "", "bifurcated", "conversion", "feature"],
        ['"conversion"', '"not bifurcated"', '"equity"'],
    ),
    # --- CR (Credit): CDS / TRS vs Standby LCs ---
    ChecklistTemplate(
        "chk_cr_cds_active",
        "cr",
        "ACTIVE",
        "entryverb_pos",
        ["", "", "we", "", "entered", "", "into", "credit default", "swaps"],
        ['"credit default swap"', '"notional"'],
    ),
    ChecklistTemplate(
        "chk_cr_trs_ref_obl",
        "cr",
        "ACTIVE",
        "rescue_anchor",
        ["", "", "we", "", "entered", "", "into", "credit", "swap"],
        ['"total return swap"', '"reference obligation"', '"credit"'],
    ),
    ChecklistTemplate(
        "chk_cr_standby_lc_scopeout",
        "cr",
        "SCOPE_OUT",
        "scopeout",
        ["", "", "", "", "issued", "", "standby", "letters", "credit"],
        ['"standby letters of credit"', '"credit derivatives"'],
    ),
]


def compile_checklist_template(
    tmpl: ChecklistTemplate,
    registry: LeafRegistry | None = None,
) -> tuple[EFTSLeafIR, LocalSpanIR]:
    """
    Compile a full ChecklistTemplate into a compound Stage A
    `EFTSLeafIR` (AND-joined, CSE-deduplicated) and a strict Stage B
    `LocalSpanIR` matcher.
    """
    clauses = [c.strip() for c in tmpl.required_clauses if c.strip()]
    query_str = " AND ".join(clauses)
    ck = canonicalize_leaf_ast([], clauses, [])
    leaf = EFTSLeafIR(
        leaf_id=f"v35_{tmpl.template_id}_v35",
        canonical_key=ck,
        query_str=query_str,
        and_terms=clauses,
        risk_class=tmpl.risk_class,
    )
    if registry is not None:
        leaf = registry.register(leaf)

    _, span_ir = compile_old2_template(
        tmpl.template_id,
        tmpl.risk_class,
        tmpl.slots,
        intent=tmpl.intent,
        boundary=tmpl.boundary,
        require_year_bind=tmpl.require_year_bind,
        registry=None,
    )
    span_ir.stage_a_keys = [leaf.canonical_key]
    return leaf, span_ir
