import unittest

from production.efts_pure_scorer import EFTSIndex, EFTSQuery, EFTSRule, ENear, EPhrase


class _MiniIndex(EFTSIndex):
    """Minimal in-memory EFTSIndex (sent_ends=None) for span-subtraction tests."""

    def __init__(self, docs_tokens):
        self.meta = {d: {"fy": 2021, "cik": str(1000 + d)} for d in docs_tokens}
        self.sent_ends = None
        self._pos = {}
        for d, toks in docs_tokens.items():
            for i, tok in enumerate(toks):
                self._pos.setdefault(tok, {}).setdefault(d, []).append(i)

    def _resolve_dyn_tok(self, tok, doc_idx):
        if tok == "{fy}":
            return str(self.meta[doc_idx]["fy"])
        return tok.lower()

    def _get_doc_map(self, tok):
        return self._pos.get(tok, {})

    def eval_query(self, q, candidate_docs=None):
        cands = set(self.meta.keys()) if candidate_docs is None else set(candidate_docs)
        out = set()
        for d in cands:
            ok = all(bool(self._leg_anchor_positions(leg, d)) for leg in q.legs)
            if ok and q.or_series:
                ok = any(
                    bool(self._get_doc_map(self._resolve_dyn_tok(t, d)).get(d))
                    for t in q.or_series
                )
            if ok:
                out.add(d)
        return out


class TestSpanSubtract(unittest.TestCase):
    def test_subtracts_local_neg_keeps_distant_active_span(self):
        doc1 = ["no", "interest", "rate", "swap", "contracts", "outstanding", "2021"]
        filler = ["revenue"] * 20
        doc2 = (
            ["no", "interest", "rate", "swap"]
            + filler
            + ["interest", "rate", "swap", "2021"]
        )
        idx = _MiniIndex({1: doc1, 2: doc2})
        rule = EFTSRule(
            rule_id="test_span_sub",
            risk_class="ir",
            pos=EFTSQuery(legs=(ENear("interest", "rate", 2), EPhrase("rate swap"))),
            local_neg=(EFTSQuery(legs=(EPhrase("no interest rate"),)),),
            local_neg_win=12,
        )
        self.assertEqual(idx.eval_rule(rule), {2})


if __name__ == "__main__":
    unittest.main()
