# Stale-price re-test — re-run accounts (lane 03, 2026-12-04)

Findings first: the stale-price re-test queue is complete
entire. Every fragment re-priced on the register staged at
fire time (knowns.csv staged 11:42Z, sha256 f051c2f8…,
35,875 register cells against the stale outputs' 30,030);
no fragment's verdict is carried from its stale run. The
register has advanced again since the fires (head a2edf8938,
knowns sha 554353c7… at 12:43Z) — stage-at-fire-time was
satisfied by every fire, and no re-fire stands owed on that
account.

## Fragments landed (re-run outputs deposited in mining/)

- **chain** — run `derivative-mining-rating-chain-20261204T114349Z`
  (azure), collected 12:27:26Z. `mining/rating-chain.json`
  (92,774 B; 35,875 cells; 5 leaves) supersedes the stale
  30,030-cell output. Named: the banked set holds
  rating-chain.json only — the declared result/wrap-log do
  not stand in its results dir; the record reads
  complete / exit 0 / collected.
- **beacon-b** — run T121319Z (local-main), collected
  12:18:28Z. `mining/rating-beacon-b.json` (453,109 B;
  35,875 cells; 24 leaves); hash differs from the stale
  output — a genuine re-price.
- **entryverb-b** — run T121506Z, collected 12:20:18Z.
  `mining/rating-entryverb-b.json` (35,875 cells; the
  banked hit set still rates the one leaf it carries).
- **gtrev2a** — run T120843Z (azure), collected 12:29:38Z,
  all three outputs pulled. `mining/rating-gtrev2a.json`
  (35,875 cells; 93 leaves; wrap log: inversions 32,
  clusters 91).
- **A6 basis** — the pair completes the 30-leaf matrix,
  all five classes priced: a6-azure T120916Z (collected
  12:32:24Z) — cr pooled, eq shrunk400; a6-local T121629Z
  (collected 12:21:19Z) — ir, fx, cp all pooled. Deposited
  as `mining/a6-azure-retest.json` / `mining/a6-local-retest.json`.
  The re-test confirms the A6 verdict's shape on the current
  basis: pooled carries four classes outright; eq's winner
  remains the k=400 shrunk mixture, as in the original grid.
- **pre2001 pass-3** — run T121656Z, collected 12:22:36Z,
  all three outputs pulled and deposited
  (`mining/pre2001-pass3.json` + verbs/glue companions
  already of record); all three hashes differ from the
  Dec-3 stale run — a genuine re-price, not a copy. Named:
  the spec's store binding f2ce82b5… was not independently
  re-verified by name; the re-run's evidence is its changed
  outputs against current knowns.

## Fire history (of record, not re-fired)

The predecessor census staged the register once at 11:42Z
into all four rating/a6 staging dirs and fired in filed
order across both venues; four first attempts died in the
same second (12:10:31Z) on one forwarder flap and their
retries (12:13–12:16Z) all succeeded. Hit sets verify
against the spec's hashes on uncompressed content
(chain-a 82e50970…, chain-b 290e0ed0…, beacon-b ad4c5bdb…
at exactly 77,012,433 B, entryverb-b 24d554e1…,
gtrev2a1 2167858e…, gtrev2a2 94411c44…); the staged .gz
files are faithful compressions of those sets.
