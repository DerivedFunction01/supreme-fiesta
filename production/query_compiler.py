#!/usr/bin/env python3
"""Unified EFTS Hit Cache (SQLite) & Two-Pointer Positional Query Compiler.
Two layers: a live EFTS doc-ID cache keyed by canonical query string,
and a local positional inverted index; both evaluate by two-pointer
merges over sorted doc-ID arrays.
"""

from __future__ import annotations

import bisect
import re
import sqlite3
from collections.abc import Sequence
from pathlib import Path

import numpy as np

TOK_RE = re.compile(r"[a-z0-9]+")
_WS_RE = re.compile(r"\s+")
_NEAR_SPLIT_RE = re.compile(r"\s+near\((\d+)\)\s+")
_PHRASE_SLOP_RE = re.compile(r'^"([^"]+)"~(\d+)$')


def canonicalize_query(q: str) -> str:
    return _WS_RE.sub(" ", q.strip().lower())


def two_pointer_intersect(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """O(n + m) two-pointer intersection of two sorted uint32/int32 arrays."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros(0, dtype=np.int32)
    return np.intersect1d(a, b, assume_unique=True).astype(np.int32)


def two_pointer_union(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if len(a) == 0:
        return b.astype(np.int32)
    if len(b) == 0:
        return a.astype(np.int32)
    return np.union1d(a, b).astype(np.int32)


def two_pointer_near_positions(p1: np.ndarray, p2: np.ndarray, w: int) -> bool:
    """Exact two-pointer check: exists i, j such that 0 < |p1[i] - p2[j]| <= w."""
    i = 0
    j = 0
    n1 = len(p1)
    n2 = len(p2)
    while i < n1 and j < n2:
        d = int(p1[i]) - int(p2[j])
        ad = -d if d < 0 else d
        if 0 < ad <= w:
            return True
        if d < 0:
            i += 1
        else:
            j += 1
    return False


def two_pointer_exact_phrase_positions(pos_lists: list[np.ndarray]) -> bool:
    """Exact contiguous phrase check: exists p in pos_lists[0] with p+k in pos_lists[k]."""
    cur = pos_lists[0]
    for step in range(1, len(pos_lists)):
        nxt = pos_lists[step]
        # Shift cur by +1 and intersect with nxt
        cur = np.intersect1d(cur + 1, nxt, assume_unique=True)
        if len(cur) == 0:
            return False
    return True


def two_pointer_chain_positions(
    pos_lists: list[np.ndarray], wins: Sequence[int]
) -> bool:
    """Exact K-token chain check: t0 NEAR(w0) t1 NEAR(w1) ... t_{K-1}."""
    if len(pos_lists) == 2:
        return two_pointer_near_positions(pos_lists[0], pos_lists[1], int(wins[0]))
    cur = pos_lists[0].tolist()
    for step in range(1, len(pos_lists)):
        nxt = pos_lists[step].tolist()
        w = int(wins[step - 1])
        matched = []
        for pos in nxt:
            i0 = bisect.bisect_left(cur, pos - w)
            while i0 < len(cur) and cur[i0] <= pos + w:
                if cur[i0] != pos:
                    matched.append(pos)
                    break
                i0 += 1
        if not matched:
            return False
        cur = matched
    return True


def two_pointer_slop_positions(pos_lists: list[np.ndarray], slop: int) -> bool:
    """Exact Lucene unordered slop window check: span <= len(words) - 1 + slop."""
    max_span = len(pos_lists) - 1 + int(slop)
    lists = [p.tolist() for p in pos_lists]
    rarest = min(range(len(lists)), key=lambda i: len(lists[i]))
    for anchor in lists[rarest]:
        lo, hi = anchor - max_span, anchor + max_span
        ok = True
        for j, lst in enumerate(lists):
            if j == rarest:
                continue
            idx = bisect.bisect_left(lst, lo)
            if idx >= len(lst) or lst[idx] > hi:
                ok = False
                break
        if ok:
            return True
    return False


class PositionalQueryCompiler:
    """Fast in-memory two-pointer query compiler backed by a CSR positional inverted index."""

    def __init__(self, index_path: Path):
        data = np.load(index_path, allow_pickle=False)
        self.n_docs = int(data["n_docs"][0])
        self.vocab: list[str] = data["vocab"].tolist()
        self.tok2id: dict[str, int] = {t: i for i, t in enumerate(self.vocab)}
        self.tok_doc_offsets = data["tok_doc_offsets"]  # (V+1,)
        self.doc_ids = data["doc_ids"]  # (nnz,)
        self.pos_offsets = data["pos_offsets"]  # (nnz+1,)
        self.positions = data["positions"]  # (total_pos,)
        self._cache: dict[str, np.ndarray] = {}

    def doc_posting(self, token: str) -> tuple[np.ndarray, int]:
        tid = self.tok2id.get(token.lower())
        if tid is None:
            return np.zeros(0, dtype=np.int32), -1
        s = int(self.tok_doc_offsets[tid])
        e = int(self.tok_doc_offsets[tid + 1])
        return self.doc_ids[s:e], s

    def _get_doc_positions(self, token: str, doc_id: int) -> np.ndarray:
        docs, base = self.doc_posting(token)
        if base < 0 or len(docs) == 0:
            return np.zeros(0, dtype=np.int32)
        idx = int(np.searchsorted(docs, doc_id))
        if idx >= len(docs) or int(docs[idx]) != doc_id:
            return np.zeros(0, dtype=np.int32)
        g_idx = base + idx
        return self.positions[
            int(self.pos_offsets[g_idx]) : int(self.pos_offsets[g_idx + 1])
        ]

    def eval_near_chain(self, tokens: Sequence[str], wins: Sequence[int]) -> np.ndarray:
        toks = [t.lower() for t in tokens]
        key = "NEAR:" + "|".join(toks) + ":" + ",".join(str(w) for w in wins)
        if key in self._cache:
            return self._cache[key]
        # Two-pointer intersect doc lists rarest-first
        postings = [self.doc_posting(t)[0] for t in toks]
        if any(len(p) == 0 for p in postings):
            res = np.zeros(0, dtype=np.int32)
            self._cache[key] = res
            return res
        order = sorted(range(len(postings)), key=lambda i: len(postings[i]))
        cand = postings[order[0]]
        for oi in order[1:]:
            cand = two_pointer_intersect(cand, postings[oi])
            if len(cand) == 0:
                break
        hits = []
        for d in cand:
            di = int(d)
            plists = [self._get_doc_positions(t, di) for t in toks]
            if two_pointer_chain_positions(plists, wins):
                hits.append(di)
        res = np.array(hits, dtype=np.int32)
        self._cache[key] = res
        return res

    def eval_phrase(self, phrase: str, slop: int = 0) -> np.ndarray:
        toks = TOK_RE.findall(phrase.lower())
        if not toks:
            return np.zeros(0, dtype=np.int32)
        key = f"PHR:{' '.join(toks)}~{slop}"
        if key in self._cache:
            return self._cache[key]
        if len(toks) == 1:
            res = self.doc_posting(toks[0])[0].copy()
            self._cache[key] = res
            return res
        postings = [self.doc_posting(t)[0] for t in toks]
        if any(len(p) == 0 for p in postings):
            res = np.zeros(0, dtype=np.int32)
            self._cache[key] = res
            return res
        order = sorted(range(len(postings)), key=lambda i: len(postings[i]))
        cand = postings[order[0]]
        for oi in order[1:]:
            cand = two_pointer_intersect(cand, postings[oi])
            if len(cand) == 0:
                break
        hits = []
        for d in cand:
            di = int(d)
            plists = [self._get_doc_positions(t, di) for t in toks]
            ok = (
                two_pointer_exact_phrase_positions(plists)
                if slop == 0
                else two_pointer_slop_positions(plists, slop)
            )
            if ok:
                hits.append(di)
        res = np.array(hits, dtype=np.int32)
        self._cache[key] = res
        return res

    def eval_efts_query(self, query: str) -> np.ndarray:
        """Compile & evaluate an EFTS query string (OR / AND / NEAR(w) / "phrase"~slop / "phrase")."""
        cq = canonicalize_query(query)
        if cq in self._cache:
            return self._cache[cq]
        if " near(" in cq:
            parts = _NEAR_SPLIT_RE.split(cq)
            toks = [parts[i].strip().strip('"') for i in range(0, len(parts), 2)]
            wins = [int(parts[i]) for i in range(1, len(parts), 2)]
            res = self.eval_near_chain(toks, wins)
        elif " and " in cq:
            segs = [s.strip() for s in cq.split(" and ")]
            res = self.eval_efts_query(segs[0])
            for seg in segs[1:]:
                res = two_pointer_intersect(res, self.eval_efts_query(seg))
        elif " or " in cq:
            segs = [s.strip() for s in cq.split(" or ")]
            res = np.zeros(0, dtype=np.int32)
            for seg in segs:
                res = two_pointer_union(res, self.eval_efts_query(seg))
        else:
            m = _PHRASE_SLOP_RE.match(cq)
            if m:
                res = self.eval_phrase(m.group(1), slop=int(m.group(2)))
            else:
                res = self.eval_phrase(cq.strip('"'), slop=0)
        self._cache[cq] = res
        return res


class EftsSqliteHitCache:
    """Canonical SQLite doc-ID hit cache for live EFTS & local fixture hit stores."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")

    def init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS filings (
                filing_id INTEGER PRIMARY KEY AUTOINCREMENT,
                adsh TEXT UNIQUE NOT NULL,
                cik TEXT NOT NULL,
                fiscal_year INTEGER,
                file_date TEXT,
                file_type TEXT NOT NULL,
                is_ex13 INTEGER NOT NULL DEFAULT 0,
                is_multi_reg INTEGER NOT NULL DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_filings_cik_fy ON filings(cik, fiscal_year);

            CREATE TABLE IF NOT EXISTS queries (
                query_id INTEGER PRIMARY KEY AUTOINCREMENT,
                canonical_query TEXT NOT NULL,
                forms TEXT NOT NULL DEFAULT '10-K',
                source_tag TEXT NOT NULL DEFAULT 'prod',
                leaf_id TEXT,
                total_hits INTEGER DEFAULT 0,
                is_complete INTEGER DEFAULT 1,
                UNIQUE(canonical_query, forms, source_tag)
            );

            CREATE TABLE IF NOT EXISTS hits (
                query_id INTEGER NOT NULL,
                filing_id INTEGER NOT NULL,
                PRIMARY KEY (query_id, filing_id)
            ) WITHOUT ROWID;
        """)
        self.conn.commit()

    def get_doc_ids(self, canonical_query: str) -> np.ndarray:
        cq = canonicalize_query(canonical_query)
        rows = self.conn.execute(
            "SELECT DISTINCT h.filing_id FROM hits h JOIN queries q ON h.query_id = "
            "q.query_id WHERE q.canonical_query = ? ORDER BY h.filing_id",
            (cq,),
        ).fetchall()
        return np.array([r[0] for r in rows], dtype=np.int32)

    def close(self):
        self.conn.close()
