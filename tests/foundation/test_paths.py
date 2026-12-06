from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from derivative_user.foundation.paths import RootPaths, find_root


class PathsTest(unittest.TestCase):
    def test_find_root_by_pyproject_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "pyproject.toml").write_text("", encoding="utf-8")
            nested = base / "pkg" / "sub"
            nested.mkdir(parents=True)
            self.assertEqual(find_root(nested), base)

    def test_derived_paths(self) -> None:
        paths = RootPaths(root=Path("/tree"))
        self.assertEqual(paths.llm_db, Path("/tree/var/llm/llm.db"))
        self.assertEqual(paths.fixtures_pin, Path("/tree/var/fixtures.pin"))
        self.assertEqual(
            paths.snapshots_root("bodies"), Path("/tree/var/stores/bodies")
        )

    def test_bootstrap_root_agrees(self) -> None:
        from derivative_user.foundation.bootstrap import package_root

        self.assertEqual(package_root(), find_root())


if __name__ == "__main__":
    unittest.main()
