# Extracts catalog — access form (for the CSV-RUN-PLAN §0 accession join)

Proven end-to-end 2026-11-29 by a probe executed through the route itself (DESCRIBE + row count + sample rows returned).

## Route

Scheduler ops route (the standing form for extract queries; a bare local shell is the deviation of record, 2026-11-10):

```
bin/sched exec \  # the scheduler ops route (the workhorse repo's scheduling client)
  --caller derivative-user --timeout <seconds> -- \
  <edgar-repo-venv-python> <query-script.py>  # the edgar repo's venv python, via the untracked binding
```

- The server executes the argv in its own process (POST to the scheduler server's /ops endpoint, 127.0.0.1:8796); the query runs where the extracts live. Nothing is fetched or computed on the Muse VM shell.
- The interpreter must be the edgar repo venv python (carries duckdb 2.0.0); the bare system python3 has no duckdb (ModuleNotFoundError, probed).
- Caller `derivative-user` holds write-state,exec scopes (minted 2026-11-29). Long queries pass `--timeout` (client default ~30 s).
- Slices/checkpoints land in workspace scratch, per the standing census rule.

## Catalog of record

Published filing-catalog snapshot `4fb77297c5ead34b` (the universe-grain snapshot; the sibling `8a989eb78ba9ef78` is a 99,395-row targeted subset — rejected for universe work in the greenfield 11C draw):

```
<edgar-repo>/.artifacts/filing_catalog/snapshots/4fb77297c5ead34b/
  filing_targets/*.parquet      <- the join relation, 6,941,777 rows
  company_profiles.parquet      <- CIK-side reference, same snapshot
```

DuckDB form: `read_parquet('<snapshot>/filing_targets/*.parquet')` — no database file; the parquet set is the catalog.

## filing_targets schema (DESCRIBE, probed)

| column | type | join role |
|---|---|---|
| source_cik | VARCHAR (zero-padded 10) | CIK |
| accession | VARCHAR (**undashed**, 18 digits, e.g. `000091205702033450`) | accession — normalize dashes before joining to dashed forms |
| form | VARCHAR (raw string, incl. `10-K`, `10-K/A`) | form |
| report_date | VARCHAR ISO date | report period |
| filing_date | VARCHAR ISO date | filing date |
| primary_document, document_path, archive_url | VARCHAR | document identity/location |
| occurrence_id, document_locator_key | VARCHAR | row identity |
| document_path_source, primary_exhibit_like, reported_size, is_xbrl, is_inline_xbrl, is_xbrl_numeric | — | provenance/flags |

## Grain warning (from the 11C draw, 2026-11-12)

One row per document occurrence, not per filing: co-registrant accessions appear once per source CIK. The join dedupes accession-first (distinct filing = distinct accession; `source_cik` is that row's filing source). The 27,389,398-filing universe census is the submissions-baseline count; this snapshot's 6,941,777 rows are its published filing_targets grain — the §0 outputs state which grain each count carries.
