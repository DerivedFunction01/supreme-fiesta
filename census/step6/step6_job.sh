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
SHARDS="${9:?shard range arg required (e.g. 0/27, 0-8/27, 0,1,2/27)}"
# Optional arg 10: per-sub-shard input shas, comma-separated
# "manifest_sha:knowns_sha" pairs in SHARDS list order. Required
# for a multi-sub-shard fire; a single-sub-shard fire falls back
# to args 3/5, exactly the legacy form.
SHARD_SUMS="${10:-}"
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
# The register and packet legs are each sub-shard's SAMPLE files
# (the owner's sample ruling): the drawn subset register and
# the sample manifest naming the drawn docs and their shas.
# SHARDS form: "<list>/<total>" where <list> is "K" (legacy
# single sub-shard), "K1-K2" (inclusive range), or "K1,K2,..."
# (explicit list). SUB=200 stays the checkpoint unit, not the
# fire unit: downloads, provisioning and the derive corpora are
# paid ONCE per fire (below), and the campaign loop prices one
# sub-shard per step6_run invocation — the identical invocation
# a single-sub-shard fire made — promoting that sub-shard's
# verdict file under its own name before the next one starts.
SHARD_LIST_RAW="${SHARDS%/*}"
SHARD_N_TOTAL="${SHARDS##*/}"
SHARD_LIST=()
if [[ "$SHARD_LIST_RAW" == *","* ]]; then
  IFS=',' read -ra SHARD_LIST <<< "$SHARD_LIST_RAW"
elif [[ "$SHARD_LIST_RAW" == *"-"* ]]; then
  for ((k = ${SHARD_LIST_RAW%-*}; k <= ${SHARD_LIST_RAW#*-}; k++)); do
    SHARD_LIST+=("$k")
  done
else
  SHARD_LIST=("$SHARD_LIST_RAW")
fi
SUM_PAIRS=()
if [ -n "$SHARD_SUMS" ]; then
  IFS=',' read -ra SUM_PAIRS <<< "$SHARD_SUMS"
  if [ "${#SUM_PAIRS[@]}" != "${#SHARD_LIST[@]}" ]; then
    say "STAGE_RED shard-sums count ${#SUM_PAIRS[@]} != shard list ${#SHARD_LIST[@]}"
    exit 2
  fi
fi
INPUTS_REV="7c2d10dbd52d0a65b91a6eb30eb4e20294892da1"
INPUTS_BASE="https://huggingface.co/datasets/$DS_ORG/derivative-step6-inputs/resolve/$INPUTS_REV"
fetch "$INPUTS_BASE/$TGZ_NAME" "$WORK/$TGZ_NAME" "$TGZ_SHA" \
  "$WORK/fetch-tgz.log" || { say "INPUTS_DOWNLOAD_RED campaign"; exit 2; }
fetch "$INPUTS_BASE/stage-a-compiled.json" "$WORK/stage-a-compiled.json" \
  "$COMPILED_SHA" "$WORK/fetch-compiled.log" || {
  say "INPUTS_DOWNLOAD_RED compiled"; exit 2; }

TGZ="$(need "$TGZ_NAME")"
COMPILED="$(need stage-a-compiled.json)"
check_sha "$TGZ" "$TGZ_SHA" campaign-tarball
check_sha "$COMPILED" "$COMPILED_SHA" compiled-artifact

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
# One step6_run invocation per sub-shard in the fire's list, with
# the sub-shard's own sample manifest/knowns and --shards "0"
# --shard-n 1: the exact invocation, universe and batching a
# single-sub-shard fire used, so each sub-shard's verdict rows are
# produced by the identical computation. The runner promotes the
# verdict file as step6-verdicts-s0.jsonl; it is renamed to the
# sub-shard's own name immediately, before the next sub-shard
# starts, so a venue loss mid-fire costs at most the in-flight
# sub-shard. A re-fire skips sub-shards whose promoted verdict
# file already stands in OUT.
for idx in "${!SHARD_LIST[@]}"; do
  k="${SHARD_LIST[$idx]}"
  if [ -f "$OUT/step6-verdicts-s${k}.jsonl" ]; then
    say "SHARD_SKIP shard=$k (promoted verdicts stand in OUT)"
    continue
  fi
  if [ -n "$SHARD_SUMS" ]; then
    PAIR="${SUM_PAIRS[$idx]}"
    K_MANIFEST_SHA="${PAIR%%:*}"
    K_KNOWNS_SHA="${PAIR##*:}"
  else
    K_MANIFEST_SHA="$MANIFEST_SHA"
    K_KNOWNS_SHA="$KNOWNS_SHA"
  fi
  KNOWNS_NAME="knowns-step6-sample-s${k}.json"
  MANIFEST_NAME="step6-sample-manifest-s${k}.json"
  fetch "$INPUTS_BASE/$KNOWNS_NAME" "$WORK/$KNOWNS_NAME" \
    "$K_KNOWNS_SHA" "$WORK/fetch-knowns-s${k}.log" || {
    say "INPUTS_DOWNLOAD_RED register shard=$k"; exit 2; }
  fetch "$INPUTS_BASE/$MANIFEST_NAME" \
    "$WORK/$MANIFEST_NAME" "$K_MANIFEST_SHA" \
    "$WORK/fetch-manifest-s${k}.log" || {
    say "INPUTS_DOWNLOAD_RED sample-manifest shard=$k"; exit 2; }
  KNOWNS="$(need "$KNOWNS_NAME")"
  MANIFEST="$(need "$MANIFEST_NAME")"
  check_sha "$KNOWNS" "$K_KNOWNS_SHA" "register-sample shard=$k"
  check_sha "$MANIFEST" "$K_MANIFEST_SHA" "sample-manifest shard=$k"
  # Per-sub-shard workdir AND per-sub-shard staging OUT. Both are
  # load-bearing, and the second is the subtler one: the engine's
  # priceout verdicts file and its per-batch resume-skip are
  # workdir-scoped, and its promoted verdict path in OUT is always
  # the s0 name — which is also sub-shard 0's final name. A shared
  # workdir lets sub-shard k+1 "resume" on sub-shard k's verdicts
  # and price nothing; a shared OUT lets the next invocation seed
  # its priceout from the s0 file standing in OUT, with the same
  # effect (proof fire T220126Z convicted this form: s1 priced in
  # 5.0 s and its verdict file came back byte-identical to s0's).
  # So each invocation runs entirely in its own staging OUT, and
  # the promote step below moves its products into the shared OUT
  # under the sub-shard's own names before the next starts: a
  # venue loss mid-fire costs at most the in-flight sub-shard.
  mkdir -p "$WORK/s${k}" "$OUT/.stage-s${k}"
  STAGE="$OUT/.stage-s${k}"
  "$PY" census/step6/step6_run.py \
    --compiled "$COMPILED" \
    --knowns "$KNOWNS" \
    --manifest "$MANIFEST" \
    --bodies "$WORK/bodies.jsonl.gz" \
    --residue "$WORK/residue.jsonl.gz" \
    --out "$STAGE" \
    --workdir "$WORK/s${k}" \
    --shards "0" \
    --shard-n 1 \
    --sample-manifest "$MANIFEST" \
    --python "$PY" >> "$LOG" 2>&1
  RC=$?
  if [ "$RC" != "0" ]; then
    say "VERDICT RED (campaign runner rc=$RC shard=$k; promoted shards stand in OUT)"
    exit 1
  fi
  mv "$STAGE/step6-verdicts-s0.jsonl" "$OUT/step6-verdicts-s${k}.jsonl"
  if [ -f "$STAGE/progress-s0.json" ]; then
    mv "$STAGE/progress-s0.json" "$OUT/progress-s${k}.json"
  fi
  if [ -f "$STAGE/step6-compute-stamps.json" ]; then
    mv "$STAGE/step6-compute-stamps.json" \
      "$OUT/step6-compute-stamps-s${k}.json"
  fi
  if [ -f "$STAGE/step6-run.log" ]; then
    cat "$STAGE/step6-run.log" >> "$OUT/step6-run.log"
  fi
  if [ -f "$STAGE/step6-progress.jsonl" ]; then
    cat "$STAGE/step6-progress.jsonl" >> "$OUT/step6-progress.jsonl"
  fi
  if [ -f "$STAGE/checkpoint.json" ]; then
    cp "$STAGE/checkpoint.json" "$OUT/checkpoint.json"
  fi
  if [ -f "$STAGE/step6-sample-manifest.json" ]; then
    cp "$STAGE/step6-sample-manifest.json" \
      "$OUT/step6-sample-manifest.json"
  fi
  cp "$MANIFEST" "$OUT/step6-sample-manifest-s${k}.json"
  rmdir "$STAGE" 2>/dev/null || rm -rf "$STAGE"
  say "SHARD_PROMOTED shard=$k"
done
say "CAMPAIGN DONE shards=$SHARDS docs=$DOC_COUNT"
exit 0
