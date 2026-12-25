"""The async probe job contract: identity, output manifest, and
the stale-result checker (SCHEMA.md §12).

A probe — an index build over a frame plus core pricing over a
form set, fired against an execution backend — is identified by
what it runs, never by an author-chosen name: its job identity derives from a
snapshot block {parent_commit, form_set_version, builder_version}
and the hash of its frame declaration. The same inputs resolve
to the same job, so a re-submission returns the standing job
instead of firing a duplicate; different inputs never collide
into one run home, so two probes over different form sets can no
longer stand indistinguishable under one run id.

The output manifest binds a run's semantic outputs — the shard
result files of §7 and the run's price accounting — by digest to
the snapshot and frame that produced them, so a stale or
mismatched result file is distinguishable from a fresh one on
the classifier's own evidence at any later read. Index records
carry no entry: they are already content-addressed (§2).

The stale checker stands at the fold: before a result folds into
a round, its manifest's snapshot is compared against the standing
compiled form-set version, the active tip, and the frame the
round declares; a mismatch refuses the fold by name and the
refusal is recorded in the round's dispositions (§11) — never a
silent drop, never an overwrite of the newer set's numbers.

These helpers are pure: they compute over their arguments and
read or write only the run home they are handed. No bound stands
here as a literal — shard counts, timeouts, and cadences are
declarations in the job manifest at fire time (RULES rule 3).

The contract is backend-neutral. Execution stands behind the
ExecutionBackend interface below: submit, poll, and collect as
obligations any backend can satisfy — a run-record face with
evidence stamps and a terminal record on every exit path, a
bounded poll, a verified landing of the declared outputs. The
contract names no backend's commands, components, or setup; a
binding of the interface is a local act, recorded where it
stands, and is never a contract requirement.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

RUNS_HOME = Path(__file__).resolve().parent.parent / "runs"

JOB_RECORD_NAME = "job.json"
OUTPUT_MANIFEST_NAME = "output-manifest.json"

SNAPSHOT_KEYS = ("parent_commit", "form_set_version", "builder_version")


def canonical_json(value: object) -> str:
    """The canonical serialization every digest in this module is
    taken over: sorted keys, no incidental whitespace."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def snapshot_block(
    parent_commit: str, form_set_version: str, builder_version: str
) -> dict:
    """The snapshot a probe executes against: the code commit, the
    compiled form set's own version (classifier/formset.py), and
    the index builder's version (classifier/index_builder.py's
    BUILDER_VERSION)."""
    return {
        "parent_commit": parent_commit,
        "form_set_version": form_set_version,
        "builder_version": builder_version,
    }


def snapshot_digest(snapshot: dict) -> str:
    """SHA-256 over the snapshot block's canonical form."""
    return _sha256_text(canonical_json(snapshot))


def frame_hash(declaration: dict) -> str:
    """SHA-256 over the frame declaration's canonical form (§8).

    The declaration's run_id is excluded: it is an author-chosen
    name, and identity derives from the frame's content — its
    source, selection, counts as read, and form set — never from
    the name it was filed under."""
    content = {k: v for k, v in declaration.items() if k != "run_id"}
    return _sha256_text(canonical_json(content))


def job_id_for(kind: str, snapshot: dict, declaration: dict) -> str:
    """The deterministic job id for a probe: the job kind and a
    digest over the snapshot digest and the frame hash. The same
    (kind, snapshot, frame) always composes the same id; any
    difference in the snapshot or the frame composes another."""
    if not isinstance(kind, str) or not kind:
        raise ValueError("job kind must be a non-empty string")
    digest = _sha256_text(snapshot_digest(snapshot) + frame_hash(declaration))
    return f"{kind}-{digest[:16]}"


def job_home(runs_root: Path, job_id: str) -> Path:
    return Path(runs_root) / job_id


def read_job_record(run_home: Path) -> dict | None:
    """The job record standing in a run home, or None when no job
    stands there."""
    path = Path(run_home) / JOB_RECORD_NAME
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_job(
    kind: str,
    snapshot: dict,
    declaration: dict,
    runs_root: Path = RUNS_HOME,
) -> dict:
    """Resolve a probe submission to its job. When a job record
    already stands in the resolved run home, the standing job is
    returned (marked standing) instead of a duplicate being
    formed; otherwise a fresh job record is returned, unwritten —
    the runner writes it at submit. Resolution is the only read
    this function makes."""
    job_id = job_id_for(kind, snapshot, declaration)
    home = job_home(runs_root, job_id)
    standing = read_job_record(home)
    if standing is not None:
        return dict(standing, standing=True)
    return {
        "job_id": job_id,
        "kind": kind,
        "snapshot": snapshot,
        "frame_hash": frame_hash(declaration),
        "run_id": None,
        "state": "formed",
        "submitted_at": None,
        "completed_at": None,
        "standing": False,
    }


def output_entry(path: Path) -> dict:
    """One output's manifest entry: its name, its byte count, and
    its SHA-256, read from the file as it stands."""
    data = Path(path).read_bytes()
    return {
        "name": Path(path).name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def build_output_manifest(
    snapshot: dict, frame_digest: str, entries: list[dict]
) -> dict:
    """The output manifest's form (§12): the snapshot block and
    the frame hash over the file, and per output its name, bytes,
    and SHA-256."""
    return {
        "snapshot": snapshot,
        "frame_hash": frame_digest,
        "outputs": sorted(entries, key=lambda e: e["name"]),
    }


def write_output_manifest(
    run_home: Path, snapshot: dict, frame_digest: str, output_names: list[str]
) -> dict:
    """Write the output manifest over the named outputs standing
    in a run home, and return it. An output that does not stand
    raises by name — a manifest is never written over an absence."""
    home = Path(run_home)
    entries = []
    for name in output_names:
        path = home / name
        if not path.is_file():
            raise ValueError(f"declared output does not stand in the run home: {name}")
        entries.append(output_entry(path))
    manifest = build_output_manifest(snapshot, frame_digest, entries)
    (home / OUTPUT_MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def validate_output_manifest(run_home: Path) -> list[str]:
    """Validate a run home's output manifest against the files as
    they stand: the manifest stands and is in form; every listed
    output stands with its bytes and digest matching; and every
    shard result file standing in the home is listed — an
    unlisted result file is a problem by name, so a stale file
    cannot stand beside the manifest unnoticed. Returns the
    problems by name, empty when the manifest verifies."""
    home = Path(run_home)
    path = home / OUTPUT_MANIFEST_NAME
    if not path.is_file():
        return [f"missing output manifest: {OUTPUT_MANIFEST_NAME}"]
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"output manifest is not valid JSON ({exc})"]
    if not isinstance(manifest, dict):
        return ["output manifest is not a JSON object"]
    problems: list[str] = []
    snapshot = manifest.get("snapshot")
    if not isinstance(snapshot, dict):
        problems.append("output manifest snapshot must be a JSON object")
    else:
        for key in SNAPSHOT_KEYS:
            if not (isinstance(snapshot.get(key), str) and snapshot[key]):
                problems.append(f"output manifest snapshot missing key: {key}")
    if not (isinstance(manifest.get("frame_hash"), str) and manifest["frame_hash"]):
        problems.append("output manifest frame_hash must be a non-empty string")
    outputs = manifest.get("outputs")
    if not isinstance(outputs, list):
        problems.append("output manifest outputs must be a list")
        return problems
    listed: set[str] = set()
    for entry in outputs:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            problems.append("output manifest entry carries no name")
            continue
        name = entry["name"]
        listed.add(name)
        target = home / name
        if not target.is_file():
            problems.append(f"manifest output does not stand in the run home: {name}")
            continue
        actual = output_entry(target)
        if entry.get("bytes") != actual["bytes"]:
            problems.append(
                f"output {name} stands at {actual['bytes']} bytes, "
                f"not the {entry.get('bytes')} the manifest states"
            )
        if entry.get("sha256") != actual["sha256"]:
            problems.append(f"output {name} digest does not match the manifest")
    for result in sorted(home.glob("result-*.json")):
        if result.name not in listed:
            problems.append(
                f"result file stands in the run home unlisted by the manifest: "
                f"{result.name}"
            )
    return problems


class ExecutionBackend:
    """The execution backend interface: the obligations a backend
    satisfies to carry a probe under this contract. A binding is
    any class implementing these three acts in its own machinery;
    the contract's runner (classifier/jobs/runner.py) is written
    against this interface only.

    - submit(manifest, run_home) -> run_id: fire the job the
      manifest declares, non-blocking, and return the backend's
      run identity at once. The run executes the manifest's entry
      against the manifest's snapshot, writes the declared outputs,
      keeps a run record carrying evidence stamps (a heartbeat and
      a monotonic progress face), and writes a terminal record on
      every exit path — completion, cap, or failure.
    - poll(run_id, run_home) -> record: one bounded read of the run record,
      returned in the contract's record form: {state,
      last_evidence_at, progress_units} — the backend's own state
      vocabulary translated at the binding, the evidence stamp and
      progress counter carried as they stand. No sleeping loop.
    - collect(run_id, run_home) -> None: land the run's declared
      outputs in the run home, verified by the backend's own
      integrity form where it has one. After collect, the outputs
      stand in the run home for the contract's own verification
      (the output manifest) to read.
    """

    def submit(self, manifest: dict, run_home: Path) -> str:
        raise NotImplementedError

    def poll(self, run_id: str, run_home: Path) -> dict:
        raise NotImplementedError

    def collect(self, run_id: str, run_home: Path) -> None:
        raise NotImplementedError


def check_stale(
    manifest: dict,
    *,
    standing_form_set_version: str,
    active_tip: str,
    declared_frame_hash: str,
) -> dict:
    """The stale check at the fold. The result manifest's snapshot
    is compared against the standing compiled form-set version,
    the active tip, and the frame hash the round declares. Returns
    {stale, mismatches, disposition}: on any mismatch the result
    is stale, each mismatched field is named with the value the
    job ran against and the value standing, and the disposition is
    the record the round carries into its §11 dispositions —
    the result stands as evidence and does not fold."""
    snapshot = manifest.get("snapshot") if isinstance(manifest, dict) else None
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    comparisons = (
        ("form_set_version", snapshot.get("form_set_version"), standing_form_set_version),
        ("parent_commit", snapshot.get("parent_commit"), active_tip),
        ("frame_hash", manifest.get("frame_hash") if isinstance(manifest, dict) else None, declared_frame_hash),
    )
    mismatches = [
        {"field": field, "job_value": job_value, "standing_value": standing_value}
        for field, job_value, standing_value in comparisons
        if job_value != standing_value
    ]
    if not mismatches:
        return {"stale": False, "mismatches": [], "disposition": None}
    return {
        "stale": True,
        "mismatches": mismatches,
        "disposition": {
            "kind": "stale_result_refused",
            "snapshot": snapshot,
            "frame_hash": manifest.get("frame_hash"),
            "mismatches": mismatches,
            "act": "the result stands as evidence; it does not fold",
        },
    }
