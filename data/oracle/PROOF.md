# A1 oracle proof account — CSV of record → Parquet of record

Cutover plan `.plans/2026-12-04-cutover-to-finalized.md`,
Phase A item A1 (lane 03). Tool: `tools/convert_oracle.py`,
vendored from the finalized branch at **2dc623eb** (with
`tools/__init__.py`); the tool's own contract is the proof
form — semantic equality, not byte identity.

## Conversion

Run of record `derivative-cutover-a1-convert-20261204T110408Z`
(local-main, ran-green; job-local venv, pyarrow ≥ 14).
Report deposited beside the Parquet as
`data/oracle/conversion-report.json`:

- Rows: **264,257**
- **Value diffs: 0** (full value-level diff of the Parquet
  against the CSV under the declared schema)
- Null counts: cik 0, user 0, year 0, dm 0;
  fx_user / ir_user / cp_user 49,132 each (the panel's
  blank-flag cells, carried as nulls, not zeros)
- Sizes: CSV **7,296,770 B** (sha256 43d30c0c…) →
  Parquet **635,827 B** (sha256 4984306d…) — 11.5× smaller
- Dtypes as declared by the tool's schema rules:
  cik int32, year int16, user/fx_user/ir_user/cp_user
  int64, dm string

## Loader re-point

`register/reg.py::load_panel()` — the register's live
oracle loader — now reads `data/oracle/derivatives_data.parquet`
through the vendored `load_table` (which refuses a CSV
path). The panel's string form is preserved exactly:
keys and flag values are formatted from the typed values
with null → empty string, reproducing the CSV reader's
output string for every row (`user=%s fx=%s ir=%s cp=%s`).
`pyarrow>=14` is added to `pyproject.toml` dependencies
as the loader's runtime dependency, matching finalized's
pin.

Named outside the re-point: three historical one-shot
passes read the CSV path directly (`pricing/ir_pass1.py`
and its sibling passes, `register/build_stage_store.py`,
`harvest/build_draw_queue.py`). They are completed-pass
artifacts, not live loaders; the retirement below removes
the path they name, and any future re-run of one is a new
pass under the debt rule, written against the Parquet.

## Retirement

`data/oracle/derivatives_data.csv` is retired to
`scratch/oracle/derivatives_data.csv` (git rename, content
byte-identical). The Parquet at `data/oracle/` is the
oracle of record from this landing.
