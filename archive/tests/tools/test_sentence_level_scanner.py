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


_TRANSLATOR_MODULE = '''\
"""The presentation contract for sentence forms, fictional."""

_SCOPE_WINDOWS: dict[str, int | None] = {
    "sent_fy2": 2,
    "sent_fy5": 5,
    "sent_pos": None,
}

_REFUSAL = (
    "sent_neg sentence-exhaustion guard: the doc dies only if "
    "every anchor sentence is also a sent_neg-bearing sentence."
)


class PseudoSentenceTranslator:
    """The sole contract for sentence forms."""

    def _prepare(self, rule):
        if rule.get("sent_neg"):
            raise ValueError(_REFUSAL)
        scope = rule["scope"]
        if scope not in _SCOPE_WINDOWS:
            raise ValueError(scope)
        return _SCOPE_WINDOWS[scope], rule["pos"]["legs"]

    def translate(self, rule):
        window, legs = self._prepare(rule)
        return {"window": window, "legs": legs}

    def translate_to_rule(self, rule):
        return self.translate(rule)

    def compile_index_backend(self, rule):
        window, legs = self._prepare(rule)
        return ("index", window, legs)

    def evaluate_index(self, index, form):
        return set()
'''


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

    def test_compiler_sentence_slotref_convicts(self):
        root = _tree(
            {
                "production/compiler.py": (
                    'root = Within(joined, SlotRef("sentences"))\n'
                )
            }
        )
        self.assertIn("sentence-level/sentence-scope", _rules(root))

    def test_compiler_sentence_level_slot_convicts(self):
        root = _tree(
            {
                "production/compiler.py": (
                    'S = SlotSet("sentences", SetKind.SPANS, Level.SENTENCE)\n'
                )
            }
        )
        self.assertIn("sentence-level/sentence-slot", _rules(root))

    def test_compiler_sentence_boundary_convicts(self):
        root = _tree(
            {
                "production/compiler.py": (
                    'class SpanIR:\n    boundary: str = "sentence"\n'
                )
            }
        )
        self.assertIn("sentence-level/sentence-boundary", _rules(root))

    def test_compiler_sentence_machinery_convicts(self):
        root = _tree(
            {
                "production/compiler.py": (
                    "def split_sentences(text):\n    return text.split('. ')\n"
                )
            }
        )
        self.assertIn("sentence-level/sentence-machinery", _rules(root))

    def test_battery_sentence_path_kind_convicts(self):
        root = _tree(
            {
                "production/scorer.py": "def eval_rule(rule):\n    return set()\n",
                "tools/battery_gate.py": (
                    'KINDS = ("sentence-path", "proximal-pair")\n'
                ),
            }
        )
        self.assertIn("sentence-level/sentence-kind", _rules(root))

    def test_override_registry_in_production_convicts(self):
        root = _tree(
            {"production/rules/core.py": ('SOME_EXCEPTIONS = {"rule_x": "reason"}\n')}
        )
        self.assertIn("registry-override/override-registry", _rules(root))

    def test_override_registry_in_audits_convicts(self):
        root = _tree(
            {
                "production/scorer.py": "def eval_rule(rule):\n    return set()\n",
                "tools/scanners/audits/audit_fixture.py": (
                    "LEGACY_ALLOWLIST = frozenset({'rule_x'})\n"
                ),
            }
        )
        self.assertIn("registry-override/override-registry", _rules(root))

    def test_tolerance_read_convicts(self):
        root = _tree(
            {
                "tools/scanners/audits/audit_fixture.py": (
                    "def rule_violations(rule, *, long_exc=None):\n"
                    '    exc = getattr(mod, "LONG_PHRASE_EXCEPTIONS", None)\n'
                    "    return []\n"
                ),
            }
        )
        rules = _rules(root)
        self.assertIn("registry-override/tolerance-read", rules)

    def test_presence_table_in_production_convicts(self):
        root = _tree(
            {"production/rules/core.py": ('ADMITTED = {"fx_v1_alpha": "approved"}\n')}
        )
        self.assertIn("registry-override/presence-table", _rules(root))

    def test_presence_set_in_audits_convicts(self):
        root = _tree(
            {
                "production/scorer.py": "def eval_rule(rule):\n    return set()\n",
                "tools/scanners/audits/audit_fixture.py": (
                    'SKIP_IDS = frozenset({"fx_v1_alpha"})\n'
                ),
            }
        )
        self.assertIn("registry-override/presence-table", _rules(root))

    def test_pricing_record_registry_passes(self):
        root = _tree(
            {
                "production/pricing_registry.py": (
                    "ENTRIES = (\n"
                    "    PricingEntry(\n"
                    '        rule_id="fx_v1_alpha",\n'
                    '        frame="fictional frame: 40-doc drawn sample",\n'
                    '        leakage="0 extra claims over 40 docs (bound: 0)",\n'
                    '        pricing_artifact="pricing/fx_v1_alpha.json",\n'
                    "    ),\n"
                    ")\n\n\n"
                    "def entry_problems(entry):\n"
                    "    if not entry.frame or not entry.leakage:\n"
                    '        return ("pricing content missing",)\n'
                    "    return ()\n"
                ),
                "tools/scanners/audits/audit_fixture.py": (
                    "def rule_violations(rule):\n"
                    "    entry = entry_for(rule.rule_id)\n"
                    "    if entry is None or entry_problems(entry):\n"
                    '        return [("UNPINNED_FY", "unpriced")]\n'
                    "    return []\n"
                ),
            }
        )
        self.assertEqual(sentence_level.scan(root), [])

    def test_translator_input_reads_pass(self):
        root = _tree({"production/translator.py": _TRANSLATOR_MODULE})
        self.assertEqual(sentence_level.scan(root), [])

    def test_like_named_module_without_contract_convicts(self):
        root = _tree(
            {
                "production/translator.py": (
                    '"""A like-named module, fictional."""\n\n'
                    '_WINDOWS = {"sent_pos": None}\n\n\n'
                    "class PseudoSentenceTranslator:\n"
                    "    def translate(self, rule):\n"
                    '        if rule.get("sent_neg"):\n'
                    '            raise ValueError("refused")\n'
                    '        return _WINDOWS[rule["scope"]]\n'
                )
            }
        )
        rules = _rules(root)
        self.assertIn("sentence-level/sentence-scope", rules)
        self.assertIn("sentence-level/sentence-guard", rules)

    def test_differently_named_class_with_paths_convicts(self):
        module = _TRANSLATOR_MODULE.replace(
            "class PseudoSentenceTranslator:", "class SentenceFormWrapper:"
        )
        root = _tree({"production/translator.py": module})
        rules = _rules(root)
        self.assertIn("sentence-level/sentence-scope", rules)
        self.assertIn("sentence-level/sentence-guard", rules)

    def test_translator_evaluation_outside_paths_convicts(self):
        module = _TRANSLATOR_MODULE + (
            "    def _evaluate_extra(self, rule):\n"
            '        return rule.get("sent_neg") and rule["scope"] == "sent_pos"\n'
        )
        lines = module.splitlines()
        lineno = (
            next(
                i for i, line in enumerate(lines, start=1) if "_evaluate_extra" in line
            )
            + 1
        )
        root = _tree({"production/translator.py": module})
        self.assertEqual(
            sentence_level.scan(root),
            [
                ("production/translator.py", lineno, "sentence-level/sentence-scope"),
                ("production/translator.py", lineno, "sentence-level/sentence-guard"),
            ],
        )

    def test_translator_module_other_classes_still_convict(self):
        module = _TRANSLATOR_MODULE + '\nSENT_ENDS_PATH = "fictional-cache.pkl"\n'
        lines = module.splitlines()
        lineno = next(
            i for i, line in enumerate(lines, start=1) if "SENT_ENDS_PATH" in line
        )
        root = _tree({"production/translator.py": module})
        self.assertEqual(
            sentence_level.scan(root),
            [
                (
                    "production/translator.py",
                    lineno,
                    "sentence-level/sentence-ends-consumer",
                )
            ],
        )

    def test_resolved_compiler_tree_passes(self):
        root = _tree(
            {
                "production/compiler.py": (
                    "def local_near_fence(left, right, width):\n"
                    "    return NearJoin(left, right, width)\n\n\n"
                    'root = Within(joined, SlotRef("para_yr"))\n'
                    "class SpanIR:\n"
                    '    boundary: str = "paragraph"\n'
                ),
                "tools/scanners/audits/audit_fixture.py": (
                    "def mh1_exception(key):\n    return None\n"
                ),
                "tools/battery_gate.py": 'KINDS = ("proximal-pair",)\n',
            }
        )
        self.assertEqual(sentence_level.scan(root), [])


if __name__ == "__main__":
    unittest.main()
