# Cycle-3 + batch-2 residue issuance (2026-11-30, from snapshot T223720Z)

Source account: snapshot1.tar.gz sha256 cd8ca90b..., queue-packets.tar.gz
sha256 abbd082d... — rollup over 631 filings x 5 classes: RESIDUE 2,249 /
INACTIVE 857 / ACTIVE_YE 49 stage cells.

Issued into queue/seen-pass1/packets/ (631 packet dirs):
- 577 blind packets (residue-bearing filings) — readers resolve residue cells.
- 54 cycle-3 verification packets (fully stage-resolved filings) — blind
  verification reads against the stage labels; concordant reads enter.

Staging form: 620 dirs already stood in the queue from earlier pool
issuances and were refreshed with the snapshot's guard-checked builds;
11 dirs are new. Stock for all 631 keys is now uniformly the snapshot build.

Split (accession-first; claim form — the population is register-known
excluded; audit-claim where a key proves registered):
- Lane 07 (era commission FY1996-2008 report years): 205 blind + 30
  resolved keys, rounds of 20.
- Lanes 08 / 12 / 14: the remaining 372 blind + 24 resolved keys, in each
  seat's standing claim form.
Manifest: scratch/stream/cycle3/issuance-manifest.json.
