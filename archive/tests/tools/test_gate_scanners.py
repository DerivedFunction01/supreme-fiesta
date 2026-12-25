"""Gate scanner proofs on constructed specimens, in unittest form.
Each scanner is proven on a tree that trips it and on shapes it must
allow: sanctioned CSV surfaces, the stores seam, a two-commit history.
"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.scanners.mechanics import csv_loader, whole_store_read
from tools.scanners.structure import in_place_binary, one_home


def _tree(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


# Specimen call shapes are assembled from fragments so this file
# does not itself carry the shapes the scanners hunt.
_READ_CSV = "read" + "_csv"
_READ_TABLE = "read" + "_table"


class CsvLoaderScannerTest(unittest.TestCase):
    def test_flags_csv_reads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "lane.py": "import pandas as pd\n"
                    f"df = pd.{_READ_CSV}('panel.csv')\n",
                    "ok.py": "from tools.convert_oracle import load_table\n",
                },
            )
            hits = csv_loader.scan(root)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0], "lane.py")

    def test_sanctioned_tool_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "tools/convert_oracle.py": f"raw = pacsv.{_READ_CSV}(path)\n",
                },
            )
            self.assertEqual(csv_loader.scan(root), [])

    def test_classifier_interchange_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "derivative_user/engine/families/classifier.py": "import csv\n"
                    f"rows = csv.{'Dict' + 'Reader'}(fh)\n",
                },
            )
            self.assertEqual(csv_loader.scan(root), [])

    def test_irscore_input_face_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "derivative_user/engine/irscore.py": "import csv\n"
                    f"rows = csv.{'Dict' + 'Reader'}(fh)\n",
                },
            )
            self.assertEqual(csv_loader.scan(root), [])


class WholeStoreReadScannerTest(unittest.TestCase):
    def test_flags_consumer_whole_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "lane.py": f"table = pq.{_READ_TABLE}('store.parquet')\n",
                    "derivative_user/infra/stores/catalog.py": (
                        f"rows = pq.{_READ_TABLE}(path)\n"
                    ),
                },
            )
            hits = whole_store_read.scan(root)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0], "lane.py")


class OneHomeScannerTest(unittest.TestCase):
    def test_flags_private_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(
                Path(tmp),
                {
                    "derivative_user/engine/families/spans.py": (
                        "def build_spans(body, *, anchor):\n    return []\n"
                    ),
                    "lane.py": "def build_spans(body, *, anchor):\n    return []\n",
                },
            )
            hits = one_home.scan(root)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0], "lane.py")


class InPlaceBinaryScannerTest(unittest.TestCase):
    def _git(self, root: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def test_flags_binary_committed_twice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._git(root, "init", "-q")
            self._git(root, "config", "user.email", "builder@localhost")
            self._git(root, "config", "user.name", "builder")
            blob = root / "panel.parquet"
            blob.write_bytes(b"PAR1-first")
            self._git(root, "add", "panel.parquet")
            self._git(root, "commit", "-qm", "one")
            blob.write_bytes(b"PAR1-second-version")
            self._git(root, "add", "panel.parquet")
            self._git(root, "commit", "-qm", "two")
            hits = in_place_binary.scan(root)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0], "panel.parquet")

    def test_no_history_no_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "panel.parquet").write_bytes(b"PAR1")
            self.assertEqual(in_place_binary.scan(root), [])


if __name__ == "__main__":
    unittest.main()
