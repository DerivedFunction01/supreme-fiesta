#!/usr/bin/env bash
# Compiler step 6 pricing campaign (one shard-range replica).
# Staging and transport only: inputs fetch from the pinned HF
# dataset, bodies from their pinned datasets, every leg
# sha256-verified; the campaign itself is census/step6/step6_run.py
# in the extracted tree, which prices shard by shard and
# promotes each shard's verdicts as it completes.
set -u
TGZ_NAME="${1:?campaign tarball name arg required}"
TGZ_SHA="${2:?campaign tarball sha256 arg required}"
MANIFEST_SHA="${3:?packet manifest sha256 arg required}"
DOC_COUNT="${4:?packet doc count arg required}"
KNOWNS_SHA="${5:?register sha256 arg required}"
COMPILED_SHA="${6:?compiled artifact sha256 arg required}"
BODIES_SHA="${7:?bodies.jsonl.gz sha256 arg required}"
RESIDUE_SHA="${8:?residue bodies.jsonl.gz sha256 arg required}"
SHARDS="${9:?shard range arg required (e.g. 0,1,2/6)}"
DS_ORG="open-edgar"
DS_ORG="${DS_ORG}-sec"
BODIES_URL="https://huggingface.co/datasets/$DS_ORG/derivative-corpus-phase3/resolve/a361558b066d/bodies.jsonl.gz"
RESIDUE_URL="https://huggingface.co/datasets/$DS_ORG/derivative-corpus-leg2-residue/resolve/34aa163125735455ba8c73c74da829d883c55740/bodies.jsonl.gz"

OUT="$(readlink -f "${SHELL_JOB_OUT:?SHELL_JOB_OUT unset}")"
WORK="$OUT/work"
mkdir -p "$WORK"
LOG="$OUT/step6-run.log"
: > "$LOG"
say() { echo "$@" | tee -a "$LOG"; }

# Declared heartbeat (the manifest names step6-heartbeat.txt):
# rewritten every 60 s for the job's whole life, downloads
# included, so the run record's evidence advances past launch.
heartbeat() {
  while true; do
    printf '%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
      > "$OUT/step6-heartbeat.txt.tmp"
    mv "$OUT/step6-heartbeat.txt.tmp" "$OUT/step6-heartbeat.txt"
    sleep 60
  done
}
heartbeat &
HB_PID=$!
trap 'kill "$HB_PID" 2>/dev/null' EXIT

find_upload() {
  local name="$1" cand
  for cand in "$WORK/$name" \
             "${SHELL_JOB_UPLOADS:-}/$name" \
             "/content/runs/${SHELL_JOB_RUN_ID:-}/$name" \
             "/content/$name"; do
    if [ -f "$cand" ]; then
      echo "$cand"
      return 0
    fi
  done
  return 1
}
need() {
  local path
  path="$(find_upload "$1")" || {
    say "STAGE_MISSING upload $1 not found"
    exit 2
  }
  echo "$path"
}
check_sha() {
  local path="$1" want="$2" label="$3" actual
  actual="$(sha256sum "$path" | awk '{print $1}')"
  if [ "$actual" != "$want" ]; then
    say "STAGE_SHA_MISMATCH $label $actual != $want"
    exit 2
  fi
  say "STAGE_OK $label $actual"
}
fetch() {
  local url="$1" dest="$2" want="$3" log="$4" attempt actual
  if [ -f "$dest" ]; then
    actual="$(sha256sum "$dest" | awk '{print $1}')"
    if [ "$actual" = "$want" ]; then
      say "DOWNLOAD_OK $dest attempts=0 (standing)"
      return 0
    fi
    rm -f "$dest"
  fi
  for attempt in 1 2 3 4 5 6; do
    curl -fL --http1.1 -C - --retry 3 --retry-delay 10 \
      -o "$dest" "$url" > "$log" 2>&1 || true
    if [ -f "$dest" ]; then
      actual="$(sha256sum "$dest" | awk '{print $1}')"
      if [ "$actual" = "$want" ]; then
        say "DOWNLOAD_OK $dest attempts=$attempt"
        return 0
      fi
    fi
    say "DOWNLOAD_INCOMPLETE $dest attempt $attempt"
  done
  return 1
}

# -- inputs over HF (the clone-from-HF transport form) ------------
# The register and packet legs are this shard's SAMPLE files
# (the owner's sample ruling): the drawn subset register and
# the sample manifest naming the drawn docs and their shas.
SHARD_K="${SHARDS%/*}"
KNOWNS_NAME="knowns-step6-sample-s${SHARD_K}.json"
MANIFEST_NAME="step6-sample-manifest-s${SHARD_K}.json"
INPUTS_REV="6fe1b9329125145fa50156d517252d002a5774b4"
INPUTS_BASE="https://huggingface.co/datasets/$DS_ORG/derivative-step6-inputs/resolve/$INPUTS_REV"
fetch "$INPUTS_BASE/$TGZ_NAME" "$WORK/$TGZ_NAME" "$TGZ_SHA" \
  "$WORK/fetch-tgz.log" || { say "INPUTS_DOWNLOAD_RED campaign"; exit 2; }
fetch "$INPUTS_BASE/$KNOWNS_NAME" "$WORK/$KNOWNS_NAME" \
  "$KNOWNS_SHA" "$WORK/fetch-knowns.log" || {
  say "INPUTS_DOWNLOAD_RED register"; exit 2; }
fetch "$INPUTS_BASE/stage-a-compiled.json" "$WORK/stage-a-compiled.json" \
  "$COMPILED_SHA" "$WORK/fetch-compiled.log" || {
  say "INPUTS_DOWNLOAD_RED compiled"; exit 2; }
fetch "$INPUTS_BASE/$MANIFEST_NAME" \
  "$WORK/$MANIFEST_NAME" "$MANIFEST_SHA" \
  "$WORK/fetch-manifest.log" || {
  say "INPUTS_DOWNLOAD_RED sample-manifest"; exit 2; }

TGZ="$(need "$TGZ_NAME")"
KNOWNS="$(need "$KNOWNS_NAME")"
COMPILED="$(need stage-a-compiled.json)"
MANIFEST="$(need "$MANIFEST_NAME")"
check_sha "$TGZ" "$TGZ_SHA" campaign-tarball
check_sha "$KNOWNS" "$KNOWNS_SHA" register-sample
check_sha "$COMPILED" "$COMPILED_SHA" compiled-artifact
check_sha "$MANIFEST" "$MANIFEST_SHA" sample-manifest

# -- bodies ---------------------------------------------------------
fetch "$BODIES_URL" "$WORK/bodies.jsonl.gz" "$BODIES_SHA" \
  "$WORK/download.log" || { say "DERIVE_DOWNLOAD_RED"; exit 2; }
check_sha "$WORK/bodies.jsonl.gz" "$BODIES_SHA" bodies-corpus
fetch "$RESIDUE_URL" "$WORK/residue.jsonl.gz" "$RESIDUE_SHA" \
  "$WORK/download-residue.log" || {
  say "DERIVE_DOWNLOAD_RED residue"; exit 2; }
check_sha "$WORK/residue.jsonl.gz" "$RESIDUE_SHA" bodies-residue

# -- provisioning ---------------------------------------------------
UV=""
for cand in "${COLAB_UV_BIN:-}" "$(command -v uv || true)" \
            "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv"; do
  if [ -n "$cand" ] && [ -x "$cand" ]; then
    UV="$cand"
    break
  fi
done
if [ -z "$UV" ]; then
  curl -LsSf https://astral.sh/uv/install.sh | sh > /dev/null 2>&1 || true
  for cand in "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv"; do
    if [ -x "$cand" ]; then
      UV="$cand"
      break
    fi
  done
fi
if [ -z "$UV" ]; then
  say "PROVISIONING-RED uv unresolvable"
  exit 1
fi
export TMPDIR="$WORK/tmp"
mkdir -p "$TMPDIR"
mkdir -p "$WORK/tree"
tar -xzf "$TGZ" -C "$WORK/tree" || { say "STAGE_EXTRACT_RED campaign"; exit 2; }
cd "$WORK/tree" || exit 2
"$UV" venv "$WORK/var/venv" --python 3.12 > "$WORK/provision.log" 2>&1 || {
  say "PROVISIONING-RED venv"
  exit 1
}
"$UV" pip install --python "$WORK/var/venv/bin/python" ".[dev]" \
  >> "$WORK/provision.log" 2>&1 || {
  say "PROVISIONING-RED pip install"
  exit 1
}
PY="$WORK/var/venv/bin/python"
say "PROVISIONED python=$($PY --version 2>&1) workers=$(nproc)"

# -- campaign ---------------------------------------------------------
"$PY" census/step6/step6_run.py \
  --compiled "$COMPILED" \
  --knowns "$KNOWNS" \
  --manifest "$MANIFEST" \
  --bodies "$WORK/bodies.jsonl.gz" \
  --residue "$WORK/residue.jsonl.gz" \
  --out "$OUT" \
  --workdir "$WORK" \
  --shards "0" \
  --shard-n 1 \
  --sample-manifest "$MANIFEST" \
  --python "$PY" >> "$LOG" 2>&1
RC=$?
if [ "$RC" != "0" ]; then
  say "VERDICT RED (campaign runner rc=$RC; promoted shards stand in OUT)"
  exit 1
fi
say "CAMPAIGN DONE shards=$SHARDS docs=$DOC_COUNT"
exit 0
