# Store comparison — SQLite vs Parquet + DuckDB (owner proposal, priced)

Result-preserving comparison on the fixture body store (SQLite, 151,502,848 bytes, sha256 `e0e9bbf0…f532f`), run `deriv-store-bench-20261129T193542Z` on hp-envy, exit 0 (script `pricing/store_bench.py`, data `pricing/store-bench-data.json`). Identical output is the proof burden and it is met on every pattern: point-fetch bytes equal on all 50 sampled accessions, full-scan hit totals identical (std815 694, cftc 911, isda 67), filter-scan results identical.

**Parquet layout of record for the comparison:** `cases.parquet` (the cases columns, sorted by accession) and `blobs.parquet` (`body_sha256`, `body_raw` — the raw body bytes, decompressed once at conversion — sorted by `body_sha256`, Parquet zstd compression). No partitioning: at 1,000 rows any partition grain fragments below usefulness; sort order follows the join and fetch keys. One-time conversion: 235 s for the blobs table.

## Verdict per pattern

- **Size on disk / as transport: SQLite wins.** Parquet totals 162,536,962 bytes against SQLite's 151,502,848 (+7.3%), and splits into 20 transport parts against 19. The owner's smaller-file expectation does not hold on this corpus: the bodies are already zstd blobs in SQLite, and Parquet's per-value framing plus its default zstd level gives back more than the columnar metadata saves.
- **Single-body fetch by accession: SQLite wins decisively.** Median 8.65 ms against 3,192.6 ms (≈370×); p95 311 ms against 4,076 ms. DuckDB over a single-row-group Parquet file scans and materializes the blobs table per lookup. Partitioning by accession prefix would narrow this but cannot close it at this scale — a prefix partition still reads tens of bodies per fetch, where SQLite reads one indexed row. This pattern is lived on: lane 13's per-filing reads, specimen fetches, and readbacks are all point fetches.
- **Full-corpus scan (the passes' pattern): a tie.** 181.1 s (SQLite) against 176.5 s (Parquet) over all 1,000 bodies with three form scans — a 2.6% edge inside run-to-run noise. The workload is body-bound (decompress + regex over text) in both shapes; Parquet saves the zstd decompress and pays blob materialization, and the two wash.
- **Filter scan over case metadata: a tie at trivial scale.** 0.2 ms against 2.8 ms over 1,000 case rows; neither number binds anything the programme does. Columnar metadata scans would matter at 100× the case count; the body store's cases table is not that surface.

## Verdict

**The proposal loses on the patterns this programme lives on, and the question is closed on this price.** Parquet is larger as stored and as transported, catastrophically slower on the point fetch that reads and specimen work consist of, and no faster on the full-corpus scans that dominate pass time. SQLite stays as the store of record; the adoption step (store conversion + `lane-09-payload` re-cut) does not trigger. The one direction that would re-open the question is a corpus two orders of magnitude larger, where metadata filter scans and scan parallelism start to bind — neither is a pattern the fixture store carries today.
