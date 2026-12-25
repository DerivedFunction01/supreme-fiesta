"""Fictional-fixture tests for PseudoSentenceTranslator: the NEAR emission
against hand-derived outputs in the pair file's shape, the sentence-exhaustion
refusal on both paths, and the index backend over a fixture index."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import duckdb  # noqa: F401
except ImportError:
    duckdb = None

from production.efts_index_builder import build_index
from production.efts_pure_scorer import EFTSIndex, EFTSQuery, EToken
from production.pseudo_sentence_translator import (
    PseudoSentenceTranslator,
    SentenceFormRefused,
)

FY2_FORM = {
    "id": "fixture_ir_swaps_fy2",
    "class": "ir",
    "scope": "sent_fy2",
    "pos": {
        "legs": [
            {
                "t": "near",
                "left": "interest",
                "right": "rate",
                "w": 2,
                "ordered": False,
            },
            {"t": "token", "v": "swaps"},
            {"t": "token", "v": "{fy}"},
        ],
        "or_series": [],
    },
    "neg": [
        {"legs": [{"t": "phrase", "v": "no derivative instruments"}], "or_series": []}
    ],
    "sent_neg": [],
    "local_neg": [],
    "local_neg_win": 12,
    "min_hits": 1,
    "era_max": None,
    "tier": "standard",
    "fy": True,
}

SENT_NEG_FORM = {
    "id": "fixture_fx_refused",
    "class": "fx",
    "scope": "sent_pos",
    "pos": {
        "legs": [
            {"t": "phrase", "v": "had forward contracts"},
            {"t": "token", "v": "currency"},
        ],
        "or_series": [],
    },
    "neg": [],
    "sent_neg": [{"legs": [{"t": "phrase", "v": "own equity"}], "or_series": []}],
    "local_neg": [],
    "local_neg_win": 12,
    "min_hits": 2,
    "era_max": None,
    "tier": "standard",
    "fy": True,
}

FIXTURE_ROWS = [
    {
        "doc_id": "fixture-doc-a",
        "cik": 101,
        "fy": 2020,
        "era": "asu2017",
        "accession": "fixture-acc-a",
        "text": (
            "The company does not use interest rate swaps. "
            "Its borrowings are fixed rate only."
        ),
    },
    {
        "doc_id": "fixture-doc-b",
        "cik": 202,
        "fy": 2020,
        "era": "asu2017",
        "accession": "fixture-acc-b",
        "text": (
            "The company uses derivatives. "
            "It does not use interest rate swaps in hedging."
        ),
    },
    {
        "doc_id": "fixture-doc-c",
        "cik": 303,
        "fy": 2019,
        "era": "asu2017",
        "accession": "fixture-acc-c",
        "text": ("Interest rate swaps are used. In 2019 the program continued."),
    },
]


class TestNearEmission(unittest.TestCase):
    def setUp(self) -> None:
        self.tr = PseudoSentenceTranslator()

    def test_fy2_form_emission(self) -> None:
        t = self.tr.translate(FY2_FORM)
        self.assertTrue(t.translated)
        out = t.output
        assert out is not None
        self.assertEqual(out["form"], "doc_level_near")
        self.assertEqual(out["kind"], "pseudo_sentence_level")
        self.assertEqual(out["translation_class"], "slack_wider")
        self.assertEqual(out["slack"]["direction"], "wider")
        self.assertEqual(out["slack"]["favors"], "recall")
        self.assertEqual(out["slack"]["costs"], "precision")
        self.assertIn("L=100 tokens", out["slack"]["basis"])
        self.assertEqual(
            out["mechanisms"],
            {"cooccurrence_live": True, "fy_window_live": True, "fy_window": 2},
        )
        self.assertEqual(out["anchor_token"], "interest")
        self.assertEqual(
            out["legs"],
            [
                {
                    "t": "near",
                    "left": "interest",
                    "right": "rate",
                    "w": 2,
                    "ordered": False,
                    "role": "anchor",
                },
                {
                    "t": "near",
                    "left": "swaps",
                    "right": "interest",
                    "w": 100,
                    "ordered": False,
                    "role": "join_for_token_leg",
                    "for": {"t": "token", "v": "swaps"},
                },
                {
                    "t": "near",
                    "left": "{fy}",
                    "right": "interest",
                    "w": 300,
                    "ordered": False,
                    "role": "fy_window_join",
                },
            ],
        )
        self.assertEqual(
            out["joins"],
            [
                {
                    "form": "NEAR",
                    "left": "swaps",
                    "right": "interest",
                    "w": 100,
                    "ordered": False,
                    "expresses": "same-sentence co-occurrence of this token "
                    "leg with the anchor leg",
                },
                {
                    "form": "NEAR",
                    "left": "{fy}",
                    "right": "interest",
                    "w": 300,
                    "ordered": False,
                    "expresses": "fiscal-year token within +-2 sentences of "
                    "the anchor sentence",
                },
            ],
        )
        self.assertEqual(out["legs_dropped_as_implied"], [])
        self.assertEqual(
            out["guards_carried_verbatim"],
            {"neg": FY2_FORM["neg"], "local_neg": [], "local_neg_win": 12},
        )
        self.assertEqual(out["min_hits"], 1)
        self.assertIsNone(out["era_max"])

    def test_anchor_token_leg_dropped_as_implied(self) -> None:
        form = {
            **FY2_FORM,
            "id": "fixture_ir_implied",
            "pos": {
                "legs": [
                    {
                        "t": "near",
                        "left": "swaps",
                        "right": "fair",
                        "w": 6,
                        "ordered": False,
                    },
                    {"t": "token", "v": "swaps"},
                    {"t": "token", "v": "{fy}"},
                ],
                "or_series": [],
            },
        }
        out = self.tr.translate(form).output
        assert out is not None
        self.assertEqual(
            out["legs_dropped_as_implied"],
            [
                {
                    "leg": {"t": "token", "v": "swaps"},
                    "reason": "token presence implied by the anchor leg",
                }
            ],
        )

    def test_refusal_on_both_paths(self) -> None:
        t = self.tr.translate(SENT_NEG_FORM)
        self.assertFalse(t.translated)
        self.assertIsNone(t.output)
        assert t.refusal is not None
        self.assertIn("sentence-exhaustion guard", t.refusal)
        record = t.record(SENT_NEG_FORM)
        self.assertIsNone(record["wrapper_output"])
        self.assertEqual(record["refusal"], t.refusal)
        with self.assertRaises(SentenceFormRefused):
            self.tr.compile_index_backend(SENT_NEG_FORM)
        with self.assertRaises(SentenceFormRefused):
            self.tr.translate_to_rule(SENT_NEG_FORM)

    def test_unknown_scope_refused_as_invalid(self) -> None:
        form = {**FY2_FORM, "scope": "sent_fy9"}
        with self.assertRaises(ValueError):
            self.tr.translate(form)


@unittest.skipUnless(duckdb is not None, "duckdb not available")
class TestIndexBackend(unittest.TestCase):
    def _index(self, tmp: Path) -> EFTSIndex:
        out = tmp / ("efts_hitcache" + "." + "duck" + "db")
        build_index(FIXTURE_ROWS, out, "fixture-frame", 3)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DERIVATIVE_USER_ALLOW_SUBSET_DB", None)
            return EFTSIndex(duckdb_path=out)

    def test_backend_evaluates_sentence_scope_exactly(self) -> None:
        tr = PseudoSentenceTranslator()
        form = {
            "id": "fixture_ir_nonuse",
            "class": "ir",
            "scope": "sent_pos",
            "pos": {
                "legs": [
                    {"t": "phrase", "v": "does not use"},
                    {
                        "t": "near",
                        "left": "interest",
                        "right": "swaps",
                        "w": 4,
                        "ordered": False,
                    },
                ],
                "or_series": [],
            },
            "neg": [],
            "sent_neg": [],
            "local_neg": [],
            "local_neg_win": 12,
            "min_hits": 1,
            "era_max": None,
            "tier": "standard",
            "fy": False,
        }
        compiled = tr.compile_index_backend(form)
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            self.assertEqual(tr.evaluate_index(idx, compiled), {0, 1})
            # A form whose legs co-occur only across sentences in doc b
            # claims it at document level and not through the backend.
            cross = {
                **form,
                "id": "fixture_ir_cross",
                "pos": {
                    "legs": [
                        {"t": "token", "v": "derivatives"},
                        {"t": "token", "v": "swaps"},
                    ],
                    "or_series": [],
                },
            }
            compiled_cross = tr.compile_index_backend(cross)
            self.assertEqual(tr.evaluate_index(idx, compiled_cross), set())
            self.assertEqual(
                idx.eval_query(EFTSQuery((EToken("derivatives"), EToken("swaps")))),
                {1},
            )

    def test_emitted_rule_scores_over_the_index(self) -> None:
        tr = PseudoSentenceTranslator()
        rule = tr.translate_to_rule(FY2_FORM)
        with tempfile.TemporaryDirectory() as td:
            idx = self._index(Path(td))
            # Only doc c carries its fiscal-year token within the
            # emitted window join of the anchor.
            self.assertEqual(idx.eval_rule(rule), {2})


if __name__ == "__main__":
    unittest.main()
