"""Generate the LOCAL-venue joint pricing RANGE job forms from
the proven colab range scripts: same fetch / verify / provision
/ campaign legs, with the range parameters baked in as literals
(the local manifest form carries no argv — the standing sealed
local jobs are per-variant for the same reason) and OUT resolved
from the script's own run dir instead of SHELL_JOB_OUT (the
local dispatcher runs the script detached in ~/runs/<run_id>/
and pulls the declared outputs from there). One local job per
range in the inputs record; placement, not the builder, decides
which ranges run locally. Scripts are left write-only
(chmod a-r), the form the runner's plaintext guard requires, as
the FX builder left them.
"""
import json
from pathlib import Path

JOINT = Path("/home/hatch/workspace/fx-front-scratch/joint")
JOBS = Path("/home/hatch/workspace/supreme-octo-robot/pipeline/venue/"
            "adapters/local/jobs")
COLAB_JOBS = Path("/home/hatch/workspace/supreme-octo-robot/pipeline/"
                  "venue/adapters/colab/jobs")
INPUTS_REV = "c6f17b9af98bf06257439632998bdfb8e06bb79b"


def adapt(src: str, r: dict, n: int, head: dict) -> str:
    src = src.replace(
        "# JOINT variant (FX front seat's joint formation, 2026-12-12):\n"
        "# identical to the finalized a60bff098 step6_job.sh except the\n"
        "# inputs revision and the JOINT sample file names (the union\n"
        "# face's sub-shard files: FX/CP/CR/EQ remaining drawn docs).",
        "# JOINT variant, LOCAL form (FX front seat's joint formation,\n"
        "# 2026-12-12): the colab joint pricing script with the shard\n"
        "# parameters baked in as literals (the local manifest form\n"
        "# carries no argv) and OUT resolved from the script's own\n"
        "# run dir (the local dispatcher runs it detached in\n"
        "# ~/runs/<run_id>/ and pulls the declared outputs there).\n"
        "# Fetch, sha-verification, provisioning and the campaign\n"
        "# legs are the standing ones, unchanged.")
    old_args = '''TGZ_NAME="${1:?campaign tarball name arg required}"
TGZ_SHA="${2:?campaign tarball sha256 arg required}"
MANIFEST_SHA="${3:?packet manifest sha256 arg required}"
DOC_COUNT="${4:?packet doc count arg required}"
KNOWNS_SHA="${5:?register sha256 arg required}"
COMPILED_SHA="${6:?compiled artifact sha256 arg required}"
BODIES_SHA="${7:?bodies.jsonl.gz sha256 arg required}"
RESIDUE_SHA="${8:?residue bodies.jsonl.gz sha256 arg required}"
SHARDS="${9:?shard range arg required (e.g. 0/27, 0-8/27, 0,1,2/27)}"
# Optional arg 10: per-sub-shard input shas, comma-separated
# "manifest_sha:knowns_sha" pairs in SHARDS list order. Required
# for a multi-sub-shard fire; a single-sub-shard fire falls back
# to args 3/5, exactly the legacy form.
SHARD_SUMS="${10:-}"'''
    new_args = f'''TGZ_NAME="step6-campaign.tgz"
TGZ_SHA="b5195cf23001ca5300e161ec8b808003d15b88dfeeb7566432614824775a782c"
MANIFEST_SHA="{head['manifest_sha256']}"
DOC_COUNT="{r['docs']}"
KNOWNS_SHA="{head['knowns_sha256']}"
COMPILED_SHA="7f7bdcf77c3516347fe5beb572daa8b057c67d7b9db81043995f44fe660d9671"
BODIES_SHA="5fddc7f54137cd37a091a737266da1dbc2ca9e7d32e310e2179307082ef4113c"
RESIDUE_SHA="cb3c76e98af78b3762ab242f7e0c73e66fba5294b410a0106a563d3fe288cca5"
SHARDS="{r['first']}-{r['last']}/{n}"
SHARD_SUMS="{r['shard_sums']}"'''
    assert old_args in src
    src = src.replace(old_args, new_args)
    old_out = 'OUT="$(readlink -f "${SHELL_JOB_OUT:?SHELL_JOB_OUT unset}")"'
    new_out = ('OUT="$(readlink -f "$(dirname "$0")")"')
    assert old_out in src
    src = src.replace(old_out, new_out)
    old_find = '''find_upload() {
  local name="$1" cand
  for cand in "$WORK/$name" \\
             "${SHELL_JOB_UPLOADS:-}/$name" \\
             "/content/runs/${SHELL_JOB_RUN_ID:-}/$name" \\
             "/content/$name"; do'''
    new_find = '''find_upload() {
  local name="$1" cand
  for cand in "$WORK/$name" \\
             "$OUT/$name" \\
             "./$name"; do'''
    assert old_find in src
    src = src.replace(old_find, new_find)
    return src


def main() -> None:
    record = json.loads((JOINT / "joint-inputs-record.json").read_text())
    shards = record["sub_shards"]
    n = len(shards)
    ranges = record.get("ranges")
    if not ranges:
        raise SystemExit("inputs record carries no ranges section; "
                         "rebuild inputs with the range-form builder")
    for r in ranges:
        first, last = r["first"], r["last"]
        head = shards[str(first)]
        src = (COLAB_JOBS / f"deriv-joint-step6-pricing-r{first}-{last}-20261212"
               / f"run-step6-joint-pricing-r{first}-{last}.sh").read_bytes().decode()
        name = f"deriv-joint-step6-pricing-r{first}-{last}-local-20261212"
        jobdir = JOBS / name
        jobdir.mkdir(exist_ok=True)
        script_path = jobdir / "run.sh"
        script_path.write_text(adapt(src, r, n, head))
        script_path.chmod(0o220)
        outputs = []
        for k in r["shards"]:
            outputs += [f"step6-verdicts-s{k}.jsonl",
                        f"progress-s{k}.json",
                        f"step6-sample-manifest-s{k}.json",
                        f"step6-compute-stamps-s{k}.json"]
        outputs += ["step6-sample-manifest.json",
                    "step6-progress.jsonl", "step6-run.log", "checkpoint.json", "step6-heartbeat.txt"]
        manifest = {
            "caller": "derivative-user:gen2",
            "checkpoint_pull_seconds": 60,
            "footprint": {"workers": 1},
            "heartbeat": "step6-heartbeat.txt",
            "heartbeat_max_age_s": 300,
            "name": name,
            "outputs": outputs,
            "progress": {"mode": "outputs"},
            "script": "run.sh",
            "shape": "local-hp",
            "timeout_s": 14400,
            "units": r["docs"],
            "uploads": [],
            "venue": "local",
        }
        (jobdir / "job.json").write_text(json.dumps(manifest, indent=1))
        print(f"{name}: {r['docs']} docs, {len(r['shards'])} sub-shards")


if __name__ == "__main__":
    main()
