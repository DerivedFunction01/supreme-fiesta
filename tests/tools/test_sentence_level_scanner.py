"""Fictional-fixture tests for the sentence-level enforcement scanner.

Every conviction class fires on its fixture; the clean doc-level
tree passes. Fixtures are synthetic module text, never repo code.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.scanners.mechanics import sentence_level


def _tree(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="sent_level_fixture_"))
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def _rules(root: Path) -> set[str]:
    return {rule for _rel, _line, rule in sentence_level.scan(root)}


class TestSentenceLevelScanner(unittest.TestCase):
    def test_clean_doc_level_tree_passes(self):
        root = _tree(
            {
                "production/scorer.py": (
                    "class EFTSRule:\n"
                    "    neg: tuple = ()\n\n\n"
                    "def eval_rule(rule, candidate_docs=None):\n"
                    "    return {d for d in candidate_docs if rule.neg}\n"
                ),
                "production/rules/core.py": (
                    "RULES = [EFTSRule(rule_id='fx_v1_doc_form', neg=SHARED_NEG_01)]\n"
                ),
            }
        )
        self.assertEqual(sentence_level.scan(root), [])

    def test_sentence_scoped_rule_convicts(self):
        root = _tree(
            {
                "production/rules/core.py": (
                    "RULES = [EFTSRule(rule_id='x', scope=\"sent_fy2\")]\n"
                )
            }
        )
        self.assertIn("sentence-level/sentence-scope", _rules(root))

    def test_scope_dispatch_convicts(self):
        root = _tree(
            {
                "production/scorer.py": (
                    "def eval_rule(rule):\n"
                    '    if rule.scope == "doc":\n'
                    "        return set()\n"
                )
            }
        )
        self.assertIn("sentence-level/scope-dispatch", _rules(root))

    def test_sentence_ends_consumer_convicts(self):
        root = _tree(
            {
                "production/scorer.py": (
                    "SENT_ENDS_PKL = Path('cache/sent_ends.pkl')\n"
                    "class Idx:\n"
                    "    def __init__(self):\n"
                    "        self.sent_ends = None\n"
                )
            }
        )
        self.assertIn("sentence-level/sentence-ends-consumer", _rules(root))

    def test_sentence_guard_convicts(self):
        root = _tree(
            {
                "production/rules/core.py": (
                    "RULES = [EFTSRule(rule_id='x', sent_neg=(q,))]\n"
                )
            }
        )
        self.assertIn("sentence-level/sentence-guard", _rules(root))

    def test_sentence_dispatch_convicts(self):
        root = _tree(
            {
                "production/scorer.py": (
                    "def eval_query_sents(self, q, d):\n"
                    "    return self._phrase_sents(q, d)\n"
                )
            }
        )
        self.assertIn("sentence-level/sentence-dispatch", _rules(root))

    def test_sentence_toggle_convicts(self):
        root = _tree(
            {
                "production/scorer.py": (
                    'import os\nP = os.environ.get("DERIVATIVE_USER_SENT_ENDS_PKL")\n'
                )
            }
        )
        self.assertIn("sentence-level/sentence-toggle", _rules(root))

    def test_outside_production_tree_not_scanned(self):
        root = _tree(
            {
                "production/scorer.py": "def eval_rule(rule):\n    return set()\n",
                "tools/notes.py": 'X = "sent_fy2 sent_ends sent_neg"\n',
            }
        )
        self.assertEqual(sentence_level.scan(root), [])


if __name__ == "__main__":
    unittest.main()
