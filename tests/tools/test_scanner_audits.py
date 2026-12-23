"""Fictional-fixture self-tests for the bundle-born audit/gate
family: clean imports, the gate's helpers on a fictional pass,
the violations audit's counts, the no-hardcoding sweep."""

from __future__ import annotations

import importlib
import io
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDITS = ROOT / "tools" / "scanners" / "audits"

IMPORTABLE = [
    "audit_bundle_completeness",
    "audit_chainspec_efts_parity",
    "audit_delta_gaps",
    "audit_domain_semantics",
    "audit_efts_compliance",
    "audit_extended_hygiene",
    "audit_m3_and_exhaustion",
    "audit_non_pr_fitness",
    "audit_oos_leakage",
    "audit_plan_checklist",
    "audit_python_regex_vs_efts",
    "audit_upstream_sync",
    "audit_gate_violations",
    "check_min_effort_gate",
]


class TestAuditModulesImport(unittest.TestCase):
    def test_modules_import_clean(self):
        for name in IMPORTABLE:
            with self.subTest(module=name):
                importlib.import_module(f"tools.scanners.audits.{name}")


class TestMinEffortGateFixtures(unittest.TestCase):
    def test_fictional_pass_paths_and_floor(self):
        gate = importlib.import_module("tools.scanners.audits.check_min_effort_gate")
        state_path, log_dir = gate.pass_paths("v9.9")
        self.assertEqual(state_path.name, "v99_effort_gate_state.json")
        self.assertEqual(log_dir.name, "v99_logs")
        self.assertEqual(gate.default_min_seconds("v9.9"), 5400.0)
        self.assertEqual(gate.default_min_seconds("v2.6"), 10800.0)

    def test_no_builtin_pass_catalogue(self):
        gate = importlib.import_module("tools.scanners.audits.check_min_effort_gate")
        self.assertFalse(hasattr(gate, "REQUIRED" + "_BY_PASS"))
        self.assertEqual(gate.load_catalogue(None), {})

    def test_catalogue_drives_verify(self):
        import json
        import tempfile
        import time
        from types import SimpleNamespace

        gate = importlib.import_module("tools.scanners.audits.check_min_effort_gate")
        catalogue = {
            "required_by_pass": {"v9.9": ["research/fictional_missing_artifact.json"]},
            "source_guards": [{"path": "production/fictional_missing.py"}],
        }
        with tempfile.TemporaryDirectory() as td:
            cat_path = Path(td) / "catalogue.json"
            cat_path.write_text(json.dumps(catalogue))
            loaded = gate.load_catalogue(str(cat_path))
            self.assertEqual(loaded, catalogue)
            state_path = Path(td) / "state.json"
            state_path.write_text(json.dumps({"start_epoch": time.time()}))
            args = SimpleNamespace(pass_id="v9.9")
            buf = io.StringIO()
            with redirect_stdout(buf), self.assertRaises(SystemExit):
                gate.cmd_verify(args, state_path, 0.0, loaded)
            out = buf.getvalue()
            self.assertIn(
                "Missing required artifact: research/fictional_missing_artifact.json",
                out,
            )
            self.assertIn(
                "Missing source-guard file: production/fictional_missing.py", out
            )


class TestDeltaGapsRetired(unittest.TestCase):
    def test_entry_point_reports_retirement(self):
        mod = importlib.import_module("tools.scanners.audits.audit_delta_gaps")
        self.assertEqual(mod.main(), 2)
        self.assertIn("retired", mod.RETIRED_REASON)
        self.assertEqual(len(mod.PLAN_1645_FEATURES), 40)


class TestGateViolationsAudit(unittest.TestCase):
    def test_conviction_counts_run(self):
        gate = importlib.import_module("tools.scanners.audits.audit_gate_violations")
        buf = io.StringIO()
        with redirect_stdout(buf):
            gate.main()
        out = buf.getvalue()
        self.assertIn("Total ChainSpec NearLeg > 8:", out)
        self.assertIn("Total efts_pure_rules ENear > 8:", out)


class TestNoForkWorkspaceHardcoding(unittest.TestCase):
    # Literals are assembled from pieces so this test does not itself
    # carry the strings it convicts.
    FORBIDDEN = [
        re.compile(r"/working_dir/"),
        re.compile(r"FIESTA_"),
        re.compile(r"\.gemini"),
        re.compile(r"/home/[a-z]"),
        re.compile(r"/Users/"),
        # Workspace cache-file names (their cohort's caches as constants).
        re.compile("hitcache_" + "hf_full"),
        re.compile("_" + "100" + "77"),
        re.compile("n" + "6050"),
        re.compile("corpus_" + "3182"),
        # Their cohort's size as a hardcoded validity constant.
        re.compile(r"\b" + "100" + "45" + r"\b"),
        # The fork's pass-catalogue artifact names as constants.
        re.compile("research/v2" + "5_"),
        re.compile("research/v2" + "6_"),
        # Imports of modules that exist only in their workspace.
        re.compile(
            r"(?:from|import)\s+(?:production\.)?(?:feature_"
            + "matrix|train_era"
            + "_models|tracks"
            + r"1_5_unified_pass)"
        ),
    ]

    def test_delta_carries_no_workspace_hardcoding(self):
        homes = [ROOT / "production", AUDITS, ROOT / "tests" / "production"]
        offenders = []
        for home in homes:
            for path in home.rglob("*.py"):
                text = path.read_text(encoding="utf-8")
                for pattern in self.FORBIDDEN:
                    if pattern.search(text):
                        offenders.append(f"{path.relative_to(ROOT)}: {pattern.pattern}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
