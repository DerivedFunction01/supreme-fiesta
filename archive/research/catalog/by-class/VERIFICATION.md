# Tranche 1 verification — 2026-12-18

## Set-equality (verify_partition.py, exit 0)

counts per class: cp 872, cr 40, eq 56, fx 508, general 204, ir 68.
Total pooled 1748, partitioned 1748. PASS: candidate_id sets equal,
per-class counts identical to the pooled census, no candidate record
mutated (full-record comparison). The pooled file
cascade-catalog-20261217.json is untouched; the partition is additive.

## Consumer smoke

- stage_next_batch.py has no argparse: `--help` is ignored and the
  script runs its staging path. On the exhausted catalog it staged 0
  (batch queue-batch-20261218-2239, source_untested_total 0,
  staged_count 0, candidates []). `--dry-run` prints the same batch
  with staged_count 0 and unpriced_remaining 0 and writes nothing.
  This is the expected exhausted-catalog behaviour: the loop's next
  run does not notice the partition, because the pooled catalog path
  it reads is unchanged.
- queue_price3.py: AST parse OK; not executed (it prices whatever
  queue-next.json holds and would write verdicts — outside a smoke
  test's scope). stage_next_batch.py and shared_helpers.py also AST
  parse OK.
- shared_helpers smoke: split('1063438_2020') = DEV;
  fold('ir.swap::rate_lock--v2') = 'ir.swap::rate-lock' — matches the
  copy-pasted implementations in loo_exact.py / queue_price3.py.

## Battery index

fireable/by-class/manifest.json: d1 44, d2 14, d3 25, d4 20, total
103 records, has_risk_class_field false on every wave.
