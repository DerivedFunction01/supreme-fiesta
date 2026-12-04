# mining/ directory CSV proof account — sic-map

Cutover plan `.plans/2026-12-04-cutover-to-finalized.md`,
Phase A: the remaining CSVs of record by directory; this
account covers the `mining/` directory (lane 03), whose
only tracked CSV of record is `mining/sic-map.csv`.

## Conversion

Run of record `derivative-cutover-mining-convert-20261204T112049Z`
(local-main, ran-green), with finalized's
`tools/convert_oracle.py` (vendored from finalized
2dc623eb; also carried on this branch so the directory's
loader import resolves before the A1 landing merges).
Report deposited as `mining/sic-map-conversion-report.json`:

- Rows: **41**; **value diffs: 0**
- Null counts: cik 0, sic 0
- Sizes: CSV **502 B** → Parquet **1,017 B** (sha256
  def3bf33…) — larger, as a 41-row file must be: Parquet's
  container overhead exceeds zstd's gain at this size.
  The form, not the size, is the point of the cutover;
  the number is stated, not smoothed.
- Dtypes: cik int32; **sic string, by explicit dtype
  override** — SIC codes carry leading zeros (agriculture
  and mining divisions), the tool's inferred integer cast
  would strip them, and `sic[:2]` is a priced feature in
  `mining/sic_priors.py`. The override is named in the
  conversion job so a re-conversion reproduces it.

## Loader re-point

`mining/sic_priors.py`: `load_sic_map` reads through the
finalized `load_table` (Parquet only); `fetch_sic_map`
writes Parquet in the same declared schema (cik int32,
sic string); `--sic-map-out` defaults to
`sic-map.parquet`. The map's semantics are unchanged —
cik keys and SIC strings, leading zeros intact.

## Retirement

`mining/sic-map.csv` is retired to
`scratch/mining/sic-map.csv` (git rename, byte-identical).
`mining/sic-map.parquet` is the table of record.
