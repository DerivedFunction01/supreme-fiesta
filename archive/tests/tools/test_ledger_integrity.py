"""Ledger-integrity proofs on fictional fixtures: the clean
set passes, each conviction class fires on its mutation.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.ledger_integrity import run_checks

ORIG_ROW = {
    "id": "o-0001",
    "form": "fixture form",
    "anchor": "fixture-anchor",
    "lifecycle": "seed",
    "class": "ir",
    "faces": {"ALL": [1, 0]},
}
MOVE_ROW = {
    "batch_id": "batch-fict-1",
    "move_type": "EXPAND",
    "tp_delta_ALL": 1,
    "fp_delta_ALL": 0,
    "trailing_narrow": 0,
}
AUDIT_ENTRY = {
    "artifact": "fixture.json",
    "checked_at": "fixture-time",
    "verdict": "clean",
    "detail": "checked the fixture surface",
}
QUEUE_ROW = {
    "cik": "0000000001",
    "era_leg": "fas133",
    "status": "pending",
    "efts_evidence": "fixture hit",
}


def build_fixture(base: Path) -> dict:
    def dump(name, obj, lines=False):
        p = base / name
        if lines:
            p.write_text("".join(json.dumps(o) + "\n" for o in obj))
        else:
            p.write_text(json.dumps(obj))
        return str(p)

    orig = dump(
        "origination.jsonl", [ORIG_ROW, dict(ORIG_ROW, id="o-0002")], lines=True
    )
    moves = dump("moves.jsonl", [MOVE_ROW], lines=True)
    audit = dump("audit.json", [AUDIT_ENTRY])
    queue = dump("queue.jsonl", [QUEUE_ROW], lines=True)
    verdict_dir = base / "verdicts"
    verdict_dir.mkdir()
    (verdict_dir / "batch-fict-1-verdicts.json").write_text(
        json.dumps(
            {
                "batch_id": "batch-fict-1",
                "gate_basis": "priced on the fixture face",
                "verdicts": [
                    {
                        "candidate_id": "cand-1",
                        "anchor": "fixture-anchor",
                        "risk_class": "ir",
                    }
                ],
            }
        )
    )
    catalog = dump(
        "catalog.json",
        {
            "candidates": [
                {
                    "candidate_id": "cand-1",
                    "anchor": "fixture-anchor",
                    "risk_class": "ir",
                }
            ]
        },
    )
    recon = dump(
        "recon.json",
        {
            "exhaustion": {
                "basis": "the fixture exhaustion basis, stated at substantive length"
            }
        },
    )
    fire_dir = base / "fireable"
    fire_dir.mkdir()
    (fire_dir / "d1.json").write_text(json.dumps([{}, {}]))
    fn = dump("fn.json", {"doc_records": {"doc1": ["h::v_1"]}})
    comp = dump("comp.json", {"gated": ["doc1"]})
    return {
        "surfaces": {
            "origination": orig,
            "moves": moves,
            "audit": audit,
            "expansion_queue": queue,
        },
        "verdict_glob": str(verdict_dir / "*-verdicts.json"),
        "catalog": catalog,
        "recon": recon,
        "known_unfiled": [],
        "parity": {
            "fireable": {
                "dir": str(fire_dir),
                "layout": {"d1": None},
                "battery_records": 2,
            },
            "fn_features": fn,
            "composition": comp,
            "standing_folded": 1,
        },
    }


def rewrite(path, obj, lines=False):
    if lines:
        Path(path).write_text("".join(json.dumps(o) + "\n" for o in obj))
    else:
        Path(path).write_text(json.dumps(obj))


class LedgerIntegrityTest(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.base = Path(self._td.name)
        self.cfg = build_fixture(self.base)

    def tearDown(self):
        self._td.cleanup()

    def problems(self):
        _, problems = run_checks(self.cfg)
        return problems

    def test_clean_fixture_passes(self):
        self.assertEqual(self.problems(), [])

    def test_duplicate_origination_id_convicts(self):
        rewrite(self.cfg["surfaces"]["origination"], [ORIG_ROW, ORIG_ROW], lines=True)
        self.assertTrue(any("duplicate ids" in p for p in self.problems()))

    def test_sequence_break_convicts(self):
        rewrite(
            self.cfg["surfaces"]["origination"],
            [dict(ORIG_ROW, id="o-0007")],
            lines=True,
        )
        self.assertTrue(any("id sequence breaks" in p for p in self.problems()))

    def test_predecessor_copy_convicts(self):
        rewrite(self.cfg["surfaces"]["moves"], [MOVE_ROW, MOVE_ROW], lines=True)
        self.assertTrue(
            any("byte-identical to predecessor" in p for p in self.problems())
        )

    def test_bad_move_type_convicts(self):
        rewrite(
            self.cfg["surfaces"]["moves"],
            [dict(MOVE_ROW, move_type="WIDEN")],
            lines=True,
        )
        self.assertTrue(any("outside vocabulary" in p for p in self.problems()))

    def test_audit_predecessor_copy_convicts(self):
        rewrite(self.cfg["surfaces"]["audit"], [AUDIT_ENTRY, AUDIT_ENTRY])
        self.assertTrue(any("identical to predecessor" in p for p in self.problems()))

    def test_audit_empty_detail_convicts(self):
        rewrite(self.cfg["surfaces"]["audit"], [dict(AUDIT_ENTRY, detail=" ")])
        self.assertTrue(any("empty detail" in p for p in self.problems()))

    def test_queue_duplicate_key_convicts(self):
        rewrite(
            self.cfg["surfaces"]["expansion_queue"], [QUEUE_ROW, QUEUE_ROW], lines=True
        )
        self.assertTrue(any("duplicate (cik, era_leg)" in p for p in self.problems()))

    def test_verdict_empty_gate_basis_convicts(self):
        vf = Path(self.cfg["verdict_glob"].replace("*", "batch-fict-1"))
        data = json.loads(vf.read_text())
        data["gate_basis"] = ""
        vf.write_text(json.dumps(data))
        self.assertTrue(any("empty gate_basis" in p for p in self.problems()))

    def test_verdict_unknown_candidate_convicts(self):
        vf = Path(self.cfg["verdict_glob"].replace("*", "batch-fict-1"))
        data = json.loads(vf.read_text())
        data["verdicts"][0]["candidate_id"] = "cand-absent"
        vf.write_text(json.dumps(data))
        self.assertTrue(any("absent from catalog" in p for p in self.problems()))

    def test_continuity_gap_convicts(self):
        rewrite(
            self.cfg["surfaces"]["moves"],
            [MOVE_ROW, dict(MOVE_ROW, batch_id="batch-fict-orphan")],
            lines=True,
        )
        self.assertTrue(any("no verdict file" in p for p in self.problems()))

    def test_parity_mismatch_convicts(self):
        self.cfg["parity"]["fireable"]["battery_records"] = 5
        self.assertTrue(any("battery records recompute" in p for p in self.problems()))

    def test_gen2_venue_mismatch_convicts(self):
        s5 = self.base / "step5"
        s5.mkdir()
        classes = ("ir", "fx", "cp", "cr", "eq")
        probe = {
            "states": {c: "ACTIVE_YE" if c == "ir" else "INACTIVE" for c in classes},
            "fires": {
                c: {"POS": c == "ir", "DES": False, "ACT": False} for c in classes
            },
        }
        (s5 / "post.json").write_text(json.dumps({"probes": [probe]}))
        (s5 / "venue-post.json").write_text(json.dumps({"probes": []}))
        self.cfg["gen2"] = {"step_dir": str(s5), "expected_face": 1, "face_total": 15}
        self.assertTrue(any("venue-post probes differ" in p for p in self.problems()))


if __name__ == "__main__":
    unittest.main()
