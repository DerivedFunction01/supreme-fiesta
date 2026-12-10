"""Step 6 campaign runner: derive the frozen packet, then price
shard by shard with records the runner can read as it goes.

Each shard's verdict file is promoted to the caller's OUT dir
the moment its shard completes; OUT/checkpoint.json carries
completed_units (docs priced) throughout, and OUT carries a
progress log. A re-run stands on promoted shards: their
verdict files seed the work dir and are not repriced.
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from derivative_user.foundation.atomic import write_text_atomic  # noqa: E402

KEY_FORM = re.compile(r"^[0-9]+_[0-9]+$")
ENGINE = Path(__file__).resolve().parent / "step6_pricing.py"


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

    def say(self, line: str) -> None:
        with open(self.log_path, "a") as sink:
            sink.write(line + "\n")
        print(line, flush=True)

    def progress(self, payload: dict) -> None:
        with open(self.progress_path, "a") as sink:
            sink.write(json.dumps(payload) + "\n")

    def checkpoint(self, phase: str, **extra: object) -> None:
        payload: dict = {
            "completed_units": self.units_done,
            "phase": phase,
            "shards_done": self.shards_done,
        }
        payload.update(extra)
        write_text_atomic(self.checkpoint_path, json.dumps(payload))

    def derive(self, args: argparse.Namespace) -> Path:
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
        return packets

    def shard_units(self, shard: int) -> int:
        progress = self.out / f"progress-s{shard}.json"
        if progress.exists():
            return int(json.loads(progress.read_text())["docs_priced"])
        return 0

    def price_shard(
        self, args: argparse.Namespace, packets: Path, shard: int, shard_n: int
    ) -> bool:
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
