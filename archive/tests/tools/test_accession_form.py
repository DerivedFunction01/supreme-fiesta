"""Accession-form proofs on fictional fixtures: round-trip
and audit convictions.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.accession_form import audit, dashed, dashless, main

ROUTE_NO_NORM = (
    "import urllib.request\nurl = 'https://www.sec.gov/Archives/data/123/' + acc\n"
)
ROUTE_WITH_NORM = (
    "from tools.accession_form import dashed\n"
    "url = 'https://www.sec.gov/Archives/data/123/' + dashed(acc)\n"
)
NO_ROUTE = "print('no sec route here')\n"


DASHLESS = "123456789012345678"
DASHED = "1234567890" + "-12-" + "345678"


class NormalizerTest(unittest.TestCase):
    def test_dashed_form(self):
        self.assertEqual(dashed(DASHLESS), DASHED)

    def test_dashless_round_trip(self):
        self.assertEqual(dashless(DASHED), DASHLESS)
        self.assertEqual(dashed(dashless(DASHED)), DASHED)

    def test_too_many_digits_convicts(self):
        with self.assertRaises(ValueError):
            dashed("1" * 19)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.base = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def write(self, name, text):
        p = self.base / name
        p.write_text(text)
        return str(p)

    def test_route_without_normalizer_convicts(self):
        p = self.write("consumer_a.py", ROUTE_NO_NORM)
        self.assertIsNotNone(audit(p))

    def test_route_with_normalizer_passes(self):
        p = self.write("consumer_b.py", ROUTE_WITH_NORM)
        self.assertIsNone(audit(p))

    def test_no_route_passes(self):
        p = self.write("consumer_c.py", NO_ROUTE)
        self.assertIsNone(audit(p))

    def test_consumers_file_indirection(self):
        bad = self.write("consumer_a.py", ROUTE_NO_NORM)
        good = self.write("consumer_b.py", ROUTE_WITH_NORM)
        lst = self.base / "consumers.txt"
        lst.write_text(f"# fixture consumer list\n{good}\n\n")
        self.assertEqual(main(["audit", "--consumers-file", str(lst)]), 0)
        lst.write_text(f"{bad}\n{good}\n")
        self.assertEqual(main(["audit", "--consumers-file", str(lst)]), 2)


if __name__ == "__main__":
    unittest.main()
