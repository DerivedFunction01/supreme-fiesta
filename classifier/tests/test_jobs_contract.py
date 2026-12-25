"""Fictional-fixture tests for classifier/jobs/: the §12 job
contract (snapshot-bound identity, the output manifest, the stale
checker), the runner against the local subprocess binding entire,
and the ledger's §11 job provenance block both ways."""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.jobs.contract import (
    check_stale,
    frame_hash,
    job_id_for,
    snapshot_block,
    validate_output_manifest,
)
from classifier.jobs.runner import (
    LocalSubprocessBackend,
    collect,
    poll,
    submit,
)
from classifier.rounds_ledger import validate_entry

SNAPSHOT = snapshot_block("fixtureparent0001", "fixture-set-v1", "index-builder/1")
DECLARATION = {
    "run_id": "author-chosen-name",
    "source": "the fictional fixture roster standing in this test",
    "selection": {"kind": "keys", "keys": ["1000001_1998"]},
    "counts": {"frame_filings": {"value": 1, "read": "the fixture roster"}},
    "form_set": "fixture-set-v1",
}

ENTRY_SCRIPT = (
    "import json\n"
    "open('frame.json', 'w').write(json.dumps({'run_id': 'fixture'}))\n"
    "decisions = [{'key': '1000001_1998', 'class': 'ir', 'state': 'ACTIVE_YE'}]\n"
    "open('result-0.json', 'w').write(json.dumps(decisions))\n"
    "open('build-ledger.json', 'w').write(json.dumps({'entries': []}))\n"
)
FIRE = {
    "entry": [sys.executable, "-c", ENTRY_SCRIPT],
    "outputs": ["result-0.json"],
    "bounds": {},
}


def test_identity_derives_from_snapshot_and_frame():
    job_id = job_id_for("probe", SNAPSHOT, DECLARATION)
    renamed = dict(DECLARATION, run_id="another-name")
    assert job_id_for("probe", SNAPSHOT, renamed) == job_id
    moved = snapshot_block("fixtureparent0002", "fixture-set-v1", "index-builder/1")
    assert job_id_for("probe", moved, DECLARATION) != job_id
    assert frame_hash(DECLARATION) != frame_hash(
        dict(DECLARATION, selection={"kind": "keys", "keys": ["1000002_2005"]})
    )


def test_local_binding_carries_a_probe_entire(tmp_path):
    runs_root = tmp_path / "runs"
    backend = LocalSubprocessBackend()
    job = submit("probe", SNAPSHOT, DECLARATION, FIRE, backend, runs_root=runs_root)
    again = submit("probe", SNAPSHOT, DECLARATION, FIRE, backend, runs_root=runs_root)
    assert again["standing"] and again["run_id"] == job["run_id"]
    state = None
    for _ in range(100):
        state = poll(job, backend, runs_root=runs_root)["state"]
        if state == "completed":
            break
        time.sleep(0.1)
    assert state == "completed"
    standing = {
        "standing_form_set_version": "fixture-set-v1",
        "active_tip": "fixtureparent0001",
        "declared_frame_hash": frame_hash(DECLARATION),
    }
    collected = collect(job, backend, runs_root=runs_root, standing=standing)
    assert collected["accounting"]["totals"] == {"result_files": 1, "decisions": 1}
    assert collected["stale_check"]["stale"] is False
    home = runs_root / job["job_id"]
    assert validate_output_manifest(home) == []
    (home / "result-0.json").write_text("[]", encoding="utf-8")
    assert any("result-0.json" in p for p in validate_output_manifest(home))


def test_stale_refusal_names_the_moved_field(tmp_path):
    manifest = {
        "snapshot": SNAPSHOT,
        "frame_hash": frame_hash(DECLARATION),
        "outputs": [],
    }
    verdict = check_stale(
        manifest,
        standing_form_set_version="fixture-set-v2",
        active_tip="fixtureparent0001",
        declared_frame_hash=frame_hash(DECLARATION),
    )
    assert verdict["stale"]
    assert verdict["mismatches"][0]["field"] == "form_set_version"
    assert verdict["disposition"]["kind"] == "stale_result_refused"


def test_job_block_validates_both_ways():
    entry = {
        "round_id": "fixture-round",
        "frame": {
            "run_id": "fixture-round",
            "source": "the fictional fixture roster standing in this test",
            "selection": "every fixture filing",
            "counts": {"filings": {"value": 5, "read": "the fixture roster"}},
            "form_set": "fixture-form-set",
        },
        "prices": {},
        "controls": {},
        "errors": {},
        "fold_ins": [],
        "dispositions": [],
    }
    assert validate_entry(entry) == []
    block = {
        "job_id": "probe-fixture",
        "run_id": "fixture-run-1",
        "parent_commit": "fixtureparent0001",
        "form_set_version": "fixture-set-v1",
        "submitted_at": "2026-01-01T00:00:00Z",
        "completed_at": None,
    }
    assert validate_entry(dict(entry, job=block)) == []
    bad = dict(block, run_id=7)
    assert any("job.run_id" in p for p in validate_entry(dict(entry, job=bad)))
