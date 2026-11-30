# CSV draw dedupe form — accession-first (owner point, routed via coordinator, 2026-11-30)

The panel CSV is keyed by (cik, year); one combined / multi-registrant filing
accession serves several CIK keys, so a row-keyed draw issues the same filing
body multiple times. This is a structural duplicate source, distinct from the
issuance-year/report-year keying split.

Standing rule (§0): run-population rows are accession-only; (cik, year) is a
join product, never a row key. Applied to every CSV draw:

- Dedupe and issue reads by ACCESSION first — identity is accession + class + span.
- Read the filing ONCE.
- Expand to its several (cik, fiscal-year) register anchors only at the join/entry leg.

Shared-accession duplicates are never counted as new stock and never re-read.
Binds draws 3-4 and every successor draw. Surge accounting carries issued
stock in accession units; (cik, year) expansion is reported at entry.
