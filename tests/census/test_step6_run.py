"""Step 6 runner form: derive verifies bodies, shards promote
on completion, checkpoint units advance, resume stands."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


step6_run = _load("step6_run", "census/step6/step6_run.py")

FAKE_ENGINE = """
import argparse, json
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("--compiled"); p.add_argument("--knowns")
p.add_argument("--packets"); p.add_argument("--workdir")
p.add_argument("--shard-k"); p.add_argument("--shard-n")
p.add_argument("--progress")
a = p.parse_args()
k = a.shard_k
path = Path(a.workdir) / f"step6-verdicts-s{k}.jsonl"
done = set()
if path.exists():
    done = {json.loads(l)["batch"] for l in path.read_text().splitlines() if l.strip()}
docs = sorted(d.name for d in Path(a.packets).iterdir())
batches = [docs[i:i + 2] for i in range(0, len(docs), 2)]
mine = [i for i in range(len(batches)) if i % 6 == int(k)]
priced = sum(len(batches[i]) for i in done if i in mine)
with open(path, "a") as sink:
    for i in mine:
        if i in done:
            continue
        sink.write(json.dumps({"batch": i, "docs": batches[i]}) + "\\n")
        sink.flush()
        priced += len(batches[i])
        Path(a.progress).write_text(json.dumps(
            {"shard": [int(k), 6], "docs_priced": priced}))
print("fake engine ok")
"""


def _fixture(tmp_path: Path) -> tuple[Path, list[str]]:
    docs = [f"{1000 + i}_{2020 + i}" for i in range(4)]
    manifest_docs = {}
    lines = []
    for doc in docs:
        body = f"body of {doc}"
        manifest_docs[doc] = hashlib.sha256(body.encode()).hexdigest()
        lines.append(json.dumps({"doc_id": doc, "body": body}))
    bodies = tmp_path / "bodies.jsonl.gz"
    with gzip.open(bodies, "wt") as sink:
        sink.write("\n".join(lines) + "\n")
    residue = tmp_path / "residue.jsonl.gz"
    with gzip.open(residue, "wt") as sink:
        sink.write("")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"docs": manifest_docs}))
    return manifest, docs


def _args(tmp_path: Path, manifest: Path, bodies: Path, residue: Path):
    class Args:
        pass

    args = Args()
    args.manifest = str(manifest)
    args.bodies = str(bodies)
    args.residue = str(residue)
    args.compiled = str(tmp_path / "compiled.json")
    args.knowns = str(tmp_path / "knowns.json")
    args.out = str(tmp_path / "out")
    args.workdir = str(tmp_path / "work")
    args.shards = "0/6"
    args.python = sys.executable
    return args


def test_campaign_promotes_and_checkpoints(tmp_path, monkeypatch):
    manifest, docs = _fixture(tmp_path)
    bodies = tmp_path / "bodies.jsonl.gz"
    residue = tmp_path / "residue.jsonl.gz"
    fake = tmp_path / "fake_engine.py"
    fake.write_text(FAKE_ENGINE)
    monkeypatch.setattr(step6_run, "ENGINE", fake)
    args = _args(tmp_path, manifest, bodies, residue)
    campaign = step6_run.Campaign(args)
    packets = campaign.derive(args)
    assert sorted(d.name for d in packets.iterdir()) == docs
    assert campaign.price_shard(args, packets, 0, 6)
    promoted = Path(args.out) / "step6-verdicts-s0.jsonl"
    assert promoted.exists()
    rows = [json.loads(line) for line in promoted.read_text().splitlines()]
    assert [r["batch"] for r in rows] == [0]
    checkpoint = json.loads((Path(args.out) / "checkpoint.json").read_text())
    assert checkpoint["completed_units"] == 2
    assert checkpoint["shards_done"] == [0]


def test_campaign_resume_stands_on_promoted(tmp_path, monkeypatch):
    manifest, docs = _fixture(tmp_path)
    bodies = tmp_path / "bodies.jsonl.gz"
    residue = tmp_path / "residue.jsonl.gz"
    fake = tmp_path / "fake_engine.py"
    fake.write_text(FAKE_ENGINE)
    monkeypatch.setattr(step6_run, "ENGINE", fake)
    args = _args(tmp_path, manifest, bodies, residue)
    first = step6_run.Campaign(args)
    packets = first.derive(args)
    assert first.price_shard(args, packets, 0, 6)
    promoted = Path(args.out) / "step6-verdicts-s0.jsonl"
    before = promoted.read_bytes()
    second = step6_run.Campaign(args)
    assert second.price_shard(args, packets, 0, 6)
    assert promoted.read_bytes() == before


def test_derive_refuses_sha_mismatch(tmp_path):
    manifest, docs = _fixture(tmp_path)
    bodies = tmp_path / "bodies.jsonl.gz"
    residue = tmp_path / "residue.jsonl.gz"
    data = json.loads(manifest.read_text())
    data["docs"][docs[0]] = "0" * 64
    manifest.write_text(json.dumps(data))
    args = _args(tmp_path, manifest, bodies, residue)
    campaign = step6_run.Campaign(args)
    try:
        campaign.derive(args)
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("derive accepted a sha mismatch")
