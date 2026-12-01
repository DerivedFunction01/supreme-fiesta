# Peel 4 account — supplement: the fresh peel3 dispatch as cross-check

## Findings

- Lane 03's fresh peel3 dispatch, run
  `derivative-mining-peel3-20261201T072910Z` (job
  `derivative-mining-peel3`, local-main / msi-hx18,
  caller `derivative-user:lane-03`), executed and
  completed on its own record: root_pid 3104272
  stamped at launch, started 2026-12-01T07:29:10Z,
  finished 07:32:31Z, exit 0, outcome ran-green,
  readback branch `lane-03-peel3-readback` pushed
  (PEEL3_OK | GITBACK_OK). The launch defect of the
  original peel3 run (T032906Z) did not recur in this
  dispatch either.
- Its output concords with peel4's exactly. Collected
  from the venue run directory and verified byte-exact
  against the record's sizes: `verb-peel3.json`
  623,073 bytes — the same byte count as
  `verb-peel4.json` — and `verb-peel3-candidates.json`
  152,997 bytes, likewise. The candidates files are
  byte-identical (md5 f7564b603367ae9889569c7047233914
  both). The peel outputs are identical in every field
  except the instrument's own wall time (18.0 s against
  peel4's 17.9 s): every class population, every rung,
  every era cell, and all 401 staged candidates match.
  No divergence is found, and none is carried.
- The concordance is the expected form, and it is
  recorded as a check, not assumed: the two runs'
  staged input sets are the same snapshot (the peel4
  staging was copied from the peel3 staging and verified
  byte-identical at the peel4 account's basis check,
  knowns md5 f3d79cca… in both), the loader is the same
  re-keyed file in both, and the instrument is
  deterministic over that input — two independent
  dispatches, one venue, one input set, one output.
  The cross-check therefore confirms the peel4 diff
  account's basis: the re-key diff it prices is a
  property of the ruled key change, not of a single
  run's execution.

## Disposition

- This supplement is the concordance check the
  single-account standing names: it adds no second
  account and prices nothing. The diff continues to
  price at lane 13 on the peel4 account
  (`mining/peel4-account.md`, local tip `a265ae36`);
  peel3's output of this dispatch stands on its
  readback branch and in its venue run directory,
  cited here by size and hash, and is not landed
  beside peel4's outputs.
- The uncommissioned character of the dispatch is the
  coordinator's to account (account 132 to main, per
  the supplement commission); this supplement accounts
  only its terminal and its output, from its record.
