"""Step 6 campaign runner: derive the frozen packet, then price
shard by shard, promoting each shard's verdict file to OUT the
moment it completes. OUT/checkpoint.json carries completed_units
throughout; a re-run stands on promoted shards, never repricing.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from derivative_user.foundation.atomic import write_text_atomic  # noqa: E402

KEY_FORM = re.compile(r"^[0-9]+_[0-9]+$")
ENGINE = Path(__file__).resolve().parent / "step6_pricing.py"


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Campaign:
    def __init__(self, args: argparse.Namespace) -> None:
        self.out = Path(args.out)
        self.work = Path(args.workdir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.work.mkdir(parents=True, exist_ok=True)
        self.log_path = self.out / "step6-run.log"
        self.progress_path = self.out / "step6-progress.jsonl"
        self.checkpoint_path = self.out / "checkpoint.json"
        self.units_done = 0
        self.units_done_base = 0
        self.shards_done: list[int] = []
        self.stamps_path = self.out / "step6-compute-stamps.json"
        self.compute_stamps: list[dict] = []
        if self.stamps_path.exists():
            # A re-run in the same OUT stands on the stamps already
            # promoted there (the range form runs each sub-shard in
            # its own staging OUT and promotes the stamps file under
            # the sub-shard's name, so this binds single fires and
            # re-runs, never a sibling sub-shard).
            try:
                prior = json.loads(self.stamps_path.read_text())
                if isinstance(prior, list):
                    self.compute_stamps = prior
            except (ValueError, OSError):
                pass

    def say(self, line: str) -> None:
        stamped = f"{utcnow()} {line}"
        with open(self.log_path, "a") as sink:
            sink.write(stamped + "\n")
        print(stamped, flush=True)

    def progress(self, payload: dict) -> None:
        payload = {"ts": utcnow(), **payload}
        with open(self.progress_path, "a") as sink:
            sink.write(json.dumps(payload) + "\n")

    def checkpoint(self, phase: str, **extra: object) -> None:
        payload: dict = {
            "ts": utcnow(),
            "completed_units": self.units_done,
            "phase": phase,
            "shards_done": self.shards_done,
        }
        payload.update(extra)
        write_text_atomic(self.checkpoint_path, json.dumps(payload))

    def stamp(self, entry: dict) -> None:
        self.compute_stamps.append(entry)
        write_text_atomic(
            self.stamps_path, json.dumps(self.compute_stamps, indent=1)
        )

    def derive(self, args: argparse.Namespace) -> Path:
        derive_started = utcnow()
        derive_t0 = time.monotonic()
        manifest = json.loads(Path(args.manifest).read_text())
        want: dict[str, str] = manifest["docs"]
        packets = self.work / "packets"
        packets.mkdir(parents=True, exist_ok=True)
        found: set[str] = set()
        seen = 0
        last_emit = time.monotonic()
        for gz_path in (args.residue, args.bodies):
            with gzip.open(gz_path, "rb") as stream:
                for line in stream:
                    seen += 1
                    head = line[:80].split(b'"')
                    doc = None
                    if len(head) > 3:
                        try:
                            cand = head[3].decode()
                        except UnicodeDecodeError:
                            cand = ""
                        if KEY_FORM.match(cand):
                            doc = cand
                    if doc is None or doc not in want or doc in found:
                        continue
                    record = json.loads(line)
                    if record.get("doc_id") != doc:
                        self.say(f"DERIVE_KEY_DISAGREE line={seen}")
                        raise SystemExit(2)
                    if "body" in record:
                        body = record["body"]
                    else:
                        body = "".join(
                            c["text"]
                            for c in record["chunks"]
                            if c.get("kind") == "primary"
                        )
                    data = (
                        body.encode("utf-8") if isinstance(body, str) else bytes(body)
                    )
                    digest = hashlib.sha256(data).hexdigest()
                    if digest != want[doc]:
                        self.say(f"DERIVE_MISMATCH {doc}")
                        raise SystemExit(2)
                    doc_dir = packets / doc
                    doc_dir.mkdir(parents=True, exist_ok=True)
                    (doc_dir / "primary.bin").write_bytes(data)
                    found.add(doc)
                    if len(found) % 250 == 0 or time.monotonic() - last_emit >= 60:
                        last_emit = time.monotonic()
                        self.progress(
                            {"phase": "derive", "found": len(found), "seen": seen}
                        )
                        self.checkpoint("derive", derive_found=len(found))
        missing = sorted(set(want) - found)
        self.progress(
            {"phase": "derive", "found": len(found), "seen": seen, "done": True}
        )
        if missing:
            self.say(f"DERIVE_MISSING {len(missing)}")
            raise SystemExit(2)
        self.say(f"DERIVE_OK packet-docs {len(found)}")
        self.stamp(
            {
                "phase": "derive",
                "started_at": derive_started,
                "ended_at": utcnow(),
                "duration_s": round(time.monotonic() - derive_t0, 3),
                "docs_found": len(found),
            }
        )
        return packets

    def shard_units(self, shard: int) -> int:
        progress = self.out / f"progress-s{shard}.json"
        if progress.exists():
            return int(json.loads(progress.read_text())["docs_priced"])
        return 0

    def price_shard(
        self, args: argparse.Namespace, packets: Path, shard: int, shard_n: int
    ) -> bool:
        shard_started = utcnow()
        shard_t0 = time.monotonic()
        priceout = self.work / "priceout"
        priceout.mkdir(parents=True, exist_ok=True)
        name = f"step6-verdicts-s{shard}.jsonl"
        promoted = self.out / name
        local = priceout / name
        if promoted.exists() and not local.exists():
            shutil.copyfile(promoted, local)
        log_path = self.work / f"shard{shard}.log"
        with open(log_path, "w") as log:
            proc = subprocess.Popen(
                [
                    args.python,
                    str(ENGINE),
                    "--compiled",
                    args.compiled,
                    "--knowns",
                    args.knowns,
                    "--packets",
                    str(packets),
                    "--workdir",
                    str(priceout),
                    "--shard-k",
                    str(shard),
                    "--shard-n",
                    str(shard_n),
                    "--progress",
                    str(self.out / f"progress-s{shard}.json"),
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            while proc.poll() is None:
                self.units_done = self.units_done_base + self.shard_units(shard)
                self.checkpoint("pricing", shard_current=shard)
                time.sleep(5)
            rc = proc.returncode
        self.units_done = self.units_done_base + self.shard_units(shard)
        self.stamp(
            {
                "phase": "pricing",
                "shard": shard,
                "shard_n": shard_n,
                "started_at": shard_started,
                "ended_at": utcnow(),
                "duration_s": round(time.monotonic() - shard_t0, 3),
                "rc": rc,
                "docs_priced": self.units_done - self.units_done_base,
            }
        )
        if rc != 0:
            tail = log_path.read_text().splitlines()[-30:]
            for line in tail:
                self.say(f"shard{shard} log: {line}")
            self.say(f"SHARD_RED shard={shard} rc={rc}")
            return False
        if local.exists():
            shutil.copyfile(local, promoted)
        self.shards_done.append(shard)
        self.units_done_base = self.units_done
        self.progress(
            {"phase": "pricing", "shard": shard, "docs_priced": self.units_done}
        )
        self.checkpoint("pricing")
        self.say(f"SHARD_OK shard={shard} units={self.units_done}")
        return True

    def run(self, args: argparse.Namespace) -> int:
        shard_list = [int(k) for k in args.shards.split(",")]
        shard_n = args.shard_n
        if args.sample_manifest:
            shutil.copyfile(
                args.sample_manifest, self.out / "step6-sample-manifest.json"
            )
            self.progress({"phase": "sample", "manifest": "step6-sample-manifest.json"})
        self.checkpoint("derive", derive_found=0)
        packets = self.derive(args)
        for shard in shard_list:
            if not self.price_shard(args, packets, shard, shard_n):
                self.checkpoint("pricing", exit_code=1)
                self.say("VERDICT RED (shard failure; promoted shards stand)")
                return 1
        self.checkpoint("complete", exit_code=0)
        self.say(f"VERDICT GREEN shards={args.shards} of {shard_n}")
        return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiled", required=True)
    parser.add_argument("--knowns", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--bodies", required=True)
    parser.add_argument("--residue", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--shards", required=True)
    parser.add_argument("--shard-n", type=int, required=True)
    parser.add_argument("--sample-manifest", default="")
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()
    raise SystemExit(Campaign(args).run(args))


if __name__ == "__main__":
    main()
