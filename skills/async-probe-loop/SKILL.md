# Async probe loop

## Purpose and when to use

- Use to run a classifier probe — an index build over a frame
  plus pricing over a form set — as an async job under the
  contract of `classifier/SCHEMA.md` §12: submit through the
  standing runner (`classifier/jobs/runner.py`), exit, poll on
  the loop's cadence, collect with digest verification, and fold
  only through the stale check. A probe fired any other way —
  a hand-authored packet driver, a blocking run in the seat's
  own turn — is off the loop's form.

## Governing rules

- Identity is derived, never named. A probe's job id composes
  from its snapshot (parent commit, compiled form-set version,
  builder version) and its frame's hash; a submission whose
  snapshot and frame already stand returns the standing job
  and fires nothing.
- The runner is the only probe path. It is written against the
  execution backend interface; the backend's machinery is the
  binding's own and is never rebuilt, re-read, or second-guessed
  inside the loop. Liveness is read from the backend's run
  record through the poll, and from nowhere else.
- No bound is the apparatus's. Timeout, cadence, and shard
  counts are declared in the job manifest at fire time; the
  skill and the contract carry none as literals.
- A result folds only through the stale check. A snapshot that
  no longer matches the standing set refuses the fold by name
  and is recorded in the round's dispositions; it is never
  folded on its prices alone.
- While a probe runs, the seat's other lanes proceed on
  standing evidence. Waiting on a probe is not a state the loop
  carries; the poll cadence is the only attention a running
  probe is owed.
- Wide candidate batches compile into a single-pass token trie
  so hundreds of pre-authored leaves test to exhaustion in one
  sweep with per-leaf marginal attribution, followed by
  single-writer promotion of non-conflicting winners.

## Procedure

1. Frame the probe: its frame declaration (§8), the form set it
   prices or applies, and the bounds the fire declares. Compose
   the snapshot from the active tip, the compiled form-set
   version, and the builder version.
2. Submit through the runner and exit. The submission writes
   the job record into the job's run home and returns the
   backend's run identity; record both where the loop's
   accounting reads them.
3. Poll on the loop's declared cadence: one bounded read per
   poll. A probe with neither fresh evidence nor a terminal
   record reads UNKNOWN and is decided on the backend's
   liveness window, never carried as in flight.
4. On completion, collect through the runner: the outputs land,
   the output manifest binds them by digest to the snapshot and
   frame, the manifest verifies, and the run's accounting is
   written into its home. A manifest that does not verify stops
   the fold act; the failure is named, never repaired in place.
5. Fold through the stale check: compare the result manifest's
   snapshot against the standing compiled version, the active
   tip, and the frame the round declares. On a match, the round
   carries the job's provenance block (§11) written by collect.
   On a mismatch, record the refusal in the round's
   dispositions and frame the next probe on the standing set.

## Verification

- The collected accounting reconciles: its result files and
  decision counts recompute from the run home's own files, and
  the output manifest verifies at the fold exactly as at
  collect.
- The round that folds a probe names its job in its provenance
  block, and the job record, the run record, and the ledger
  entry agree on the run's identity and stamps.

## Anti-patterns

- A hand-authored driver per probe packet, inventing its own
  progress files, output list, or result layout.
- A second heartbeat or progress file kept beside the backend's
  run record, read as a liveness face.
- Folding a result whose manifest was never verified, or whose
  stale check was skipped because its prices looked right.
- Carrying an UNKNOWN probe as in flight past the backend's
  window, or re-firing over its run home before reading it for
  a terminal record.

## Binding note

This side binds the backend interface to its venue job
machinery: submit is its daemonized fire returning its run id,
poll its bounded run-record read, collect its hash-verified
pull. A local subprocess binding stands in
`classifier/jobs/runner.py` as the conformance example, for a
side with no job machinery. The binding is this side's local
act; the cycle above is the contract's and names no binding.
