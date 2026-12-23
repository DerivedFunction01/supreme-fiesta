"""Pure-Python EFTS / ChainSpec token-sequence matcher (zero `re` imports).

Compiles EFTS phrase specifications into a token-level Trie/NFA operating
directly on pre-tokenized lowercase alphanumeric token sequences, with
`\x01` sentence-boundary isolation so no match ever crosses a sentence.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

# Fast ASCII translation table: non-alphanumeric -> space, A-Z -> a-z.
_TRANS_CHARS = []
for _c in range(256):
    _ch = chr(_c)
    if "A" <= _ch <= "Z":
        _TRANS_CHARS.append(_ch.lower())
    elif ("a" <= _ch <= "z") or ("0" <= _ch <= "9"):
        _TRANS_CHARS.append(_ch)
    else:
        _TRANS_CHARS.append(" ")
_ASCII_NORM_TABLE = str.maketrans({chr(i): _TRANS_CHARS[i] for i in range(256)})


def tokenize_alnum(text: str) -> list[str]:
    """Tokenize text into lowercase ASCII alphanumeric tokens without `re`."""
    if not text:
        return []
    if text.isascii():
        return text.translate(_ASCII_NORM_TABLE).split()
    out: list[str] = []
    buf: list[str] = []
    for ch in text:
        o = ord(ch)
        if 65 <= o <= 90:
            buf.append(chr(o + 32))
        elif (97 <= o <= 122) or (48 <= o <= 57):
            buf.append(ch)
        else:
            if buf:
                out.append("".join(buf))
                buf.clear()
    if buf:
        out.append("".join(buf))
    return out


def tokenize_with_spans(text: str) -> list[tuple[int, int, str]]:
    """Return `(start_char, end_char, lower_token)` for ASCII alphanumeric runs."""
    out: list[tuple[int, int, str]] = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        o = ord(ch)
        if (65 <= o <= 90) or (97 <= o <= 122) or (48 <= o <= 57):
            j = i + 1
            while j < n:
                oj = ord(text[j])
                if not ((65 <= oj <= 90) or (97 <= oj <= 122) or (48 <= oj <= 57)):
                    break
                j += 1
            out.append((i, j, text[i:j].lower()))
            i = j
        else:
            i += 1
    return out


# ---------------------------------------------------------------------------
# Pure-Python EFTS Phrase AST & Token-Trie / NFA Compiler
# ---------------------------------------------------------------------------


class _Node:
    __slots__ = ()


class _Empty(_Node):
    pass


class _Sep(_Node):
    """Mandatory token boundary (whitespace/hyphen/slash)."""

    __slots__ = ("optional",)

    def __init__(self, optional: bool = False) -> None:
        self.optional = optional


class _Lit(_Node):
    __slots__ = ("text",)

    def __init__(self, text: str) -> None:
        self.text = text


class _CharClass(_Node):
    """Single-character predicate inside a token (e.g. [a-z], [0-9], [89])."""

    __slots__ = ("allowed",)

    def __init__(self, allowed: frozenset[str]) -> None:
        self.allowed = allowed


class _Seq(_Node):
    __slots__ = ("items",)

    def __init__(self, items: list[_Node]) -> None:
        self.items = items


class _Alt(_Node):
    __slots__ = ("branches",)

    def __init__(self, branches: list[_Node]) -> None:
        self.branches = branches


class _Opt(_Node):
    __slots__ = ("inner",)

    def __init__(self, inner: _Node) -> None:
        self.inner = inner


class _Rep(_Node):
    __slots__ = ("inner", "min_count")

    def __init__(self, inner: _Node, min_count: int) -> None:
        self.inner = inner
        self.min_count = min_count


class _Parser:
    def __init__(self, pat: str) -> None:
        self.s = pat
        self.n = len(pat)
        self.i = 0

    def parse(self) -> _Node:
        node = self._parse_alt()
        return node

    def _parse_alt(self) -> _Node:
        branches = [self._parse_seq()]
        while self.i < self.n and self.s[self.i] == "|":
            self.i += 1
            branches.append(self._parse_seq())
        if len(branches) == 1:
            return branches[0]
        return _Alt(branches)

    def _parse_seq(self) -> _Node:
        items: list[_Node] = []
        while self.i < self.n:
            ch = self.s[self.i]
            if ch in (")", "|"):
                break
            atom = self._parse_atom()
            if atom is not None:
                # Check postfix quantifier ?, +, *
                if self.i < self.n and self.s[self.i] in ("?", "+", "*"):
                    q = self.s[self.i]
                    self.i += 1
                    if q == "?":
                        atom = _Opt(atom)
                    elif q == "+":
                        atom = _Rep(atom, 1)
                    elif q == "*":
                        atom = _Rep(atom, 0)
                    # Optional lazy modifier
                    if self.i < self.n and self.s[self.i] == "?":
                        self.i += 1
                items.append(atom)
        if not items:
            return _Empty()
        if len(items) == 1:
            return items[0]
        return _Seq(items)

    def _parse_atom(self) -> _Node | None:
        ch = self.s[self.i]
        if ch == "(":
            self.i += 1
            if self.i + 1 < self.n and self.s[self.i : self.i + 2] == "?:":
                self.i += 2
            inner = self._parse_alt()
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
            return inner
        if ch == "[":
            return self._parse_charclass()
        if ch == "\\":
            self.i += 1
            if self.i >= self.n:
                return _Empty()
            esc = self.s[self.i]
            self.i += 1
            if esc == "b":
                return _Empty()
            if esc == "s":
                if self.i < self.n and self.s[self.i] == "+":
                    self.i += 1
                    return _Sep(optional=False)
                if self.i < self.n and self.s[self.i] == "*":
                    self.i += 1
                    return _Sep(optional=True)
                return _Sep(optional=False)
            if esc == "d":
                return _CharClass(frozenset("0123456789"))
            if esc in ("-", "\x2f", ".", "(", ")", "[", "]", "$", ",", "'"):
                if esc in ("-", "\x2f"):
                    return _Sep(optional=False)
                return _Empty() if esc in ("$", ",", "'", ".") else _Lit(esc)
            return _Lit(esc.lower())
        if ch in (" ", "\t", "\n"):
            while self.i < self.n and self.s[self.i] in (" ", "\t", "\n"):
                self.i += 1
            return _Sep(optional=False)
        if ch in ("-", "\x2f"):
            self.i += 1
            return _Sep(optional=False)
        # Literal alphanumeric char
        self.i += 1
        o = ord(ch)
        if (65 <= o <= 90) or (97 <= o <= 122) or (48 <= o <= 57):
            return _Lit(ch.lower())
        return _Empty()

    def _parse_charclass(self) -> _Node:
        self.i += 1  # skip '['
        chars: list[str] = []
        has_sep = False
        has_alnum = False
        while self.i < self.n and self.s[self.i] != "]":
            c = self.s[self.i]
            if c == "\\":
                self.i += 1
                if self.i < self.n:
                    esc = self.s[self.i]
                    self.i += 1
                    if esc == "s":
                        has_sep = True
                    elif esc == "d":
                        chars.extend("0123456789")
                        has_alnum = True
                    elif esc in ("-", "\x2f"):
                        has_sep = True
                    else:
                        chars.append(esc.lower())
                        has_alnum = True
                continue
            if c in (" ", "-", "\x2f"):
                # Could be a range like a-z or 0-9
                if (
                    c == "-"
                    and chars
                    and self.i + 1 < self.n
                    and self.s[self.i + 1] != "]"
                ):
                    start_c = chars[-1]
                    end_c = self.s[self.i + 1].lower()
                    if ord(start_c) <= ord(end_c):
                        for code in range(ord(start_c) + 1, ord(end_c) + 1):
                            chars.append(chr(code))
                        self.i += 2
                        has_alnum = True
                        continue
                has_sep = True
                self.i += 1
                continue
            chars.append(c.lower())
            has_alnum = True
            self.i += 1
        if self.i < self.n and self.s[self.i] == "]":
            self.i += 1
        # Consume trailing quantifier on separator charclasses like [\s-]+ or [\s-]?
        if has_sep and not has_alnum:
            if self.i < self.n and self.s[self.i] in ("+", "*", "?"):
                q = self.s[self.i]
                self.i += 1
                return _Sep(optional=(q in ("*", "?")))
            return _Sep(optional=False)
        return _CharClass(frozenset(chars))


# Token predicate representation: either exact str or Callable[[str], bool]
TokenPred = object  # str | Callable[[str], bool]


class _PartialWord:
    """Represents partial word construction during AST expansion."""

    __slots__ = ("done_tokens", "cur_parts")

    def __init__(
        self, done_tokens: tuple[TokenPred, ...], cur_parts: tuple[object, ...]
    ) -> None:
        self.done_tokens = done_tokens
        self.cur_parts = cur_parts


def _collapse_parts(parts: tuple[object, ...]) -> TokenPred | None:
    if not parts:
        return None
    if all(isinstance(p, str) for p in parts):
        return "".join(parts)  # type: ignore[arg-type]
    # Build a fast predicate for char-class + literal parts
    # Merge adjacent strings first
    merged: list[object] = []
    buf: list[str] = []
    for p in parts:
        if isinstance(p, str):
            buf.append(p)
        else:
            if buf:
                merged.append("".join(buf))
                buf.clear()
            merged.append(p)
    if buf:
        merged.append("".join(buf))
    # Check if all parts are fixed-length (str or frozenset)
    if all(isinstance(m, (str, frozenset)) for m in merged):
        total_len = sum(len(m) if isinstance(m, str) else 1 for m in merged)

        def _pred(tok: str) -> bool:
            if len(tok) != total_len:
                return False
            pos = 0
            for m in merged:
                if isinstance(m, str):
                    ln = len(m)
                    if tok[pos : pos + ln] != m:
                        return False
                    pos += ln
                else:
                    if tok[pos] not in m:
                        return False
                    pos += 1
            return True

        return _pred
    # Variable-length predicate (e.g. [0-9]+)
    # Check common case: single (frozenset, '+')
    if len(merged) == 1 and isinstance(merged[0], tuple) and merged[0][0] == "rep":
        allowed, min_c = merged[0][1], merged[0][2]

        def _rep_pred(tok: str) -> bool:
            return len(tok) >= min_c and all(c in allowed for c in tok)

        return _rep_pred
    return lambda tok: False


def _flush_word(pw: _PartialWord) -> tuple[TokenPred, ...]:
    pred = _collapse_parts(pw.cur_parts)
    if pred is None:
        return pw.done_tokens
    return pw.done_tokens + (pred,)


def _expand_node(
    node: _Node, states: list[_PartialWord], limit: int = 32768
) -> list[_PartialWord]:
    if len(states) > limit:
        raise ValueError("Expansion limit exceeded")
    if isinstance(node, _Empty):
        return states
    if isinstance(node, _Lit):
        return [
            _PartialWord(st.done_tokens, st.cur_parts + (node.text,)) for st in states
        ]
    if isinstance(node, _CharClass):
        return [
            _PartialWord(st.done_tokens, st.cur_parts + (node.allowed,))
            for st in states
        ]
    if isinstance(node, _Sep):
        out: list[_PartialWord] = []
        for st in states:
            if node.optional:
                out.append(st)
            flushed = _flush_word(st)
            if flushed != st.done_tokens:
                out.append(_PartialWord(flushed, ()))
            elif not node.optional:
                out.append(st)
        return out
    if isinstance(node, _Seq):
        cur = states
        for item in node.items:
            cur = _expand_node(item, cur, limit)
        return cur
    if isinstance(node, _Alt):
        out = []
        for br in node.branches:
            out.extend(_expand_node(br, states, limit))
        return out
    if isinstance(node, _Opt):
        out = list(states)
        out.extend(_expand_node(node.inner, states, limit))
        return out
    if isinstance(node, _Rep):
        # Handle common intra-token [0-9]+ / [a-z]+
        if isinstance(node.inner, _CharClass):
            rep_tag = ("rep", node.inner.allowed, node.min_count)
            return [
                _PartialWord(st.done_tokens, st.cur_parts + (rep_tag,)) for st in states
            ]
        # Bounded small repetition fallback (up to 4)
        out: list[_PartialWord] = []
        if node.min_count == 0:
            out.extend(states)
        cur = states
        for k in range(1, 5):
            cur = _expand_node(node.inner, cur, limit)
            if k >= node.min_count:
                out.extend(cur)
        return out
    return states


class TokenMatch:
    """Minimal match object compatible with `.start()`, `.end()`, `.group(0)`."""

    __slots__ = ("_start", "_end", "_text")

    def __init__(self, start: int, end: int, text: str) -> None:
        self._start = start
        self._end = end
        self._text = text

    def start(self) -> int:
        return self._start

    def end(self) -> int:
        return self._end

    def group(self, idx: int = 0) -> str:
        return self._text


class TokenPhraseMatcher:
    """Pure-Python compiled token-sequence Trie matcher (zero `re` usage)."""

    def __init__(self, pattern: str) -> None:
        self.pattern = pattern
        ast_root = _Parser(pattern).parse()
        raw_states = _expand_node(ast_root, [_PartialWord((), ())])
        seqs: list[tuple[TokenPred, ...]] = []
        seen_lit: set = set()
        for st in raw_states:
            seq = _flush_word(st)
            if not seq:
                continue
            if all(isinstance(p, str) for p in seq):
                if seq in seen_lit:
                    continue
                seen_lit.add(seq)
            seqs.append(seq)

        # Build Trie: node = {"__lit__": {str: node}, "__pred__": [(callable, node)], "__end__": bool}
        self._root: dict[str, object] = {}
        self._lit_root: dict[str, dict] = {}
        self._pred_root: list[tuple[Callable[[str], bool], dict]] = []
        for seq in seqs:
            cur = self._root
            for p in seq:
                if isinstance(p, str):
                    nxt = cur.get(p)
                    if nxt is None:
                        nxt = {}
                        cur[p] = nxt
                    cur = nxt  # type: ignore[assignment]
                else:
                    preds = cur.get("__preds__")
                    if preds is None:
                        preds = []
                        cur["__preds__"] = preds
                    nxt = None
                    for ep, enode in preds:  # type: ignore[attr-defined]
                        if ep is p:
                            nxt = enode
                            break
                    if nxt is None:
                        nxt = {}
                        preds.append((p, nxt))  # type: ignore[attr-defined]
                    cur = nxt
            cur["__end__"] = True

    def match_token_spans(self, tokens: Sequence[str], doc_id: str) -> frozenset:
        """Match directly against pre-tokenized lowercase `tokens` (with `\x01` sentinels)."""
        out: list[tuple[str, int, int]] = []
        n = len(tokens)
        root = self._root
        i = 0
        while i < n:
            tok = tokens[i]
            if tok == "\x01":
                i += 1
                continue
            # Check root literal & predicates
            cands: list[dict] = []
            nxt = root.get(tok)
            if nxt is not None:
                cands.append(nxt)  # type: ignore[arg-type]
            preds = root.get("__preds__")
            if preds is not None:
                for p, pnode in preds:  # type: ignore[attr-defined]
                    if p(tok):
                        cands.append(pnode)
            if not cands:
                i += 1
                continue
            # BFS/DFS longest match from i
            best_end = -1
            stack = [(cands, i + 1)]
            while stack:
                nodes_list, pos = stack.pop()
                for nd in nodes_list:
                    if "__end__" in nd and pos > best_end:
                        best_end = pos
                if pos >= n:
                    continue
                ntok = tokens[pos]
                if ntok == "\x01":
                    continue
                next_nodes: list[dict] = []
                for nd in nodes_list:
                    nn = nd.get(ntok)
                    if nn is not None:
                        next_nodes.append(nn)  # type: ignore[arg-type]
                    npreds = nd.get("__preds__")
                    if npreds is not None:
                        for p, pnode in npreds:  # type: ignore[attr-defined]
                            if p(ntok):
                                next_nodes.append(pnode)
                if next_nodes:
                    stack.append((next_nodes, pos + 1))
            if best_end > i:
                out.append((doc_id, i, best_end))
                i = best_end
            else:
                i += 1
        return frozenset(out)

    def match_sent_tokens(
        self, tokens_lower: Sequence[str], doc_id: str, base_tok: int = 0
    ) -> frozenset:
        raw = self.match_token_spans(tokens_lower, doc_id)
        if base_tok == 0 or not raw:
            return raw
        return frozenset((d, base_tok + s, base_tok + e) for d, s, e in raw)

    def finditer(self, text: str) -> list[TokenMatch]:
        spans = tokenize_with_spans(text)
        if not spans:
            return []
        toks = [t for _, _, t in spans]
        matched = sorted(self.match_token_spans(toks, "_"), key=lambda x: (x[1], x[2]))
        res: list[TokenMatch] = []
        last_e = -1
        for _, si, ei in matched:
            if si < last_e:
                continue
            cs = spans[si][0]
            ce = spans[ei - 1][1]
            res.append(TokenMatch(cs, ce, text[cs:ce]))
            last_e = ei
        return res

    def search(self, text: str) -> TokenMatch | None:
        spans = tokenize_with_spans(text)
        if not spans:
            return None
        toks = [t for _, _, t in spans]
        matched = self.match_token_spans(toks, "_")
        if not matched:
            return None
        _, si, ei = min(matched, key=lambda x: (x[1], -x[2]))
        cs = spans[si][0]
        ce = spans[ei - 1][1]
        return TokenMatch(cs, ce, text[cs:ce])

    def findall(self, text: str) -> list[str]:
        return [m.group(0) for m in self.finditer(text)]


def compile_phrase(pattern: str) -> TokenPhraseMatcher:
    """Compile an EFTS phrase alternation pattern into a pure-Python TokenPhraseMatcher."""
    return TokenPhraseMatcher(pattern)
