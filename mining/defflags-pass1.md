# Definitional-frame flag emit — pass 1 (lane 03)

## Findings

- The emit is landed and verified. Over both fixture stores
  (914 distinct accessions; 937 cases rows): **150,754
  instrument sentences** on the distinct-accession basis, of
  which **1,580 definitional** under acct-cik's
  DEFINITION_INDICATORS run unmodified. **5 (accession × class)
  cells are definition-only** — every instrument sentence
  definitional — all pre-2001: 0000317187-98-000004 (cp, cr),
  0000912057-99-001712 (cr), 0000950144-97-013535 (cp, cr).
  Definitional share is thin everywhere (1,580 / 150,754 ≈
  1.0%); the frame is a rare manner signal, as the pricing
  spec's form (2) assumed.
- Per store × class (distinct-accession basis;
  instrument / definitional sentences): pre-2001 — ir
  9,930/132, fx 21,179/467, cp 10,066/94, cr 5,474/74, eq
  32,741/601; post-2001 — ir 7,279/24, fx 17,248/48, cp
  10,741/43, cr 5,761/19, eq 30,335/78. The pre-2001 store
  carries nearly all definitional mass (1,368 of 1,580).
- **Store duplication, named for joiners:** the pre-2001
  store's `cases` table holds duplicate rows for 8 accessions
  (23 extra rows; multiplicities 2–6). The instrument
  iterates cases rows as stored, so the emit's raw rows
  repeat those accessions identically (raw totals: 159,262
  span rows, 1,722 definitional — the summary file's basis).
  Lane 14's join dedupes identical span rows on
  (accession, class, sent_start, sent_end); the
  distinct-accession figures above are the priced basis.

## Emit (records of record)

- `mining/defflags-spans.jsonl` — one row per instrument
  sentence: store, accession, risk_class, sent_start,
  sent_end (character offsets into the store body_text —
  `kmeans_extract.body_text`, i.e. `mine_full.html_to_text`
  over the decompressed blob), is_definitional,
  instrument_term. 159,262 rows, sha256
  170e27295bb2594a3deecbfd8876efd74f8398265eec3ba2c1299a7f1e4f351e.
- `mining/defflags-flags.jsonl` — per (accession, class):
  n_instrument_sentences, n_definitional_sentences,
  definitional_share, definition_only. 4,685 rows, sha256
  1cc2763571a906452a467c1835c612cbd2c8e48a086a9edd3cc05283da50ad00.
- `mining/defflags-summary.json` — the run's own summary
  (detector identity, refer.py sha256
  6126cc5cdfa5f27c71efb8480bcfc6d00c6de3f8156585735b3225cc5277a681,
  anchor sets, per-store db sha256 and counts on the
  cases-row basis), sha256
  c01c16eb7365fc2e365c966dc01368527d21c7d4eafccc972a38b50dd9461c22.
- Instrument: `mining/definitional_flags.py` (committed with
  this pass; detector imported unmodified, never copied).
  Store hashes: pre2001 f2ce82b5…, post2001 9709ae24….

## Verification

Pulled outputs hash-match the run record's pulled entries
exactly; flags and spans cross-check both ways (raw
instrument and definitional sums agree: 159,262 / 1,722);
every span satisfies 0 ≤ sent_start < sent_end; the only
flags/spans divergence is the named cases-row duplication.

## Run chain

Settled run: `deriv-mining-defflags-20261203T052552Z` on
local-main (msi-hx18), caller derivative-user:lane-03,
exit 0, ran-green, instrument wall 62.5 s. Two predecessor
attempts stand terminal-failed on their records:
005856Z (run.sh addressed the var/ staging tree; uploads
stage flat) and 031821Z (launcher died before the launch
landed — verdicted launch-lost at the 121-minute stale
threshold; its resume then ran and died on local-main's
system python3 lacking numpy/zstandard). The settled run's
run.sh (v3, sealed sha256 949c8b55…) keeps v2's flat layout
and byte-verbatim defs re-assembly and runs the instrument
under a job-local uv venv (numpy, zstandard) — the venue's
standing form.
