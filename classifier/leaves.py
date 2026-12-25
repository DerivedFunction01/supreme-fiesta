"""The typed leaf classes and their evaluation over one filing's index.

Restored from archive/production/efts_pure_scorer.py — the leaf
dataclasses (EToken, EPhrase, ENear, ENearPhrase, ESentenceQuery,
EFTSQuery) and the per-document evaluation cores behind EFTSIndex —
under archive/MANIFEST.md's restoration rule, and re-aimed per
filing: the archived evaluator ranged over a corpus store and
returned document sets; LeafEvaluator stands over one filing's
index record (classifier/SCHEMA.md §2) and answers for that filing.
The fiscal-year operands resolve against the filing's own fiscal
year, the schema's year slot in its standing form.

The rule face (EFTSRule and its tier machinery), the corpus store,
and the lifecycle machinery stay archived.
"""

from __future__ import annotations

from array import array
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class EToken:
    token: str  # may be "{fy}", "{fy_m1}", "{fy_p1}"


@dataclass(frozen=True)
class EPhrase:
    text: str  # space-separated lowercase words


@dataclass(frozen=True)
class ENear:
    left: str  # bare token or "{fy}" / "{fy_m1}" / "{fy_p1}"
    right: str  # bare token or "{fy}" / "{fy_m1}" / "{fy_p1}"
    width: int
    ordered: bool = False


@dataclass(frozen=True)
class ENearPhrase:
    """NEAR over the index's positions with token-or-phrase operands: a phrase
    operand's positions are its contiguous occurrences' start positions."""

    left: str  # token or space-separated phrase
    right: str  # token or space-separated phrase
    width: int
    ordered: bool = False


@dataclass(frozen=True)
class ENearChain:
    """Anchored proximity chain: operands[0] --(widths[0])-- operands[1]
    --(widths[1])-- ... where the exact same occurrence of each interior
    operand links its left and right neighbors.

    Unlike independent pairwise ENear legs (where Y in 'X near Y' and Y
    in 'Y near Z' may match different occurrences in separate paragraphs),
    ENearChain propagates valid positions forward and backward through the
    shared interior anchor(s) and returns the surviving positions of the
    primary linking anchor (operands[1] for chains of length >= 3).
    """

    operands: tuple[str, ...]
    widths: tuple[int, ...]
    ordered: bool = False


@dataclass(frozen=True)
class EBetween:
    """Beacon-bounded span rule: target matches only at positions strictly
    between an opening beacon anchor (start) and a closing beacon anchor (end),
    with optional max_width bounding (end_pos - start_pos <= max_width).
    """

    start: str
    target: str
    end: str
    max_width: int | None = None


ELeg = EToken | EPhrase | ENear | ENearPhrase | ENearChain | EBetween


@dataclass(frozen=True)
class ESentenceQuery:
    """Sentence-scope leaf over the sentence-ends store: the legs must co-occur
    in one sentence. fy_window set: fiscal-year token legs require an occurrence
    within that many sentences of a co-occurrence sentence; None: doc level."""

    legs: tuple[ELeg, ...]
    or_series: tuple[str, ...] = ()
    fy_window: int | None = None


@dataclass(frozen=True)
class EFTSQuery:
    legs: tuple[ELeg, ...]
    or_series: tuple[str, ...] = ()  # flat OR of tokens or phrases


def _two_pointer_near(p1, p2, w: int, ordered: bool = False) -> bool:
    i = 0
    j = 0
    n1 = len(p1)
    n2 = len(p2)
    if ordered:
        while i < n1 and j < n2:
            a = p1[i]
            b = p2[j]
            if b <= a:
                j += 1
            elif (b - a) <= w:
                return True
            else:
                i += 1
        return False
    while i < n1 and j < n2:
        a = p1[i]
        b = p2[j]
        if a == b:
            # advance smaller or i
            if a < b:
                i += 1
            else:
                j += 1
            continue
        d = a - b if a > b else b - a
        if d <= w:
            return True
        if a < b:
            i += 1
        else:
            j += 1
    return False


def _near_anchor_positions(p1, p2, w: int, ordered: bool = False) -> list[int]:
    """Left positions that have a right position within width
    (strictly after the left position when ordered)."""
    out: list[int] = []
    j = 0
    n2 = len(p2)
    for a in p1:
        while j < n2 and p2[j] < a - w:
            j += 1
        k = j
        while k < n2 and p2[k] <= a + w:
            if ordered:
                if a < p2[k] <= a + w:
                    out.append(a)
                    break
            elif p2[k] != a:
                out.append(a)
                break
            k += 1
    return out


def _pair_filter_right(left_pos: list[int], right_pos: list[int], w: int, ordered: bool) -> list[int]:
    """Return positions r in right_pos linked to at least one l in left_pos within w."""
    out: list[int] = []
    i = 0
    n1 = len(left_pos)
    for r in right_pos:
        while i < n1 and left_pos[i] < r - w:
            i += 1
        k = i
        while k < n1 and left_pos[k] <= r + w:
            l = left_pos[k]
            if ordered:
                if l < r <= l + w:
                    out.append(r)
                    break
            elif l != r:
                out.append(r)
                break
            k += 1
    return out


def _pair_filter_left(left_pos: list[int], right_pos: list[int], w: int, ordered: bool) -> list[int]:
    """Return positions l in left_pos linked to at least one r in right_pos within w."""
    return _near_anchor_positions(left_pos, right_pos, w, ordered)


def _chain_anchor_positions(
    pos_lists: Sequence[list[int]],
    widths: Sequence[int],
    ordered: bool = False,
) -> list[int]:
    """Enforce shared-anchor linking across a chain of >= 3 operand position lists.

    Returns surviving positions of pos_lists[1] (the linking hub Y for X-Y-Z chains).
    """
    k = len(pos_lists)
    if k < 2 or len(widths) != k - 1 or any(not pl for pl in pos_lists):
        return []
    # Forward pass: prune pos_lists[i+1] to occurrences reachable from valid pos_lists[i]
    valid: list[list[int]] = [list(pos_lists[0])]
    for i in range(k - 1):
        nxt = _pair_filter_right(valid[i], pos_lists[i + 1], widths[i], ordered)
        if not nxt:
            return []
        valid.append(nxt)
    # Backward pass: prune valid[i] to occurrences that can reach valid[i+1]
    for i in range(k - 2, -1, -1):
        prv = _pair_filter_left(valid[i], valid[i + 1], widths[i], ordered)
        if not prv:
            return []
        valid[i] = prv
    return valid[1] if k >= 3 else valid[0]


def _between_anchor_positions(
    starts: list[int],
    targets: list[int],
    ends: list[int],
    max_width: int | None = None,
) -> list[int]:
    """Return target positions strictly between some start < target < end
    (and end - start <= max_width when max_width is set)."""
    if not starts or not targets or not ends:
        return []
    out: list[int] = []
    si = 0
    ei = 0
    ns = len(starts)
    ne = len(ends)
    for t in targets:
        while si < ns and starts[si] < t:
            si += 1
        if si == 0:
            continue
        s = starts[si - 1]  # nearest start strictly before t
        while ei < ne and ends[ei] <= t:
            ei += 1
        if ei >= ne:
            break
        e = ends[ei]  # nearest end strictly after t
        if max_width is None or (e - s) <= max_width:
            out.append(t)
    return out


def _count_near_pairs(pl, pr, width: int, ordered: bool = False) -> int:
    """Count left positions with a right position within width,
    consuming matched right positions in order."""
    cnt, j = 0, 0
    for a in pl:
        if ordered:
            while j < len(pr) and pr[j] <= a:
                j += 1
            if j < len(pr) and (pr[j] - a) <= width:
                cnt += 1
                j += 1
        else:
            while j < len(pr) and pr[j] < a - width:
                j += 1
            if j < len(pr) and abs(pr[j] - a) <= width:
                cnt += 1
    return cnt


def _has_phrase_in_doc(pos_lists: Sequence, doc_pos_map: dict) -> bool:
    # Check exact contiguous phrase t0 t1 ... tk
    first = pos_lists[0]
    if len(pos_lists) == 1:
        return len(first) > 0
    sets = [set(pl) for pl in pos_lists[1:]]
    for p in first:
        ok = True
        for k, s in enumerate(sets, 1):
            if (p + k) not in s:
                ok = False
                break
        if ok:
            return True
    return False


class LeafEvaluator:
    """The leaf classes' evaluator over one filing's index record:
    its postings, its sentence ends, and the filing's fiscal year,
    against which the {fy} operands resolve."""

    def __init__(
        self,
        postings: dict,
        sentence_ends: array | None,
        fiscal_year: int,
    ) -> None:
        self._postings = postings
        self._ends = sentence_ends
        self.fy = int(fiscal_year)

    @classmethod
    def from_record(cls, record: dict, fiscal_year: int) -> "LeafEvaluator":
        return cls(record["postings"], record["sentence_ends"], fiscal_year)

    def _resolve_dyn_tok(self, tok: str) -> str:
        tok = tok.lower()
        if tok == "{fy}":
            return str(self.fy)
        if tok == "{fy_m1}":
            return str(self.fy - 1)
        if tok == "{fy_p1}":
            return str(self.fy + 1)
        return tok

    def positions(self, tok: str) -> list[int]:
        """The token's positions in the filing's stream, with a
        fiscal-year operand resolved against the filing's year."""
        pl = self._postings.get(self._resolve_dyn_tok(tok))
        return list(pl) if pl else []

    def phrase_positions(self, words: list[str]) -> list[int]:
        """Start positions of the contiguous phrase (words already
        split; fiscal-year words resolve per filing)."""
        pls = [self.positions(w) for w in words]
        if any(not pl for pl in pls):
            return []
        if len(words) == 1:
            return pls[0]
        s_sets = [set(pls[k]) for k in range(1, len(words))]
        return [
            p
            for p in pls[0]
            if all((p + k) in s_sets[k - 1] for k in range(1, len(words)))
        ]

    def operand_positions(self, operand: str) -> list[int]:
        """Positions of a token-or-phrase operand: token positions
        for one word, phrase start positions for several."""
        words = operand.lower().split()
        if not words:
            return []
        if len(words) == 1:
            return self.positions(words[0])
        return self.phrase_positions(words)

    def _phrase_matches(self, text: str) -> bool:
        words = text.lower().split()
        if not words:
            return False
        return bool(self.phrase_positions(words))

    def leg_anchor_positions(self, leg: ELeg) -> list[int]:
        """The positions at which a leg anchors in the filing: a
        token at its occurrences, a phrase at its starts, a NEAR at
        its left positions where the pair fires."""
        if isinstance(leg, EToken):
            return self.positions(leg.token)
        if isinstance(leg, EPhrase):
            return self.phrase_positions(leg.text.lower().split())
        if isinstance(leg, ENear):
            p1 = self.positions(leg.left)
            p2 = self.positions(leg.right)
            if not p1 or not p2:
                return []
            return _near_anchor_positions(p1, p2, leg.width, leg.ordered)
        if isinstance(leg, ENearPhrase):
            p1 = self.operand_positions(leg.left)
            p2 = self.operand_positions(leg.right)
            if not p1 or not p2:
                return []
            return _near_anchor_positions(p1, p2, leg.width, leg.ordered)
        if isinstance(leg, ENearChain):
            pls = [self.operand_positions(op) for op in leg.operands]
            if any(not pl for pl in pls):
                return []
            return _chain_anchor_positions(pls, leg.widths, leg.ordered)
        if isinstance(leg, EBetween):
            return _between_anchor_positions(
                self.operand_positions(leg.start),
                self.operand_positions(leg.target),
                self.operand_positions(leg.end),
                leg.max_width,
            )
        return []

    def query_anchor_positions(self, q: EFTSQuery) -> list[int]:
        pts: list[int] = []
        for leg in q.legs:
            pts.extend(self.leg_anchor_positions(leg))
        if not pts and q.or_series:
            for item in q.or_series:
                pts.extend(self.positions(item))
        return sorted(set(pts))

    def eval_query(self, q: EFTSQuery) -> bool:
        """Whether the filing carries the query: every leg holds —
        tokens present, phrases contiguous, NEAR pairs within width
        — and the or_series group contributes at least one match."""
        for leg in q.legs:
            if isinstance(leg, EToken):
                if not self.positions(leg.token):
                    return False
            elif isinstance(leg, EPhrase):
                if not self._phrase_matches(leg.text):
                    return False
            elif isinstance(leg, ENear):
                p1 = self.positions(leg.left)
                p2 = self.positions(leg.right)
                if not (p1 and p2 and _two_pointer_near(p1, p2, leg.width, leg.ordered)):
                    return False
            elif isinstance(leg, ENearPhrase):
                p1 = self.operand_positions(leg.left)
                p2 = self.operand_positions(leg.right)
                if not (p1 and p2 and _two_pointer_near(p1, p2, leg.width, leg.ordered)):
                    return False
            elif isinstance(leg, ENearChain):
                pls = [self.operand_positions(op) for op in leg.operands]
                if not (all(pls) and _chain_anchor_positions(pls, leg.widths, leg.ordered)):
                    return False
            elif isinstance(leg, EBetween):
                if not _between_anchor_positions(
                    self.operand_positions(leg.start),
                    self.operand_positions(leg.target),
                    self.operand_positions(leg.end),
                    leg.max_width,
                ):
                    return False
        if q.or_series:
            if not any(self._phrase_matches(item) for item in q.or_series):
                return False
        return True

    def count_primary_leg(self, q: EFTSQuery) -> int:
        """Minimum occurrences across the query's countable legs
        (NEAR, NEAR-phrase, and phrase legs); 1 when the query
        carries no countable leg."""
        counts: list[int] = []
        for leg in q.legs:
            if isinstance(leg, ENear):
                if leg.left.startswith("{fy") or leg.right.startswith("{fy"):
                    continue
                counts.append(
                    _count_near_pairs(
                        self.positions(leg.left),
                        self.positions(leg.right),
                        leg.width,
                        leg.ordered,
                    )
                )
            elif isinstance(leg, ENearPhrase):
                counts.append(
                    _count_near_pairs(
                        self.operand_positions(leg.left),
                        self.operand_positions(leg.right),
                        leg.width,
                        leg.ordered,
                    )
                )
            elif isinstance(leg, ENearChain):
                pls = [self.operand_positions(op) for op in leg.operands]
                counts.append(len(_chain_anchor_positions(pls, leg.widths, leg.ordered)) if all(pls) else 0)
            elif isinstance(leg, EBetween):
                counts.append(len(_between_anchor_positions(
                    self.operand_positions(leg.start),
                    self.operand_positions(leg.target),
                    self.operand_positions(leg.end),
                    leg.max_width,
                )))
            elif isinstance(leg, EPhrase):
                counts.append(len(self.phrase_positions(leg.text.lower().split())))
        if not counts:
            return 1
        return min(counts)

    def _require_sentence_ends(self) -> array:
        if self._ends is None:
            raise RuntimeError(
                "[SENTENCE_ENDS_REQUIRED] Refusing sentence-scope "
                "evaluation: the filing's index record carries no "
                "sentence-ends store. Build the filing's index with "
                "the current builder, which emits the store from the "
                "filing's texts."
            )
        return self._ends

    def sentence_index(self, pos: int) -> int:
        """The sentence a token position falls in, per the store."""
        return bisect_right(self._require_sentence_ends(), pos)

    def _leg_sentence_set(self, leg: ELeg) -> set[int]:
        ends = self._require_sentence_ends()
        return {bisect_right(ends, p) for p in self.leg_anchor_positions(leg)}

    def _operand_sentence_set(self, item: str) -> set[int]:
        ends = self._require_sentence_ends()
        return {bisect_right(ends, p) for p in self.operand_positions(item)}

    def eval_sentence_query(self, q: ESentenceQuery) -> bool:
        """Whether one sentence of the filing carries every leg (a
        phrase counts at its first token, a NEAR at its left token
        where the pair fires) and the or_series group, with the
        fiscal-year window applied when the query sets one. A
        fiscal-year leg with no window binds at document level only
        and takes no part in the sentence evaluation."""
        self._require_sentence_ends()
        if not q.legs and not q.or_series:
            raise ValueError("a sentence-scope leaf carries no legs")
        window_legs: list[ELeg] = []
        cooc_legs: list[ELeg] = []
        for leg in q.legs:
            if isinstance(leg, EToken) and leg.token.startswith("{fy"):
                if q.fy_window is not None:
                    window_legs.append(leg)
            else:
                cooc_legs.append(leg)
        leg_sets = [self._leg_sentence_set(leg) for leg in cooc_legs]
        if q.or_series:
            or_sents: set[int] = set()
            for item in q.or_series:
                or_sents |= self._operand_sentence_set(item)
            leg_sets.append(or_sents)
        if any(not s for s in leg_sets):
            return False
        common = set.intersection(*leg_sets) if leg_sets else set()
        if not common:
            return False
        if window_legs:
            fy_sents: set[int] = set()
            for leg in window_legs:
                fy_sents |= self._leg_sentence_set(leg)
            if not any(
                abs(f - s) <= q.fy_window  # type: ignore[operator]
                for s in common
                for f in fy_sents
            ):
                return False
        return True

    def span_subtract(
        self, pos: EFTSQuery, negs: Sequence[EFTSQuery], window: int = 12
    ) -> bool:
        """Span-scoped negation (classifier/RULES.md rule 9): the
        positive query's anchors survive subtraction when at least
        one anchor stands further than window from every negative
        anchor. False when the positive query does not hold."""
        if not self.eval_query(pos):
            return False
        ppos = self.query_anchor_positions(pos)
        if not ppos:
            return False
        npos: set[int] = set()
        for nq in negs:
            npos.update(self.query_anchor_positions(nq))
        if not npos:
            return True
        return any(
            all(abs(p - np) > window for np in npos) for p in ppos
        )
