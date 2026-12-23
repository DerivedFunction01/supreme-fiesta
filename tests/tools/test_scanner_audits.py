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

# audit_delta_gaps is the named exception: its imports name
# modules the bundle itself does not carry (see the packet).
IMPORTABLE = [
    "audit_bundle_completeness",
    "audit_chainspec_efts_parity",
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
    FORBIDDEN = [
        re.compile(r"/working_dir/"),
        re.compile(r"FIESTA_"),
        re.compile(r"\.gemini"),
        re.compile(r"/home/[a-z]"),
        re.compile(r"/Users/"),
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
