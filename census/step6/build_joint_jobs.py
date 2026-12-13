"""Generate the joint pricing RANGE job dirs from the proven FX
s0 job form: one job per range of consecutive sub-shards (the
inputs record's "ranges" section; RANGE_SIZE sub-shards per fire,
default 9 — 27 sub-shards price in 3 fires). The run script is
the FX s0 script with exactly the joint sample file names and the
new inputs revision changed (verified by diff after generation);
each job.json carries its range's first sub-shard's shas, the
per-sub-shard sha pairs (the script's SHARD_SUMS arg), and the
range's total doc count as units. Declared outputs name every
sub-shard's verdict file in the range, so each is harvested at
its own promotion. Run scripts are left write-only (chmod a-r),
the form the runner's plaintext guard requires, as the FX
builder left them.
"""
import json
import stat
from pathlib import Path

JOINT = Path("/home/hatch/workspace/fx-front-scratch/joint")
JOBS = Path("/home/hatch/workspace/supreme-octo-robot/pipeline/venue/"
            "adapters/colab/jobs")
FX_JOB = JOBS / "deriv-fx-step6-pricing-s0-20261212"
INPUTS_REV = "c6f17b9af98bf06257439632998bdfb8e06bb79b"
TGZ_SHA = "b5195cf23001ca5300e161ec8b808003d15b88dfeeb7566432614824775a782c"
COMPILED_SHA = "7f7bdcf77c3516347fe5beb572daa8b057c67d7b9db81043995f44fe660d9671"
BODIES_SHA = "5fddc7f54137cd37a091a737266da1dbc2ca9e7d32e310e2179307082ef4113c"
RESIDUE_SHA = "cb3c76e98af78b3762ab242f7e0c73e66fba5294b410a0106a563d3fe288cca5"


def main() -> None:
    record = json.loads((JOINT / "joint-inputs-record.json").read_text())
    shards = record["sub_shards"]
    n = len(shards)
    fx_script = (FX_JOB / "run-step6-fx-pricing-s0.sh").read_bytes()
    # The FX script stands write-only on disk; read via the recorded
    # bytes is impossible if perms deny — fall back to git-free read.
    src = fx_script.decode()
    # The range-form step6_job.sh templates the per-sub-shard file
    # names inside its campaign loop as "knowns-step6-sample-s${k}"
    # / "step6-sample-manifest-s${k}"; the FX template carries the
    # fx- forms of the same prefixes. Prefix replaces cover both.
    src = src.replace("knowns-step6-fx-sample-s", "knowns-step6-joint-sample-s")
    src = src.replace("knowns-step6-sample-s", "knowns-step6-joint-sample-s")
    src = src.replace("step6-fx-sample-manifest-s", "step6-joint-sample-manifest-s")
    src = src.replace("step6-sample-manifest-s", "step6-joint-sample-manifest-s")
    src = src.replace(
        'INPUTS_REV="52c9896a7e670dd600751c41b782dfcdda8354b7"',
        f'INPUTS_REV="{INPUTS_REV}"')
    src = src.replace(
        "# FX variant (FX class front, 2026-12-12): identical to the\n"
        "# finalized a60bff098 step6_job.sh except the inputs revision and\n"
        "# the FX sample file names (the FX drawn face's sub-shard files).",
        "# JOINT variant (FX front seat's joint formation, 2026-12-12):\n"
        "# identical to the finalized a60bff098 step6_job.sh except the\n"
        "# inputs revision and the JOINT sample file names (the union\n"
        "# face's sub-shard files: FX/CP/CR/EQ remaining drawn docs).")
    ranges = record.get("ranges")
    if not ranges:
        raise SystemExit("inputs record carries no ranges section; "
                         "rebuild inputs with the range-form builder")
    for r in ranges:
        first, last = r["first"], r["last"]
        head = shards[str(first)]
        name = f"deriv-joint-step6-pricing-r{first}-{last}-20261212"
        jobdir = JOBS / name
        jobdir.mkdir(exist_ok=True)
        script_name = f"run-step6-joint-pricing-r{first}-{last}.sh"
        script_path = jobdir / script_name
        script_path.write_text(src)
        script_path.chmod(0o220)
        outputs = []
        for k in r["shards"]:
            outputs += [f"step6-verdicts-s{k}.jsonl",
                        f"progress-s{k}.json",
                        f"step6-sample-manifest-s{k}.json",
                        f"step6-compute-stamps-s{k}.json"]
        outputs += ["step6-sample-manifest.json",
                    "step6-progress.jsonl", "step6-run.log",
                    "checkpoint.json", "step6-heartbeat.txt"]
        manifest = {
            "args": ["--script", f"/content/{script_name}",
                     "step6-campaign.tgz", TGZ_SHA,
                     head["manifest_sha256"], str(r["docs"]),
                     head["knowns_sha256"], COMPILED_SHA,
                     BODIES_SHA, RESIDUE_SHA, f"{first}-{last}/{n}",
                     r["shard_sums"]],
            "checkpoint_pull_seconds": 60,
            "footprint": {"workers": 1},
            "heartbeat": "step6-heartbeat.txt",
            "heartbeat_max_age_s": 300,
            "name": name,
            "outputs": outputs,
            "progress": {"mode": "outputs"},
            "script": "adapters/colab/snippets/channels/shell_job.py",
            "shape": "cpu-highram",
            "timeout_s": 14400,
            "units": r["docs"],
            "uploads": [f"adapters/colab/jobs/{name}/{script_name}"],
        }
        (jobdir / "job.json").write_text(json.dumps(manifest, indent=1))
        print(f"{name}: {r['docs']} docs, {len(r['shards'])} sub-shards")


if __name__ == "__main__":
    main()
