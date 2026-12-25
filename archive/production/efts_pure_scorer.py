"""100% EFTS-translatable query evaluator over positional inverted index (zero `re`)."""

from __future__ import annotations

import csv
import os
import pickle
import time
from array import array
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from derivative_user.foundation.paths import RootPaths

REPO_ROOT = RootPaths.discover().root
DUCK_DB = Path(
    os.environ.get("DERIVATIVE_USER_DUCKDB_PATH")
    or (REPO_ROOT / "var" / "cache" / ("efts_hitcache" + "." + "duck" + "db"))
)
INDEX_PKL = Path(
    os.environ.get("DERIVATIVE_USER_INDEX_PKL")
    or (REPO_ROOT / "var" / "cache" / "efts_pos_index.pkl")
)
_CACHE_KNOWNS_CSV = REPO_ROOT / "var" / "cache" / "knowns_register.csv"
_REGISTER_KNOWNS_CSV = REPO_ROOT / "register" / "knowns.csv"
KNOWNS_CSV = Path(
    os.environ.get("DERIVATIVE_USER_KNOWNS_CSV")
    or (_CACHE_KNOWNS_CSV if _CACHE_KNOWNS_CSV.exists() else _REGISTER_KNOWNS_CSV)
)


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
    operand's positions are its contiguous occurrences' start positions.
    Index-side only: the EFTS endpoint takes bare-token NEAR operands."""

    left: str  # token or space-separated phrase
    right: str  # token or space-separated phrase
    width: int
    ordered: bool = False


ELeg = EToken | EPhrase | ENear | ENearPhrase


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


TIER_SURVIVAL_RANK = {
    "strong": 1,  # Tier 1: AS_YEAR / MAT_FUT / NVY / FVY / VY / TABLE (immune)
    "tier1": 1,
    "tier1_5": 1.5,  # Tier 1.5: ACT_YEAR (killed by TERM)
    "tier2": 2,  # Tier 2: CONT_USE / BS_LOC / VAL_MODEL (killed by TERM/TIME/NEG/ZERO/IMM)
    "standard": 2,
    "tier3": 3,  # Tier 3: Weak (killed by POT/POLICY)
    "tier4": 4,  # Tier 4: Fluff (killed by all)
}


@dataclass(frozen=True)
class EFTSRule:
    rule_id: str
    risk_class: str
    pos: EFTSQuery
    neg: tuple[EFTSQuery, ...] = ()
    tier: str = "standard"  # "strong" | "standard"
    era_max: int | None = None
    min_hits: int = 1
    local_neg: tuple[EFTSQuery, ...] = ()
    local_neg_win: int = 12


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


class _LazyInvDocs:
    def __init__(self, idx: EFTSIndex) -> None:
        self._idx = idx

    def get(self, tok: str, default=None):
        dl = self._idx._load_duck_tok(tok)
        return dl if dl is not None else default

    def __getitem__(self, tok: str):
        dl = self._idx._load_duck_tok(tok)
        if dl is None:
            raise KeyError(tok)
        return dl

    def __contains__(self, tok: object) -> bool:
        return isinstance(tok, str) and self._idx._load_duck_tok(tok) is not None


class _LazyInvPos:
    def __init__(self, idx: EFTSIndex) -> None:
        self._idx = idx

    def get(self, tok: str, default=None):
        self._idx._load_duck_tok(tok)
        return self._idx._duck_pos_cache.get(tok, default)

    def __getitem__(self, tok: str):
        self._idx._load_duck_tok(tok)
        return self._idx._duck_pos_cache[tok]


def enforce_full_cohort(
    n_docs: int,
    source_path: str | Path,
    expected_docs: int | None = None,
    frame_name: str | None = None,
) -> None:
    """Hard-fail if the loaded index is smaller than the scored frame's
    declared full size, or none is declared (no default exists). The
    subset release valve is DERIVATIVE_USER_ALLOW_SUBSET_DB=1."""
    if os.environ.get("DERIVATIVE_USER_ALLOW_SUBSET_DB") == "1":
        return
    src = Path(source_path)
    frame = frame_name or str(src)
    if expected_docs is None:
        raise RuntimeError(
            f"[FULL_COHORT_REQUIRED] Refusing to score on cache {src}: "
            f"the scored frame ({frame}) declares no full cohort size. "
            f"Declare it at build time (index builder frame declaration), "
            f"pass expected_docs to the index, or set "
            f"DERIVATIVE_USER_COHORT_EXPECTED_DOCS; or pass "
            f"DERIVATIVE_USER_ALLOW_SUBSET_DB=1 explicitly for tiny "
            f"unit-test/diagnostic fixtures."
        )
    if n_docs < expected_docs:
        raise RuntimeError(
            f"[FULL_COHORT_REQUIRED] Refusing to score on subset cache {src} "
            f"(n={n_docs} < required n={expected_docs} declared for frame "
            f"{frame}). Build the frame's full index or pass "
            f"DERIVATIVE_USER_ALLOW_SUBSET_DB=1 explicitly for tiny "
            f"unit-test/diagnostic fixtures."
        )


class EFTSIndex:
    def __init__(
        self,
        pkl_path: Path | None = None,
        duckdb_path: Path | None = None,
        expected_docs: int | None = None,
        cohort_frame: str | None = None,
    ) -> None:
        t0 = time.time()
        self._duck_con = None
        self._duck_hc = None
        self._duck_docs_cache: dict[str, list[int]] = {}
        self._duck_pos_cache: dict[str, list] = {}
        self._duck_missing: set[str] = set()
        self._doc_map_cache: dict[str, dict[int, object]] = {}

        env_duck = os.environ.get("DERIVATIVE_USER_DUCKDB_PATH")
        env_pkl = os.environ.get("DERIVATIVE_USER_INDEX_PKL")
        resolved_duck = (
            Path(duckdb_path) if duckdb_path is not None else Path(env_duck or DUCK_DB)
        )
        resolved_pkl = (
            Path(pkl_path) if pkl_path is not None else Path(env_pkl or INDEX_PKL)
        )

        use_duck = (
            (duckdb_path is not None)
            or (pkl_path is None and env_pkl is None and resolved_duck.exists())
            or (not resolved_pkl.exists() and resolved_duck.exists())
        )

        if use_duck:
            from derivative_user.infra.stores.hitcache import HitCache

            self._duck_hc = HitCache(resolved_duck)
            self._duck_con = self._duck_hc._con
            rows = self._duck_con.execute(
                "SELECT doc_idx, doc_id, cik, fy, era, accession FROM doc_meta ORDER "
                "BY doc_idx"
            ).fetchall()
            self.meta = [
                {
                    "doc_idx": r[0],
                    "doc_id": r[1],
                    "cik": int(r[2]),
                    "fy": int(r[3]),
                    "era": r[4],
                    "accession": r[5],
                }
                for r in rows
            ]
            self.n_docs = len(self.meta)
            declared = self._declared_frame()
            self.cohort_expected_docs, self.cohort_frame = self._resolve_frame(
                expected_docs, cohort_frame, declared
            )
            enforce_full_cohort(
                self.n_docs,
                resolved_duck,
                self.cohort_expected_docs,
                self.cohort_frame,
            )
            self.inv_docs = _LazyInvDocs(self)  # type: ignore[assignment]
            self.inv_pos = _LazyInvPos(self)  # type: ignore[assignment]
            self.sentence_ends = self._load_sentence_ends()
        else:
            if not resolved_pkl.exists():
                raise FileNotFoundError(f"Missing EFTS index cache: {resolved_pkl}")
            data = pickle.loads(resolved_pkl.read_bytes())
            self.meta = data["meta"]
            self.n_docs = len(self.meta)
            declared = (data.get("expected_docs"), data.get("frame_name"))
            self.cohort_expected_docs, self.cohort_frame = self._resolve_frame(
                expected_docs, cohort_frame, declared
            )
            enforce_full_cohort(
                self.n_docs,
                resolved_pkl,
                self.cohort_expected_docs,
                self.cohort_frame,
            )
            self.inv_docs = data["inv_docs"]
            self.inv_pos = data["inv_pos"]
            raw_ends = data.get("sentence_ends")
            self.sentence_ends = (
                None
                if raw_ends is None
                else {int(k): array("I", v) for k, v in raw_ends.items()}
            )

        # Precompute fy strings per doc
        self.fy_strs = [str(m["fy"]) for m in self.meta]
        self.fy_m1_strs = [str(m["fy"] - 1) for m in self.meta]
        self.fy_p1_strs = [str(m["fy"] + 1) for m in self.meta]
        self.load_secs = time.time() - t0

    def _load_sentence_ends(self) -> dict[int, array] | None:
        """The build-time sentence-ends store (doc_sentence_ends),
        or None when the cache predates it. Sentence-scope
        evaluation refuses on None rather than degrading."""
        try:
            rows = self._duck_con.execute(
                "SELECT doc_idx, ends FROM doc_sentence_ends"
            ).fetchall()
        except Exception:
            return None
        out: dict[int, array] = {}
        for doc_idx, blob in rows:
            a = array("I")
            a.frombytes(blob)
            out[int(doc_idx)] = a
        return out

    def _declared_frame(self) -> tuple[int | None, str | None]:
        """The build-time frame declaration recorded in the cache itself
        (index_frame), or (None, None) when the cache carries none."""
        try:
            row = self._duck_con.execute(
                "SELECT frame_name, expected_docs FROM index_frame LIMIT 1"
            ).fetchone()
        except Exception:
            return None, None
        if row is None:
            return None, None
        return int(row[1]), str(row[0])

    @staticmethod
    def _resolve_frame(
        expected_docs: int | None,
        cohort_frame: str | None,
        declared: tuple[int | None, str | None],
    ) -> tuple[int | None, str | None]:
        """Frame-declaration resolution, most-bound first: caller input,
        the index's build-time declaration, DERIVATIVE_USER_COHORT_*.
        No default: unresolved stays None and the guard refuses."""
        exp = expected_docs
        if exp is None:
            exp = declared[0]
        if exp is None:
            env_exp = os.environ.get("DERIVATIVE_USER_COHORT_EXPECTED_DOCS")
            exp = int(env_exp) if env_exp else None
        frame = cohort_frame or declared[1]
        if frame is None:
            frame = os.environ.get("DERIVATIVE_USER_COHORT_FRAME")
        return exp, frame

    def _load_duck_tok(self, tok: str) -> list[int] | None:
        cached = self._duck_docs_cache.get(tok)
        if cached is not None:
            return cached
        if tok in self._duck_missing:
            return None
        row = self._duck_con.execute(
            "SELECT doc_idxs, pos_blobs FROM efts_vocab WHERE token = ?", [tok]
        ).fetchone()
        if row is None:
            self._duck_missing.add(tok)
            return None
        d_arr = array("I")
        d_arr.frombytes(row[0])
        p_raw = pickle.loads(row[1])
        p_list = []
        for b in p_raw:
            a = array("I")
            a.frombytes(b)
            p_list.append(a)
        d_list = d_arr.tolist()
        self._duck_docs_cache[tok] = d_list
        self._duck_pos_cache[tok] = p_list
        return d_list

    def _get_doc_map(self, tok: str) -> dict[int, object]:
        m = self._doc_map_cache.get(tok)
        if m is not None:
            return m
        if getattr(self, "_duck_con", None) is not None:
            dl = self._load_duck_tok(tok)
            m = {} if dl is None else dict(zip(dl, self._duck_pos_cache[tok]))
        else:
            dl = self.inv_docs.get(tok)
            m = {} if dl is None else dict(zip(dl, self.inv_pos[tok]))
        self._doc_map_cache[tok] = m
        return m

    def _get_doc_set(self, tok: str) -> set[int]:
        return set(self.inv_docs.get(tok, ()))

    def _match_phrase_docs(
        self, phrase: str, candidate_docs: set[int] | None = None
    ) -> set[int]:
        words = phrase.lower().split()
        if not words:
            return set()
        has_dyn = any(w.startswith("{fy") for w in words)
        if len(words) == 1:
            if not has_dyn:
                ds = self._get_doc_set(words[0])
                return ds & candidate_docs if candidate_docs is not None else ds
            # Dynamic single-token phrase: resolve per doc
            target_docs = (
                candidate_docs if candidate_docs is not None else range(self.n_docs)
            )
            out_dyn: set[int] = set()
            for d in target_docs:
                tok = self._resolve_dyn_tok(words[0], d).lower()
                if d in self._get_doc_map(tok):
                    out_dyn.add(d)
            return out_dyn
        if not has_dyn:
            # Intersect doc sets rarest-first
            maps = [self._get_doc_map(w) for w in words]
            order = sorted(range(len(words)), key=lambda i: len(maps[i]))
            common = set(maps[order[0]].keys())
            if candidate_docs is not None:
                common &= candidate_docs
            if not common:
                return set()
            for i in order[1:]:
                common &= maps[i].keys()
                if not common:
                    return set()
            out: set[int] = set()
            for d in common:
                pls = [maps[i][d] for i in range(len(words))]
                # fast check: start from shortest or first
                s_sets = [set(pls[k]) for k in range(1, len(words))]
                for p in pls[0]:
                    ok = True
                    for k, ss in enumerate(s_sets, 1):
                        if (p + k) not in ss:
                            ok = False
                            break
                    if ok:
                        out.add(d)
                        break
            return out
        # Dynamic multi-token phrase: prefilter by static words if any
        static_idxs = [i for i, w in enumerate(words) if not w.startswith("{fy")]
        if static_idxs:
            s_maps = [self._get_doc_map(words[i]) for i in static_idxs]
            order = sorted(range(len(static_idxs)), key=lambda j: len(s_maps[j]))
            common_dyn = set(s_maps[order[0]].keys())
            if candidate_docs is not None:
                common_dyn &= candidate_docs
            for j in order[1:]:
                common_dyn &= s_maps[j].keys()
                if not common_dyn:
                    return set()
            target_docs = common_dyn
        else:
            target_docs = (
                candidate_docs if candidate_docs is not None else range(self.n_docs)
            )
        out_dyn_m: set[int] = set()
        for d in target_docs:
            pls = []
            missing = False
            for w in words:
                tok = self._resolve_dyn_tok(w, d).lower() if w.startswith("{fy") else w
                pl = self._get_doc_map(tok).get(d)
                if not pl:
                    missing = True
                    break
                pls.append(pl)
            if missing:
                continue
            s_sets = [set(pls[k]) for k in range(1, len(words))]
            for p in pls[0]:
                ok = True
                for k, ss in enumerate(s_sets, 1):
                    if (p + k) not in ss:
                        ok = False
                        break
                if ok:
                    out_dyn_m.add(d)
                    break
        return out_dyn_m

    def _resolve_dyn_tok(self, tok: str, doc_idx: int) -> str:
        if tok == "{fy}":
            return self.fy_strs[doc_idx]
        if tok == "{fy_m1}":
            return self.fy_m1_strs[doc_idx]
        if tok == "{fy_p1}":
            return self.fy_p1_strs[doc_idx]
        return tok

    def _match_near_docs(
        self,
        left: str,
        right: str,
        width: int,
        candidate_docs: set[int] | None = None,
        ordered: bool = False,
    ) -> set[int]:
        l_dyn = left.startswith("{fy")
        r_dyn = right.startswith("{fy")
        if not l_dyn and not r_dyn:
            ml = self._get_doc_map(left.lower())
            mr = self._get_doc_map(right.lower())
            common = set(ml.keys()) & set(mr.keys())
            if candidate_docs is not None:
                common &= candidate_docs
            out: set[int] = set()
            for d in common:
                if _two_pointer_near(ml[d], mr[d], width, ordered=ordered):
                    out.add(d)
            return out
        # Dynamic year token on one side
        static_tok = right.lower() if l_dyn else left.lower()
        ms = self._get_doc_map(static_tok)
        cand = set(ms.keys())
        if candidate_docs is not None:
            cand &= candidate_docs
        out = set()
        dyn_tmpl = left if l_dyn else right
        for d in cand:
            ytok = self._resolve_dyn_tok(dyn_tmpl, d)
            my = self._get_doc_map(ytok)
            py = my.get(d)
            if py is not None:
                if l_dyn:
                    ok = _two_pointer_near(py, ms[d], width, ordered=ordered)
                else:
                    ok = _two_pointer_near(ms[d], py, width, ordered=ordered)
                if ok:
                    out.add(d)
        return out

    def _phrase_anchor_positions(self, words: list[str], d: int) -> list[int]:
        """Start positions of the contiguous phrase (words already
        resolved for doc d) in doc d."""
        pls = [self._get_doc_map(w).get(d) for w in words]
        if any(not pl for pl in pls):
            return []
        if len(words) == 1:
            return list(pls[0])
        s_sets = [set(pls[k]) for k in range(1, len(words))]
        return [
            p
            for p in pls[0]
            if all((p + k) in s_sets[k - 1] for k in range(1, len(words)))
        ]

    def _operand_positions(self, operand: str, d: int) -> list[int]:
        """Positions of a token-or-phrase operand in doc d: token
        positions for one word, phrase start positions for several."""
        words = [self._resolve_dyn_tok(w, d) for w in operand.lower().split()]
        if not words or any(not w for w in words):
            return []
        if len(words) == 1:
            pl = self._get_doc_map(words[0]).get(d)
            return list(pl) if pl else []
        return self._phrase_anchor_positions(words, d)

    def _operand_doc_set(self, operand: str) -> set[int] | None:
        """Docs carrying every static word of the operand, or None
        when the operand has no static word to prefilter by."""
        common: set[int] | None = None
        for w in operand.lower().split():
            if w.startswith("{fy"):
                continue
            ds = self._get_doc_set(w)
            common = ds if common is None else (common & ds)
            if not common:
                return set()
        return common

    def _match_near_phrase_docs(
        self, leg: ENearPhrase, candidate_docs: set[int] | None = None
    ) -> set[int]:
        left_docs = self._operand_doc_set(leg.left)
        right_docs = self._operand_doc_set(leg.right)
        if left_docs is None and right_docs is None:
            cand = (
                set(candidate_docs)
                if candidate_docs is not None
                else set(range(self.n_docs))
            )
        elif left_docs is None:
            cand = set(right_docs)  # type: ignore[arg-type]
        elif right_docs is None:
            cand = set(left_docs)
        else:
            cand = left_docs & right_docs
        if candidate_docs is not None:
            cand &= candidate_docs
        out: set[int] = set()
        for d in cand:
            pl = self._operand_positions(leg.left, d)
            pr = self._operand_positions(leg.right, d)
            if pl and pr and _two_pointer_near(pl, pr, leg.width, leg.ordered):
                out.add(d)
        return out

    def eval_query(
        self, q: EFTSQuery, candidate_docs: set[int] | None = None
    ) -> set[int]:
        # Evaluate static TokenLeg and PhraseLeg first to shrink candidate_docs fast
        cur: set[int] | None = (
            set(candidate_docs) if candidate_docs is not None else None
        )
        # 1. Static tokens
        for leg in q.legs:
            if isinstance(leg, EToken) and not leg.token.startswith("{fy"):
                ds = self._get_doc_set(leg.token.lower())
                cur = ds if cur is None else (cur & ds)
                if not cur:
                    return set()
        # 2. Phrases
        for leg in q.legs:
            if isinstance(leg, EPhrase):
                cur = self._match_phrase_docs(leg.text, cur)
                if not cur:
                    return set()
        # 3. Dynamic tokens
        for leg in q.legs:
            if isinstance(leg, EToken) and leg.token.startswith("{fy"):
                if cur is None:
                    cur = set(range(self.n_docs))
                out = set()
                for d in cur:
                    ytok = self._resolve_dyn_tok(leg.token, d)
                    if d in self._get_doc_map(ytok):
                        out.add(d)
                cur = out
                if not cur:
                    return set()
        # 4. or_series (before dynamic NEAR for speed)
        if q.or_series:
            or_hits: set[int] = set()
            for item in q.or_series:
                or_hits |= self._match_phrase_docs(item, cur)
            cur = or_hits if cur is None else (cur & or_hits)
            if not cur:
                return set()
        # 5. Static NEARs then dynamic NEARs
        for leg in q.legs:
            if (
                isinstance(leg, ENear)
                and not leg.left.startswith("{fy")
                and not leg.right.startswith("{fy")
            ):
                cur = self._match_near_docs(
                    leg.left, leg.right, leg.width, cur, ordered=leg.ordered
                )
                if not cur:
                    return set()
        for leg in q.legs:
            if isinstance(leg, ENear) and (
                leg.left.startswith("{fy") or leg.right.startswith("{fy")
            ):
                cur = self._match_near_docs(
                    leg.left, leg.right, leg.width, cur, ordered=leg.ordered
                )
                if not cur:
                    return set()
        # 6. Phrase-operand NEARs (index-side form)
        for leg in q.legs:
            if isinstance(leg, ENearPhrase):
                cur = self._match_near_phrase_docs(leg, cur)
                if not cur:
                    return set()
        return cur if cur is not None else set()

    def _require_sentence_ends(self) -> dict[int, array]:
        if self.sentence_ends is None:
            raise RuntimeError(
                "[SENTENCE_ENDS_REQUIRED] Refusing sentence-scope "
                "evaluation: the loaded index carries no sentence-ends "
                "store. Build the frame's index with the current "
                "builder, which emits the store from the frame's texts."
            )
        return self.sentence_ends

    def sentence_index(self, doc_idx: int, pos: int) -> int:
        """The sentence a token position falls in, per the store."""
        ends = self._require_sentence_ends()[doc_idx]
        return bisect_right(ends, pos)

    def _leg_sentence_set(self, leg: ELeg, d: int, ends: array) -> set[int]:
        return {bisect_right(ends, p) for p in self._leg_anchor_positions(leg, d)}

    def _operand_sentence_set(self, item: str, d: int, ends: array) -> set[int]:
        return {bisect_right(ends, p) for p in self._operand_positions(item, d)}

    def eval_sentence_query(
        self, q: ESentenceQuery, candidate_docs: set[int] | None = None
    ) -> set[int]:
        """Evaluate a sentence-scope leaf over the store: docs where one sentence
        carries every leg (a phrase counts at its first token, a NEAR at its left
        token where the pair fires) and the or_series group, window applied."""
        store = self._require_sentence_ends()
        if not q.legs and not q.or_series:
            raise ValueError("a sentence-scope leaf carries no legs")
        window_legs: list[ELeg] = []
        cooc_legs: list[ELeg] = []
        for leg in q.legs:
            if isinstance(leg, EToken) and leg.token.startswith("{fy"):
                if q.fy_window is not None:
                    window_legs.append(leg)
                # With no window the fiscal-year legs bind at
                # document level only and take no part here.
            else:
                cooc_legs.append(leg)
        cand = (
            set(candidate_docs)
            if candidate_docs is not None
            else set(range(self.n_docs))
        )
        out: set[int] = set()
        for d in cand:
            ends = store.get(d)
            if ends is None:
                continue
            leg_sets = [self._leg_sentence_set(leg, d, ends) for leg in cooc_legs]
            if q.or_series:
                or_sents: set[int] = set()
                for item in q.or_series:
                    or_sents |= self._operand_sentence_set(item, d, ends)
                leg_sets.append(or_sents)
            if any(not s for s in leg_sets):
                continue
            common = set.intersection(*leg_sets) if leg_sets else set()
            if not common:
                continue
            if window_legs:
                fy_sents: set[int] = set()
                for leg in window_legs:
                    fy_sents |= self._leg_sentence_set(leg, d, ends)
                if not any(
                    abs(f - s) <= q.fy_window  # type: ignore[operator]
                    for s in common
                    for f in fy_sents
                ):
                    continue
            out.add(d)
        return out

    def count_primary_leg(self, q: EFTSQuery, cand: set[int]) -> dict[int, int]:
        """Count minimum occurrences across all non-{fy} ENear and EPhrase legs (fixes [EP<EN!])."""
        leg_counts: list[dict[int, int]] = []
        for l in q.legs:
            if (
                isinstance(l, ENear)
                and not l.left.startswith("{fy")
                and not l.right.startswith("{fy")
            ):
                ml = self._get_doc_map(l.left.lower())
                mr = self._get_doc_map(l.right.lower())
                out: dict[int, int] = {}
                for d in cand:
                    pl, pr = ml.get(d), mr.get(d)
                    if not pl or not pr:
                        continue
                    cnt = _count_near_pairs(pl, pr, l.width, l.ordered)
                    if cnt:
                        out[d] = cnt
                leg_counts.append(out)
            elif isinstance(l, ENearPhrase):
                out_np: dict[int, int] = {}
                for d in cand:
                    pl = self._operand_positions(l.left, d)
                    pr = self._operand_positions(l.right, d)
                    if not pl or not pr:
                        continue
                    cnt = _count_near_pairs(pl, pr, l.width, l.ordered)
                    if cnt:
                        out_np[d] = cnt
                leg_counts.append(out_np)
            elif isinstance(l, EPhrase):
                words = l.text.lower().split()
                maps = [self._get_doc_map(w) for w in words]
                out = {}
                for d in cand:
                    pls = [m.get(d) for m in maps]
                    if any(p is None for p in pls):
                        continue
                    if len(words) == 1:
                        out[d] = len(pls[0])
                    else:
                        s_sets = [set(pls[k]) for k in range(1, len(words))]
                        cnt = 0
                        for p in pls[0]:
                            if all(
                                (p + k) in s_sets[k - 1] for k in range(1, len(words))
                            ):
                                cnt += 1
                        if cnt:
                            out[d] = cnt
                leg_counts.append(out)
        if not leg_counts:
            return {d: 1 for d in cand}
        if len(leg_counts) == 1:
            return leg_counts[0]
        return {d: min(lc.get(d, 0) for lc in leg_counts) for d in cand}

    def _leg_anchor_positions(self, leg, d: int) -> list[int]:
        if isinstance(leg, EToken):
            tok = self._resolve_dyn_tok(leg.token, d)
            if not tok:
                return []
            pl = self._get_doc_map(tok).get(d)
            return list(pl) if pl else []
        if isinstance(leg, ENear):
            t1 = self._resolve_dyn_tok(leg.left, d)
            t2 = self._resolve_dyn_tok(leg.right, d)
            p1 = self._get_doc_map(t1).get(d) if t1 else None
            p2 = self._get_doc_map(t2).get(d) if t2 else None
            if not p1 or not p2:
                return []
            return _near_anchor_positions(p1, p2, leg.width, leg.ordered)
        if isinstance(leg, ENearPhrase):
            p1 = self._operand_positions(leg.left, d)
            p2 = self._operand_positions(leg.right, d)
            if not p1 or not p2:
                return []
            return _near_anchor_positions(p1, p2, leg.width, leg.ordered)
        if isinstance(leg, EPhrase):
            words = [self._resolve_dyn_tok(w, d) for w in leg.text.lower().split()]
            if not words or any(not w for w in words):
                return []
            return self._phrase_anchor_positions(words, d)
        return []

    def _query_anchor_positions(self, q: EFTSQuery, d: int) -> list[int]:
        pts: list[int] = []
        for leg in q.legs:
            pts.extend(self._leg_anchor_positions(leg, d))
        if not pts and q.or_series:
            for tok in q.or_series:
                rt = self._resolve_dyn_tok(tok, d)
                if rt:
                    pl = self._get_doc_map(rt).get(d)
                    if pl:
                        pts.extend(pl)
        return sorted(set(pts))

    def eval_span_subtract(
        self, rule: EFTSRule, pos_docs: set[int], window: int = 12
    ) -> set[int]:
        """Span subtraction (POS_chain - local_NEG_window).
        Drops a doc only when EVERY matched POS anchor occurrence falls within
        `window` tokens of a `local_neg` anchor match."""
        if not rule.local_neg or not pos_docs:
            return pos_docs
        neg_hits: dict[int, set[int]] = {}
        for nq in rule.local_neg:
            matched = self.eval_query(nq, candidate_docs=pos_docs)
            for d in matched:
                neg_hits.setdefault(d, set()).update(
                    self._query_anchor_positions(nq, d)
                )
        if not neg_hits:
            return pos_docs
        kept: set[int] = set()
        for d in pos_docs:
            npos = neg_hits.get(d)
            if not npos:
                kept.add(d)
                continue
            ppos = self._query_anchor_positions(rule.pos, d)
            if not ppos:
                continue
            if any(all(abs(p - np) > window for np in npos) for p in ppos):
                kept.add(d)
        return kept

    def eval_rule(
        self, rule: EFTSRule, candidate_docs: set[int] | None = None
    ) -> set[int]:
        pos_docs = self.eval_query(rule.pos, candidate_docs=candidate_docs)
        if not pos_docs:
            return set()
        if rule.era_max is not None:
            pos_docs = {d for d in pos_docs if self.meta[d]["fy"] <= rule.era_max}
            if not pos_docs:
                return set()
        if rule.neg:
            for nq in rule.neg:
                excl = self.eval_query(nq, candidate_docs=pos_docs)
                pos_docs -= excl
                if not pos_docs:
                    return set()
        if rule.local_neg:
            pos_docs = self.eval_span_subtract(
                rule, pos_docs, window=rule.local_neg_win
            )
            if not pos_docs:
                return set()
        if rule.min_hits > 1:
            cnts = self.count_primary_leg(rule.pos, pos_docs)
            pos_docs = {d for d in pos_docs if cnts.get(d, 0) >= rule.min_hits}
            if not pos_docs:
                return set()
        return pos_docs

    def compute_class_counts(
        self, candidate_docs: set[int] | None = None
    ) -> tuple[dict[str, dict[int, int]], dict[int, int]]:
        """Compute pure-EFTS per-class positional hit counts (COUNT_rc) and total derivative density."""
        core_queries = {
            "ir": (
                EFTSQuery((ENear("interest", "rate", 2),)),
                EFTSQuery((EPhrase("rate swap"),)),
                EFTSQuery((EPhrase("rate swaps"),)),
            ),
            "fx": (
                EFTSQuery((ENear("foreign", "currency", 2),)),
                EFTSQuery((ENear("foreign", "exchange", 2),)),
                EFTSQuery((ENear("currency", "swap", 2),)),
                EFTSQuery((ENear("currency", "swaps", 2),)),
                EFTSQuery((ENear("currency", "collar", 2),)),
                EFTSQuery((ENear("participating", "forward", 2),)),
                EFTSQuery((ENear("currency", "futures", 2),)),
                EFTSQuery((ENear("cross", "currency", 2),)),
            ),
            "cp": (
                EFTSQuery((ENear("commodity", "swap", 4),)),
                EFTSQuery((ENear("commodity", "swaps", 4),)),
                EFTSQuery((ENear("commodity", "futures", 4),)),
                EFTSQuery((ENear("commodity", "contracts", 4),)),
                EFTSQuery((ENear("commodity", "hedging", 4),)),
                EFTSQuery((ENear("natural", "gas", 2),)),
                EFTSQuery((ENear("crude", "oil", 2),)),
                EFTSQuery((ENear("spark", "spread", 2),)),
                EFTSQuery((ENear("forward", "freight", 2),)),
                EFTSQuery((ENear("commodity", "forward", 2),)),
                EFTSQuery((ENear("freight", "agreements", 2),)),
            ),
            "cr": (
                EFTSQuery((ENear("credit", "default", 2),)),
                EFTSQuery((ENear("credit", "derivative", 2),)),
                EFTSQuery((ENear("credit", "derivatives", 2),)),
                EFTSQuery((ENear("return", "swap", 2),)),
                EFTSQuery((ENear("return", "swaps", 2),)),
                EFTSQuery((ENear("risk", "participation", 2),)),
                EFTSQuery((ENear("credit", "linked", 2),)),
                EFTSQuery((ENear("credit", "contingent", 2),)),
                EFTSQuery((ENear("swap", "participation", 2),)),
                EFTSQuery((ENear("basket", "swap", 2),)),
                EFTSQuery((EPhrase("first to default"),)),
                EFTSQuery((ENear("sold", "protection", 2),)),
                EFTSQuery((ENear("purchased", "credit", 2),)),
                EFTSQuery((ENear("synthetic", "collateralized", 2),)),
                EFTSQuery((EToken("cdx"),)),
                EFTSQuery((EToken("cmbx"),)),
                EFTSQuery((EToken("itraxx"),)),
                EFTSQuery((EPhrase("maximum potential future"),)),
            ),
            "eq": (
                EFTSQuery((ENear("warrant", "liability", 3),)),
                EFTSQuery((ENear("warrants", "liabilities", 3),)),
                EFTSQuery((ENear("warrants", "liability", 3),)),
                EFTSQuery((ENear("derivative", "warrant", 3),)),
                EFTSQuery((ENear("derivative", "warrants", 3),)),
                EFTSQuery((ENear("equity", "swap", 2),)),
                EFTSQuery((ENear("equity", "swaps", 2),)),
                EFTSQuery((ENear("equity", "derivative", 2),)),
                EFTSQuery((ENear("equity", "derivatives", 2),)),
                EFTSQuery((ENear("conversion", "option", 2),)),
                EFTSQuery((ENear("conversion", "options", 2),)),
                EFTSQuery((ENear("embedded", "derivative", 2),)),
                EFTSQuery((ENear("prepaid", "forward", 2),)),
                EFTSQuery((ENear("prepaid", "repurchase", 2),)),
                EFTSQuery((ENear("accelerated", "share", 2),)),
                EFTSQuery((ENear("dividend", "swap", 2),)),
                EFTSQuery((ENear("capped", "call", 2),)),
                EFTSQuery((ENear("call", "spread", 2),)),
                EFTSQuery((ENear("equity", "indexed", 2),)),
                EFTSQuery((EToken("prides"),)),
                EFTSQuery((ENear("bifurcated", "embedded", 2),)),
            ),
        }
        docs_iter = candidate_docs if candidate_docs is not None else range(self.n_docs)
        counts_rc: dict[str, dict[int, int]] = {rc: {} for rc in core_queries}
        total_deriv: dict[int, int] = {d: 0 for d in docs_iter}
        for rc, qs in core_queries.items():
            cdict = counts_rc[rc]
            for q in qs:
                hs = self.eval_query(q, candidate_docs=candidate_docs)
                cnts = self.count_primary_leg(q, hs)
                for d, c in cnts.items():
                    cdict[d] = cdict.get(d, 0) + c
                    total_deriv[d] = total_deriv.get(d, 0) + c
        return counts_rc, total_deriv

    def eval_lifecycle_states(
        self, rc: str, candidate_docs: set[int] | None = None
    ) -> tuple[set[int], set[int], set[int]]:
        """Evaluate 4-state HitSet lifecycle: (S_zero, S_nonuse_clean, S_active_clean)."""
        s_zero_shared = (
            EFTSQuery((ENear("no", "derivatives", 4), EToken("outstanding"))),
            EFTSQuery((ENear("no", "derivative", 4), EToken("outstanding"))),
            EFTSQuery((ENear("zero", "notional", 4),)),
            EFTSQuery((ENear("nil", "notional", 5),)),
            EFTSQuery((ENear("nil", "nil", 4),)),
            EFTSQuery((ENear("zero", "zero", 4),)),
            EFTSQuery((EPhrase("no open"), EToken("derivatives"))),
            EFTSQuery((EPhrase("no open"), EToken("swaps"))),
            EFTSQuery((EPhrase("did not hold"), EToken("derivatives"))),
            EFTSQuery((EPhrase("did not enter"), EToken("derivatives"))),
        )
        s_zero_cls = {
            "cr": (
                EFTSQuery(
                    (ENear("no", "credit", 3), ENear("credit", "derivatives", 2))
                ),
                EFTSQuery((ENear("not", "hold", 5), ENear("credit", "derivatives", 2))),
                EFTSQuery((ENear("not", "use", 5), ENear("credit", "derivatives", 2))),
                EFTSQuery((EPhrase("net cash amount"), EToken("settled"))),
                EFTSQuery((EToken("terminated"), EPhrase("scheduled maturity"))),
                EFTSQuery((EPhrase("swap at inception"),)),
                EFTSQuery((EPhrase("matured at the"), EToken("{fy}"))),
                EFTSQuery(
                    (ENear("reached", "maturity", 3), ENear("maturity", "{fy}", 4))
                ),
                EFTSQuery((ENear("terminated", "inception", 6),)),
                EFTSQuery((ENear("settled", "credit", 6), ENear("credit", "event", 3))),
            ),
            "cp": (
                EFTSQuery(
                    (ENear("no", "commodity", 3), ENear("commodity", "derivatives", 2))
                ),
                EFTSQuery((ENear("not", "hedge", 5), EToken("commodity"))),
            ),
            "eq": (
                EFTSQuery(
                    (ENear("no", "equity", 3), ENear("equity", "derivatives", 2))
                ),
                EFTSQuery((ENear("not", "hold", 5), ENear("equity", "derivatives", 2))),
                EFTSQuery((EPhrase("no embedded derivatives"),)),
                EFTSQuery((EPhrase("no embedded derivative"),)),
                EFTSQuery((EPhrase("no freestanding derivatives"),)),
            ),
        }
        s_nonuse_cls = {
            "cp": (EFTSQuery((EPhrase("normal purchases"), EPhrase("normal sales"))),),
            "eq": (
                EFTSQuery((ENear("warrants", "indexed", 8), ENear("own", "stock", 3))),
                EFTSQuery(
                    (ENear("warrants", "additional", 4), ENear("paid", "capital", 3))
                ),
                EFTSQuery((EPhrase("classified as equity"), EToken("warrants"))),
                EFTSQuery((EPhrase("warrants classified as equity"),)),
                EFTSQuery((EPhrase("equity classification"), EToken("warrants"))),
                EFTSQuery((ENear("not", "derivative", 3), EToken("warrants"))),
                EFTSQuery((EPhrase("classified as equity"), EToken("warrant"))),
                EFTSQuery((EPhrase("equity classification"), EToken("warrant"))),
                EFTSQuery((ENear("not", "derivative", 3), EToken("warrant"))),
                EFTSQuery((EPhrase("classified in stockholders equity"),)),
                EFTSQuery((EPhrase("classified within stockholders equity"),)),
                EFTSQuery((EPhrase("not considered derivatives"),)),
                EFTSQuery((EPhrase("not derivative instruments"),)),
            ),
        }
        s_active_cls = {
            "ir": (
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swaps", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swap", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swaps", "fair", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swap", "fair", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swaps", "outstanding", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("interest", "rate", 2),
                        ENear("swap", "outstanding", 8),
                        EToken("{fy}"),
                    )
                ),
            ),
            "fx": (
                EFTSQuery(
                    (
                        ENear("foreign", "currency", 2),
                        ENear("currency", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("foreign", "exchange", 2),
                        ENear("contracts", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("foreign", "currency", 2),
                        ENear("forward", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("foreign", "currency", 2),
                        ENear("forwards", "notional", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("foreign", "currency", 2),
                        ENear("forward", "fair", 8),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("foreign", "currency", 2),
                        ENear("forwards", "fair", 8),
                        EToken("{fy}"),
                    )
                ),
            ),
            "cp": (
                EFTSQuery(
                    (
                        ENear("commodity", "contracts", 3),
                        EToken("notional"),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (ENear("commodity", "swaps", 4), EToken("notional"), EToken("{fy}"))
                ),
                EFTSQuery(
                    (
                        ENear("natural", "gas", 2),
                        ENear("gas", "swaps", 4),
                        EToken("{fy}"),
                    )
                ),
            ),
            "cr": (
                EFTSQuery(
                    (ENear("default", "swaps", 2), EToken("notional"), EToken("{fy}"))
                ),
                EFTSQuery(
                    (
                        ENear("default", "swaps", 2),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("credit", "derivatives", 2),
                        EToken("notional"),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (ENear("return", "swaps", 2), EToken("notional"), EToken("{fy}"))
                ),
            ),
            "eq": (
                EFTSQuery(
                    (
                        ENear("warrant", "liabilities", 3),
                        ENear("level", "3", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrants", "liabilities", 3),
                        ENear("level", "3", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrant", "liability", 3),
                        ENear("level", "3", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrants", "liability", 3),
                        ENear("level", "3", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrant", "liability", 2),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrants", "liability", 3),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("warrants", "liabilities", 3),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("derivative", "warrants", 3),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (ENear("equity", "swaps", 2), EToken("notional"), EToken("{fy}"))
                ),
                EFTSQuery(
                    (
                        ENear("equity", "swap", 2),
                        ENear("fair", "value", 2),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("conversion", "option", 2),
                        EToken("bifurcated"),
                        EToken("{fy}"),
                    )
                ),
                EFTSQuery(
                    (
                        ENear("embedded", "derivative", 2),
                        EToken("bifurcated"),
                        EToken("{fy}"),
                    )
                ),
            ),
        }
        s_zero: set[int] = set()
        for q in s_zero_shared:
            s_zero |= self.eval_query(q, candidate_docs=candidate_docs)
        for q in s_zero_cls.get(rc, ()):
            s_zero |= self.eval_query(q, candidate_docs=candidate_docs)
        s_nonuse: set[int] = set(s_zero)
        for q in s_nonuse_cls.get(rc, ()):
            s_nonuse |= self.eval_query(q, candidate_docs=candidate_docs)
        s_active: set[int] = set()
        for q in s_active_cls.get(rc, ()):
            s_active |= self.eval_query(q, candidate_docs=candidate_docs)
        return s_zero, s_nonuse, s_active

    def eval_bp_hs(self, candidate_docs: set[int] | None = None) -> set[int]:
        """Evaluate boilerplate/policy/VaR/sensitivity HitSet (bp_hs) for Era+Burden gating."""
        bp_queries = (
            EFTSQuery(
                (ENear("sensitivity", "analysis", 2), ENear("market", "risk", 2))
            ),
            EFTSQuery((EPhrase("value at risk"),)),
            EFTSQuery(
                (ENear("fair", "value", 2), EPhrase("hypothetical"), EToken("risk"))
            ),
            EFTSQuery(
                (ENear("risk", "management", 2), ENear("policy", "derivatives", 6))
            ),
            EFTSQuery((EPhrase("asc 815"),)),
            EFTSQuery((EPhrase("fas 133"),)),
            EFTSQuery((EPhrase("sfas 133"),)),
            EFTSQuery((EPhrase("topic 815"),)),
            EFTSQuery((EPhrase("fas 161"),)),
        )
        bp: set[int] = set()
        for bq in bp_queries:
            bp |= self.eval_query(bq, candidate_docs=candidate_docs)
        return bp

    def eval_s_unstated(
        self,
        candidate_docs: set[int] | None = None,
        counts_cache: tuple[dict[str, dict[int, int]], dict[int, int]] | None = None,
    ) -> set[int]:
        """Evaluate S_unstated: docs with zero instrument-core hits across all 5 classes."""
        if counts_cache is None:
            counts_cache = self.compute_class_counts(candidate_docs=candidate_docs)
        _, total_deriv = counts_cache
        docs_iter = candidate_docs if candidate_docs is not None else range(self.n_docs)
        return {d for d in docs_iter if total_deriv.get(d, 0) == 0}

    def eval_s_conflict(
        self,
        rc: str,
        pos_hits: set[int],
        std_quorum: dict[int, int] | None = None,
        counts_cache: tuple[dict[str, dict[int, int]], dict[int, int]] | None = None,
    ) -> tuple[set[int], set[int]]:
        """Identify S_conflict (pos & (s_nonuse - s_active)) and return (s_conflict, drop_conflict)."""
        if not pos_hits:
            return set(), set()
        _, s_nonuse, s_active = self.eval_lifecycle_states(rc, candidate_docs=pos_hits)
        s_conflict = pos_hits & (s_nonuse - s_active)
        if not s_conflict:
            return set(), set()
        if counts_cache is not None:
            c_rc = counts_cache[0].get(rc, {})
            tot_d = counts_cache[1]
        else:
            c_rc, tot_d = {}, {}
        q_map = std_quorum or {}
        drop_conflict = {
            d
            for d in s_conflict
            if q_map.get(d, 0) < 2
            and not (
                c_rc.get(d, 0) >= 3
                and (c_rc.get(d, 0) / max(1, tot_d.get(d, 0))) >= 0.25
            )
        }
        return s_conflict, drop_conflict

    def eval_within_span(
        self,
        left_tok: str,
        right_tok: str,
        width: int,
        candidate_docs: set[int] | None = None,
        ordered: bool = True,
    ) -> set[int]:
        """Pure positional Within-clause token span check using inv_pos (0 re)."""
        out: set[int] = set()
        d1 = self.inv_docs.get(left_tok)
        p1 = self.inv_pos.get(left_tok)
        d2 = self.inv_docs.get(right_tok)
        p2 = self.inv_pos.get(right_tok)
        if not d1 or not d2 or not p1 or not p2:
            return out
        m1 = {
            d: pos
            for d, pos in zip(d1, p1)
            if candidate_docs is None or d in candidate_docs
        }
        m2 = {
            d: pos
            for d, pos in zip(d2, p2)
            if candidate_docs is None or d in candidate_docs
        }
        for d, pos1 in m1.items():
            pos2 = m2.get(d)
            if pos2 is None:
                continue
            i = j = 0
            while i < len(pos1) and j < len(pos2):
                diff = pos2[j] - pos1[i]
                if ordered:
                    if 0 < diff <= width:
                        out.add(d)
                        break
                    elif diff <= 0:
                        j += 1
                    else:
                        i += 1
                else:
                    if abs(diff) <= width:
                        out.add(d)
                        break
                    elif pos1[i] < pos2[j]:
                        i += 1
                    else:
                        j += 1
        return out

    def eval_ex13_incorp_candidates(
        self, candidate_docs: set[int] | None = None
    ) -> set[int]:
        """Identify pre-2011 10-K wrappers delegating disclosures via incorporation by reference (EX-13)."""
        q_incorp = EFTSQuery((EToken("incorp"), EToken("sic")))
        hits = self.eval_query(q_incorp, candidate_docs=candidate_docs)
        return {d for d in hits if self.meta[d]["fy"] <= 2010}

    def score_class_rules(
        self,
        rc: str,
        rules: Sequence[EFTSRule],
        candidate_docs: set[int] | None = None,
        density_queries: Sequence[EFTSQuery] | None = None,
        counts_cache: tuple[dict[str, dict[int, int]], dict[int, int]] | None = None,
        bp_hs: set[int] | None = None,
    ) -> set[int]:
        """Score a risk class with 5-tier survival, 4-state lifecycle, bp_hs Era+Burden, and COUNT>=5+REL>=25%."""
        strong_hits: set[int] = set()
        tier15_hits: set[int] = set()
        std_hits: set[int] = set()
        weak_hits: set[int] = set()
        fluff_hits: set[int] = set()
        std_quorum: dict[int, int] = {}
        t1_warr_eq_hits: set[int] = set()
        total_eq_hits: dict[int, int] = {}
        non_warrant_eq_hits: set[int] = set()
        _non_warr_markers = (
            "trs",
            "eq_swap",
            "equi_swap",
            "convpref",
            "promissory",
            "eq_link",
            "eq_fut",
            "idx_opt",
            "conv_opt",
            "conv_feat",
            "prepaid_fwd",
            "trss",
            "asr",
            "capped_call",
            "call_spread",
            "emb_deriv",
            "put_opt",
            "putopt",
            "var_ann",
            "idx_ann",
            "annuity",
            "mand_conv",
        )
        for r in rules:
            hs = self.eval_rule(r, candidate_docs=candidate_docs)
            is_nw = rc == "eq" and any(m in r.rule_id for m in _non_warr_markers)
            if rc == "eq" and hs:
                for d in hs:
                    total_eq_hits[d] = total_eq_hits.get(d, 0) + 1
                if is_nw:
                    non_warrant_eq_hits |= hs
            rank = TIER_SURVIVAL_RANK.get(r.tier, 2)
            if rank <= 1:
                if rc == "eq" and r.tier == "tier1" and not is_nw:
                    t1_warr_eq_hits |= hs
                else:
                    strong_hits |= hs
            else:
                if rank == 1.5:
                    tier15_hits |= hs
                elif rank >= 4:
                    fluff_hits |= hs
                elif rank >= 3:
                    weak_hits |= hs
                std_hits |= hs
                for d in hs:
                    std_quorum[d] = std_quorum.get(d, 0) + 1

        if counts_cache is None and (density_queries or std_hits or t1_warr_eq_hits):
            counts_cache = self.compute_class_counts(candidate_docs=candidate_docs)
        if counts_cache is not None:
            counts_rc, total_deriv = counts_cache
            c_rc = counts_rc.get(rc, {})
        else:
            c_rc, total_deriv = {}, {}

        eq_or_std = std_hits | t1_warr_eq_hits
        if eq_or_std and bp_hs is None:
            bp_hs = self.eval_bp_hs(candidate_docs=eq_or_std)
        if rc == "eq" and eq_or_std:
            eq_bp = (
                self.eval_query(
                    EFTSQuery((ENear("stock", "based", 2), EToken("compensation"))),
                    candidate_docs=eq_or_std,
                )
                | self.eval_query(
                    EFTSQuery((ENear("share", "based", 2), EToken("compensation"))),
                    candidate_docs=eq_or_std,
                )
                | self.eval_query(
                    EFTSQuery((EPhrase("stockholders equity"), EToken("warrants"))),
                    candidate_docs=eq_or_std,
                )
            )
            bp_hs = (bp_hs or set()) | eq_bp

        if t1_warr_eq_hits:
            for d in t1_warr_eq_hits:
                cnt = c_rc.get(d, 0)
                rel = cnt / max(1, total_deriv.get(d, 0))
                if (
                    d in non_warrant_eq_hits
                    or self.meta[d]["fy"] <= 2004
                    or bp_hs is None
                    or d not in bp_hs
                    or total_eq_hits.get(d, 0) >= 2
                    or (cnt >= 5 and rel >= 0.25)
                ):
                    strong_hits.add(d)

        # Era + Burden gating on standard-tier hits:
        # <=2004: thin-slot relaxation (q>=1)
        # 2005+ with bp_hs (burden elevated): require q>=2 (or d in strong_hits or COUNT>=5 & REL>=25%)
        kept_std: set[int] = set()
        for d in std_hits:
            if d in strong_hits:
                kept_std.add(d)
                continue
            cnt = c_rc.get(d, 0)
            rel = cnt / max(1, total_deriv.get(d, 0))
            if d in fluff_hits and std_quorum.get(d, 0) < 2:
                if not (cnt >= 5 and rel >= 0.25):
                    continue
            if d in weak_hits and self.meta[d]["fy"] >= 2005:
                if std_quorum.get(d, 0) < 2 and not (cnt >= 5 and rel >= 0.25):
                    continue
            if self.meta[d]["fy"] <= 2004 or d in tier15_hits:
                kept_std.add(d)
            elif rc == "eq" or (bp_hs is not None and d in bp_hs):
                if std_quorum.get(d, 0) >= 2 or (cnt >= 3 and rel >= 0.15):
                    kept_std.add(d)
            else:
                kept_std.add(d)

        if rc == "eq" and strong_hits:
            s1_eq_strong = {
                d
                for d in strong_hits
                if total_eq_hits.get(d, 0) == 1 and d not in non_warrant_eq_hits
            }
            if s1_eq_strong:
                _, _, s_active_eq_s1 = self.eval_lifecycle_states(
                    "eq", candidate_docs=s1_eq_strong
                )
                nu_eq_s1 = (
                    self.eval_query(
                        EFTSQuery((EPhrase("no embedded"),)),
                        candidate_docs=s1_eq_strong,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("equity classified"),)),
                        candidate_docs=s1_eq_strong,
                    )
                ) - s_active_eq_s1
                strong_hits -= nu_eq_s1

        if kept_std:
            if rc == "eq":
                _, drop_conflict = self.eval_s_conflict(
                    rc, kept_std, std_quorum=std_quorum, counts_cache=counts_cache
                )
                if non_warrant_eq_hits:
                    s_zero_eq, _, s_active_eq = self.eval_lifecycle_states(
                        "eq", candidate_docs=drop_conflict & non_warrant_eq_hits
                    )
                    keep_non_warr = (drop_conflict & non_warrant_eq_hits) - (
                        s_zero_eq - s_active_eq
                    )
                    drop_conflict -= keep_non_warr
                kept_std -= drop_conflict
                q1_eq = {d for d in kept_std if std_quorum.get(d, 0) <= 1}
                if q1_eq:
                    _, _, s_active_eq_q1 = self.eval_lifecycle_states(
                        "eq", candidate_docs=q1_eq
                    )
                    exp_eq = self.eval_query(
                        EFTSQuery(
                            (
                                ENear("expired", "unexercised", 4),
                                ENear("unexercised", "{fy}", 8),
                            )
                        ),
                        candidate_docs=q1_eq,
                    )
                    nu_eq_q1 = (
                        self.eval_query(
                            EFTSQuery((EPhrase("not bifurcated"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("no embedded"),)), candidate_docs=q1_eq
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("classified as equity"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("no derivative liabilities"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("not subject to bifurcation"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("not a derivative"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("no embedded derivatives"),)),
                            candidate_docs=q1_eq,
                        )
                        | self.eval_query(
                            EFTSQuery((EPhrase("no derivative liability"),)),
                            candidate_docs=q1_eq,
                        )
                    ) - s_active_eq_q1
                    kept_std -= exp_eq | nu_eq_q1
            else:
                _, drop_conflict = self.eval_s_conflict(
                    rc,
                    kept_std & (weak_hits | fluff_hits),
                    std_quorum=std_quorum,
                    counts_cache=counts_cache,
                )
                kept_std -= drop_conflict
                if rc == "cr" and kept_std:
                    s_zero_cr, _, s_active_cr = self.eval_lifecycle_states(
                        "cr", candidate_docs=kept_std
                    )
                    kept_std -= {
                        d
                        for d in (kept_std & (s_zero_cr - s_active_cr))
                        if std_quorum.get(d, 0) < 2
                        and not (
                            c_rc.get(d, 0) >= 3
                            and (c_rc.get(d, 0) / max(1, total_deriv.get(d, 0))) >= 0.25
                        )
                    }
                    q1_cr = {d for d in kept_std if std_quorum.get(d, 0) <= 1}
                    if q1_cr:
                        nu_cr_q1 = (
                            self.eval_query(
                                EFTSQuery((EPhrase("no credit derivatives"),)),
                                candidate_docs=q1_cr,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        EPhrase("lines of credit"),
                                        EPhrase("no derivatives"),
                                    )
                                ),
                                candidate_docs=q1_cr,
                            )
                        ) - s_active_cr
                        kept_std -= nu_cr_q1
                elif rc == "cp" and kept_std:
                    q1_cp = {d for d in kept_std if std_quorum.get(d, 0) <= 1}
                    if q1_cp:
                        _, _, s_active_cp_q1 = self.eval_lifecycle_states(
                            "cp", candidate_docs=q1_cp
                        )
                        nu_cp_q1 = (
                            self.eval_query(
                                EFTSQuery((EPhrase("no commodity derivatives"),)),
                                candidate_docs=q1_cp,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        EPhrase("normal purchases"),
                                        EPhrase("normal sales"),
                                        EPhrase("not accounted for"),
                                    )
                                ),
                                candidate_docs=q1_cp,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("no futures contracts"),)),
                                candidate_docs=q1_cp,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("did not have any commodity"),)),
                                candidate_docs=q1_cp,
                            )
                        ) - s_active_cp_q1
                        kept_std -= nu_cp_q1
                if rc == "ir":
                    q1_ir = {d for d in kept_std if std_quorum.get(d, 0) <= 1}
                    if q1_ir:
                        act_ir: set[int] = set()
                        for inst in (
                            "swap",
                            "swaps",
                            "cap",
                            "caps",
                            "collar",
                            "collars",
                            "floor",
                            "floors",
                            "swaption",
                            "swaptions",
                            "lock",
                            "locks",
                            "fra",
                            "futures",
                            "basis",
                            "irlc",
                        ):
                            for st in (
                                "notional",
                                "outstanding",
                                "million",
                                "billion",
                                "fair",
                                "designated",
                                "maturity",
                                "maturities",
                            ):
                                act_ir |= self.eval_query(
                                    EFTSQuery((ENear(inst, st, 8),)),
                                    candidate_docs=q1_ir,
                                )
                        nu2_ir = (
                            self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("no", "swaps", 5),
                                        ENear("swaps", "outstanding", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("no", "swap", 5),
                                        ENear("swap", "outstanding", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (ENear("did", "have", 3), ENear("no", "swaps", 8))
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (ENear("not", "hold", 3), ENear("rate", "swaps", 8))
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("did not have any interest"),)),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        EPhrase("do not hold any"),
                                        EPhrase("interest rate"),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                        )
                        term_ir = (
                            self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("swap", "expired", 6),
                                        ENear("expired", "{fy}", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("swaps", "expired", 6),
                                        ENear("expired", "{fy}", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("cap", "expired", 6),
                                        ENear("expired", "{fy}", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("swap", "expiration", 6),
                                        ENear("expiration", "{fy}", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("swaps", "terminated", 6),
                                        ENear("terminated", "{fy}", 6),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (EToken("unwound"), ENear("amortized", "over", 3))
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (ENear("settle", "swap", 5), EPhrase("debt repaid"))
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("may utilize interest rate"),)),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("selectively uses derivative"),)),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery(
                                    (EPhrase("will on occasion"), EPhrase("enter into"))
                                ),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("cap growth"),)),
                                candidate_docs=q1_ir,
                            )
                        )
                        ir_spec_act: set[int] = set()
                        for inst in (
                            "swap",
                            "swaps",
                            "cap",
                            "caps",
                            "collar",
                            "collars",
                            "floor",
                            "floors",
                            "swaption",
                            "swaptions",
                        ):
                            ir_spec_act |= self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("interest", "rate", 2),
                                        ENear("rate", inst, 4),
                                    )
                                ),
                                candidate_docs=q1_ir,
                            )
                        comm_ir = (
                            self.eval_query(
                                EFTSQuery((EPhrase("commodity derivative"),)),
                                candidate_docs=q1_ir,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("commodity derivatives"),)),
                                candidate_docs=q1_ir,
                            )
                        ) - ir_spec_act
                        kept_std -= term_ir | (nu2_ir - act_ir) | comm_ir
                elif rc == "fx":
                    q1_fx = {d for d in kept_std if std_quorum.get(d, 0) <= 1}
                    if q1_fx:
                        fx_spec_act: set[int] = set()
                        for inst in (
                            "forward",
                            "forwards",
                            "swap",
                            "swaps",
                            "option",
                            "options",
                            "collar",
                            "collars",
                            "futures",
                            "hedge",
                            "hedges",
                        ):
                            fx_spec_act |= self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("foreign", "currency", 2),
                                        ENear("currency", inst, 4),
                                    )
                                ),
                                candidate_docs=q1_fx,
                            )
                            fx_spec_act |= self.eval_query(
                                EFTSQuery(
                                    (
                                        ENear("foreign", "exchange", 2),
                                        ENear("exchange", inst, 4),
                                    )
                                ),
                                candidate_docs=q1_fx,
                            )
                        bp_fx_q1 = (
                            self.eval_query(
                                EFTSQuery((EPhrase("words anticipates believes"),)),
                                candidate_docs=q1_fx,
                            )
                            | self.eval_query(
                                EFTSQuery((EPhrase("possible impairment"),)),
                                candidate_docs=q1_fx,
                            )
                        ) - fx_spec_act
                        kept_std -= bp_fx_q1

        if rc == "eq" and strong_hits:
            q0_eq_t1 = {d for d in strong_hits if std_quorum.get(d, 0) == 0}
            if q0_eq_t1:
                _, _, s_active_eq_t1 = self.eval_lifecycle_states(
                    "eq", candidate_docs=q0_eq_t1
                )
                eq_issuer_excl = (
                    self.eval_query(
                        EFTSQuery((EPhrase("no embedded derivative"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("no freestanding derivatives"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("no derivative liabilities"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("warrants classified as equity"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("classified in stockholders equity"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("classified within stockholders equity"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("not considered derivatives"),)),
                        candidate_docs=q0_eq_t1,
                    )
                    | self.eval_query(
                        EFTSQuery((EPhrase("not derivative instruments"),)),
                        candidate_docs=q0_eq_t1,
                    )
                ) - s_active_eq_t1
                strong_hits = strong_hits - eq_issuer_excl

        if rc == "eq" and (strong_hits or kept_std):
            eq_w_cands = {
                d for d in (strong_hits | kept_std) if total_eq_hits.get(d, 0) <= 1
            }
            if eq_w_cands:
                _, _, s_active_eq_w = self.eval_lifecycle_states(
                    "eq", candidate_docs=eq_w_cands
                )
                eq_within_drop = (
                    self.eval_within_span(
                        "no", "embedded", 4, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "no", "call", 3, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "no", "swap", 3, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "no", "warrants", 3, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "no", "forward", 3, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "stock", "redeemed", 4, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "share", "expired", 8, candidate_docs=eq_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "plans", "expired", 3, candidate_docs=eq_w_cands, ordered=True
                    )
                ) - s_active_eq_w
                strong_hits -= eq_within_drop
                kept_std -= eq_within_drop
        elif rc == "fx" and (strong_hits or kept_std):
            fx_w_cands = {
                d for d in (strong_hits | kept_std) if std_quorum.get(d, 0) <= 1
            }
            if fx_w_cands:
                _, _, s_active_fx_w = self.eval_lifecycle_states(
                    "fx", candidate_docs=fx_w_cands
                )
                fx_within_drop = (
                    self.eval_within_span(
                        "no", "currency", 3, candidate_docs=fx_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "zero", "collars", 4, candidate_docs=fx_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "options", "lapsed", 6, candidate_docs=fx_w_cands, ordered=False
                    )
                ) - s_active_fx_w
                strong_hits -= fx_within_drop
                kept_std -= fx_within_drop
        elif rc == "ir" and (strong_hits or kept_std):
            ir_w_cands = {
                d for d in (strong_hits | kept_std) if std_quorum.get(d, 0) <= 1
            }
            if ir_w_cands:
                _, _, s_active_ir_w = self.eval_lifecycle_states(
                    "ir", candidate_docs=ir_w_cands
                )
                ir_within_drop = (
                    self.eval_within_span(
                        "swap", "expired", 4, candidate_docs=ir_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "no", "floor", 3, candidate_docs=ir_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "not", "caps", 8, candidate_docs=ir_w_cands, ordered=True
                    )
                    | self.eval_within_span(
                        "outstanding",
                        "cancelled",
                        6,
                        candidate_docs=ir_w_cands,
                        ordered=True,
                    )
                    | self.eval_within_span(
                        "cap", "terminated", 8, candidate_docs=ir_w_cands, ordered=True
                    )
                ) - s_active_ir_w
                strong_hits -= ir_within_drop
                kept_std -= ir_within_drop
        out = strong_hits | kept_std
        if rc == "cp":
            ex13_cands = self.eval_ex13_incorp_candidates(candidate_docs=candidate_docs)
            if ex13_cands:
                _, s_nonuse_cp, s_active_cp = self.eval_lifecycle_states(
                    "cp", candidate_docs=ex13_cands
                )
                ex13_blocked = s_nonuse_cp - s_active_cp
                ex13_queries = (
                    EFTSQuery((ENear("natural", "gas", 2), EToken("{fy}"))),
                    EFTSQuery((EToken("futures"), EToken("{fy}"))),
                    EFTSQuery((EToken("commodity"), EToken("{fy}"))),
                )
                for eq_q in ex13_queries:
                    out |= (
                        self.eval_query(eq_q, candidate_docs=ex13_cands) - ex13_blocked
                    )
        elif rc == "eq":
            ex13_cands = self.eval_ex13_incorp_candidates(candidate_docs=candidate_docs)
            if ex13_cands:
                _, s_nonuse_eq, s_active_eq = self.eval_lifecycle_states(
                    "eq", candidate_docs=ex13_cands
                )
                ex13_blocked = s_nonuse_eq - s_active_eq
                ex13_queries = (EFTSQuery((EToken("futures"), EToken("{fy}"))),)
                for eq_q in ex13_queries:
                    out |= (
                        self.eval_query(eq_q, candidate_docs=ex13_cands) - ex13_blocked
                    )
        elif rc in ("ir", "fx", "cr"):
            ex13_cands = self.eval_ex13_incorp_candidates(candidate_docs=candidate_docs)
            if ex13_cands:
                _, s_nonuse_rc, s_active_rc = self.eval_lifecycle_states(
                    rc, candidate_docs=ex13_cands
                )
                ex13_blocked = s_nonuse_rc - s_active_rc
                ex13_map = {
                    "ir": (
                        EFTSQuery(
                            (
                                ENear("interest", "rate", 2),
                                EToken("swap"),
                                EToken("{fy}"),
                            )
                        ),
                        EFTSQuery(
                            (
                                ENear("interest", "rate", 2),
                                EToken("swaps"),
                                EToken("{fy}"),
                            )
                        ),
                    ),
                    "fx": (
                        EFTSQuery(
                            (
                                ENear("foreign", "currency", 2),
                                EToken("forward"),
                                EToken("{fy}"),
                            )
                        ),
                        EFTSQuery(
                            (
                                ENear("foreign", "exchange", 2),
                                EToken("forward"),
                                EToken("{fy}"),
                            )
                        ),
                    ),
                    "cr": (
                        EFTSQuery(
                            (
                                ENear("credit", "default", 2),
                                EToken("swap"),
                                EToken("{fy}"),
                            )
                        ),
                        EFTSQuery(
                            (
                                ENear("credit", "default", 2),
                                EToken("swaps"),
                                EToken("{fy}"),
                            )
                        ),
                    ),
                }
                for eq_q in ex13_map[rc]:
                    out |= (
                        self.eval_query(eq_q, candidate_docs=ex13_cands) - ex13_blocked
                    )
        if density_queries:
            _, s_nonuse, s_active = self.eval_lifecycle_states(
                rc, candidate_docs=candidate_docs
            )
            blocked = s_nonuse - s_active
            if rc == "cr":
                blocked |= self.eval_query(
                    EFTSQuery(
                        (ENear("reached", "maturity", 3), ENear("maturity", "{fy}", 4))
                    ),
                    candidate_docs=candidate_docs,
                )
                blocked |= (
                    self.eval_within_span(
                        "reached",
                        "maturity",
                        6,
                        candidate_docs=candidate_docs,
                        ordered=True,
                    )
                    | self.eval_within_span(
                        "terminated",
                        "inception",
                        6,
                        candidate_docs=candidate_docs,
                        ordered=True,
                    )
                    | self.eval_within_span(
                        "held", "no", 2, candidate_docs=candidate_docs, ordered=True
                    )
                    | self.eval_within_span(
                        "settled",
                        "credit",
                        8,
                        candidate_docs=candidate_docs,
                        ordered=True,
                    )
                    | self.eval_within_span(
                        "settled",
                        "itraxx",
                        6,
                        candidate_docs=candidate_docs,
                        ordered=True,
                    )
                )
            for dq in density_queries:
                d_hs = self.eval_query(dq, candidate_docs=candidate_docs) - blocked
                for d in d_hs:
                    min_cnt = 3 if self.meta[d]["fy"] <= 2004 else 5
                    cnt = c_rc.get(d, 0)
                    ratio = cnt / max(1, total_deriv.get(d, 0))
                    is_eq_pure_dgq = rc == "eq" and dq in (
                        EFTSQuery(
                            (ENear("dividend", "swap", 2), EPhrase("balance sheet"))
                        ),
                        EFTSQuery((ENear("dividend", "swap", 2), EToken("capital"))),
                        EFTSQuery((ENear("prepaid", "forward", 2), EToken("market"))),
                    )
                    is_cr_bank = rc == "cr" and cnt >= 20 and ratio >= 0.05
                    if (
                        (cnt >= min_cnt and ratio >= 0.25)
                        or (is_eq_pure_dgq and cnt >= 2 and ratio >= 1.00)
                        or is_cr_bank
                    ):
                        out.add(d)
        return out


def load_knowns(rc: str) -> dict[tuple[int, int], str]:
    g: dict[tuple[int, int], str] = {}
    with KNOWN_PATH().open() as f:
        for row in csv.DictReader(f):
            if row["risk_class"] == rc and row["state"] in (
                "ACTIVE_YE",
                "EXITED_YE",
                "INACTIVE",
            ):
                k = (int(row["cik"]), int(row["fiscal_year"]))
                if k not in g or row["state"] == "ACTIVE_YE":
                    g[k] = row["state"]
    return g


def KNOWN_PATH() -> Path:
    p = Path(os.environ.get("DERIVATIVE_USER_KNOWNS_CSV") or KNOWNS_CSV)
    if not p.exists():
        raise FileNotFoundError(f"Missing knowns CSV: {p}")
    return p


def score_predictions(idx: EFTSIndex, rc: str, pred_docs: set[int]) -> dict[str, dict]:
    g = load_knowns(rc)
    out: dict[str, dict] = {}
    for split_name, mod in (("ALL", None), ("DEV", 0), ("OOS", 1)):
        tp = fp = fn = fp_ex = fp_in = 0
        for i, m in enumerate(idx.meta):
            if mod is not None and (m["cik"] % 2) != mod:
                continue
            st = g.get((m["cik"], m["fy"]))
            if st is None:
                continue
            y_true = st == "ACTIVE_YE"
            pred = i in pred_docs
            if y_true and pred:
                tp += 1
            elif not y_true and pred:
                fp += 1
                if st == "EXITED_YE":
                    fp_ex += 1
                else:
                    fp_in += 1
            elif y_true and not pred:
                fn += 1
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) else 0.0
        mult = 1.0
        if p < 0.75 or r < 0.75:
            mult = 0.0
        else:
            if p < 0.875:
                mult *= 0.5
            if r < 0.80:
                mult *= 0.5
        out[split_name] = {
            "TP": tp,
            "FP": fp,
            "FN": fn,
            "P": p,
            "R": r,
            "F1": f1,
            "Mult": mult,
            "Penalized": f1 * mult,
            "fp_ex": fp_ex,
            "fp_in": fp_in,
        }
    return out


DENSITY_GATED_QUERIES: dict[str, tuple[EFTSQuery, ...]] = {
    "ir": (
        EFTSQuery(
            (
                ENear("interest", "rate", 2),
                ENear("rate", "caps", 2),
                EPhrase("notional principal"),
            )
        ),
        EFTSQuery((EPhrase("rate lock"), EToken("asc"), EToken("notional"))),
        EFTSQuery((EPhrase("interest rate futures"), EToken("unrealized"))),
        EFTSQuery((EPhrase("fixed to floating"), EToken("collar"))),
        EFTSQuery((ENear("treasury", "futures", 3), EToken("collateral"))),
        EFTSQuery((ENear("rate", "swap", 2), EToken("duration"), EToken("strike"))),
        EFTSQuery(
            (ENear("swap", "contract", 3), EToken("facility"), EToken("maturing"))
        ),
        EFTSQuery(
            (
                ENear("swap", "transaction", 3),
                EToken("ineffective"),
                EToken("ineffectiveness"),
            )
        ),
        EFTSQuery(
            (ENear("swap", "fair", 4), EToken("duration"), EToken("ineffective"))
        ),
        EFTSQuery((ENear("swaps", "hedging", 3), EToken("asc"), EToken("collateral"))),
        EFTSQuery((ENear("cap", "agreement", 3), EToken("fixed"), EToken("treasury"))),
    ),
    "fx": (
        EFTSQuery((ENear("currency", "collar", 2), EToken("reclassified"))),
        EFTSQuery((ENear("currency", "swaps", 3), ENear("exchange", "swap", 3))),
        EFTSQuery(
            (
                EPhrase("foreign exchange contracts"),
                EToken("notional"),
                EToken("canadian"),
            )
        ),
        EFTSQuery(
            (
                EPhrase("foreign exchange derivative"),
                EPhrase("fair value"),
                EToken("oci"),
            )
        ),
        EFTSQuery((EPhrase("forward exchange"), EToken("unwind"))),
        EFTSQuery(
            (EPhrase("currency forward"), EToken("floating"), EToken("maturing"))
        ),
        EFTSQuery(
            (EPhrase("forward exchange"), EToken("ineffective"), EToken("netting"))
        ),
        EFTSQuery((EPhrase("currency contracts"), EToken("820"), EToken("collateral"))),
        EFTSQuery(
            (
                EPhrase("foreign exchange contracts"),
                EToken("spread"),
                EToken("unobservable"),
            )
        ),
        EFTSQuery(
            (
                ENear("exchange", "derivatives", 3),
                EToken("amendment"),
                EToken("collateral"),
            )
        ),
        EFTSQuery(
            (ENear("currency", "agreement", 3), EToken("hedges"), EToken("pound"))
        ),
        EFTSQuery((ENear("canadian", "forward", 3), EToken("pound"))),
        EFTSQuery(
            (ENear("exchange", "option", 2), EToken("australian"), EToken("designated"))
        ),
        EFTSQuery(
            (ENear("currency", "agreements", 3), EToken("canadian"), EToken("settled"))
        ),
        EFTSQuery((ENear("currency", "hedging", 3), EToken("hedges"), EToken("yen"))),
        EFTSQuery((ENear("currency", "maturity", 4), EToken("remeasured"))),
        EFTSQuery((ENear("exchange", "fair", 4), EToken("asc"), EToken("remeasured"))),
        EFTSQuery((ENear("australian", "swap", 4), EToken("counterparty"))),
    ),
    "cp": (
        EFTSQuery(
            (ENear("spark", "spread", 2), ENear("fair", "value", 2), EToken("notional"))
        ),
        EFTSQuery(
            (ENear("forward", "freight", 2), EPhrase("cash flow"), EToken("notional"))
        ),
        EFTSQuery((ENear("copper", "futures", 4), EToken("{fy}"))),
        EFTSQuery((ENear("corn", "futures", 4), EToken("{fy}"), EToken("hedges"))),
        EFTSQuery((ENear("soybean", "futures", 4), EToken("{fy}"))),
        EFTSQuery((ENear("price", "swap", 2), EToken("{fy}"))),
        EFTSQuery(
            (
                ENear("heating", "oil", 2),
                EToken("futures"),
                EToken("{fy}"),
                EToken("derivatives"),
            )
        ),
        EFTSQuery((EPhrase("oil futures"), EToken("hedged"))),
        EFTSQuery((ENear("commodity", "swap", 2), EToken("diesel"), EToken("gain"))),
        EFTSQuery(
            (ENear("commodity", "options", 2), EToken("derivatives"), EToken("hedged"))
        ),
        EFTSQuery((ENear("oil", "forward", 4), EToken("termination"))),
        EFTSQuery((ENear("gas", "contract", 4), EToken("diesel"), EToken("hedge"))),
        EFTSQuery((ENear("gas", "contract", 4), EToken("barrels"), EToken("propane"))),
    ),
    "cr": (
        EFTSQuery((ENear("credit", "linked", 2), EToken("notes"), EToken("maturing"))),
        EFTSQuery((ENear("credit", "linked", 2), EToken("notes"), EToken("{fy_p1}"))),
        EFTSQuery((EToken("cdx"), ENear("sold", "protection", 2))),
        EFTSQuery(
            (ENear("synthetic", "collateralized", 2), ENear("sold", "protection", 2))
        ),
    ),
    "eq": (
        EFTSQuery((ENear("dividend", "swap", 2), EPhrase("balance sheet"))),
        EFTSQuery((ENear("dividend", "swap", 2), EToken("capital"))),
        EFTSQuery((ENear("prepaid", "forward", 2), EToken("market"))),
    ),
}
