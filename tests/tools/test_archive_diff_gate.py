"""Archive-diff gate proofs on fictional fixtures: each
failure class convicts, the clean legs pass, end to end.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.archive_diff_gate import evaluate, legs, main

CLEAN = {
    "registry_verify_rc": 0,
    "import_rc": 0,
    "registry_verify_tail": [],
    "import_tail": [],
}

REGISTRY_OK = (
    "import sys\nprint('verify ok')\nsys.exit(0 if sys.argv[1:] == ['verify'] else 2)\n"
)
REGISTRY_BAD = "import sys\nprint('verify broken')\nsys.exit(3)\n"


def stub_tree(root: Path, registry_src: str) -> Path:
    (root / "detection").mkdir(parents=True, exist_ok=True)
    (root / "detection" / "__init__.py").write_text("")
    (root / "detection" / "registry.py").write_text(registry_src)
    (root / "derivative_user").mkdir(parents=True, exist_ok=True)
    (root / "derivative_user" / "__init__.py").write_text("")
    return root


class EvaluateTest(unittest.TestCase):
    def test_clean_legs_pass(self):
        self.assertEqual(evaluate(dict(CLEAN), dict(CLEAN)), [])

    def test_archive_registry_failure_convicts(self):
        bad = dict(CLEAN, registry_verify_rc=2)
        problems = evaluate(bad, dict(CLEAN))
        self.assertEqual(len(problems), 1)
        self.assertIn("archive registry verify failed", problems[0])

    def test_archive_import_failure_convicts(self):
        bad = dict(CLEAN, import_rc=1)
        problems = evaluate(bad, dict(CLEAN))
        self.assertEqual(len(problems), 1)
        self.assertIn("archive import failed", problems[0])

    def test_working_registry_failure_convicts(self):
        bad = dict(CLEAN, registry_verify_rc=1)
        problems = evaluate(dict(CLEAN), bad)
        self.assertEqual(len(problems), 1)
        self.assertIn("live registry verify failed", problems[0])


class LegsTest(unittest.TestCase):
    def test_legs_on_stub_tree(self):
        with tempfile.TemporaryDirectory() as td:
            tree = stub_tree(Path(td), REGISTRY_OK)
            out = legs(str(tree), "detection.registry", "derivative_user")
            self.assertEqual(out["registry_verify_rc"], 0)
            self.assertEqual(out["import_rc"], 0)

    def test_legs_record_registry_failure(self):
        with tempfile.TemporaryDirectory() as td:
            tree = stub_tree(Path(td), REGISTRY_BAD)
            out = legs(str(tree), "detection.registry", "derivative_user")
            self.assertEqual(out["registry_verify_rc"], 3)


class EndToEndTest(unittest.TestCase):
    def test_gate_over_throwaway_repo(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo = base / "repo"
            (repo / "research").mkdir(parents=True)
            stub_tree(repo / "research", REGISTRY_OK)
            (repo / "derivative_user").mkdir(exist_ok=True)
            (repo / "derivative_user" / "__init__.py").write_text("")
            (repo / "pyproject.toml").write_text("[project]\nname='x'\n")
            env = dict(os.environ)
            for cmd in (
                ["git", "init", "-q"],
                ["git", "add", "-A"],
                [
                    "git",
                    "-c",
                    "user.name=T",
                    "-c",
                    "user.email=t@example.invalid",
                    "commit",
                    "-qm",
                    "fixture",
                ],
            ):
                subprocess.run(cmd, cwd=repo, env=env, check=True)
            home = stub_tree(base / "home", REGISTRY_OK)
            rc = main(
                [
                    "--repo",
                    str(repo),
                    "--ref",
                    "HEAD",
                    "--research-home",
                    str(home),
                    "--stage",
                    str(base / "stage"),
                ]
            )
            self.assertEqual(rc, 0)
            stub_tree(base / "home", REGISTRY_BAD)
            rc = main(
                [
                    "--repo",
                    str(repo),
                    "--ref",
                    "HEAD",
                    "--research-home",
                    str(home),
                    "--stage",
                    str(base / "stage"),
                ]
            )
            self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
