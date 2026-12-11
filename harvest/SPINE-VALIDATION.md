# Catalog spine validation — result (lane 02, 2026-11-30)

Priced candidate 2's batch pass, run over the published extracts
(snapshot 4fb77297c5ead34b) through the scheduler route. Bounds per the
price: the spine supplies dates only; the year-keying rule stays the
join's.

Population of this pass: the stream-population CIKs — the union of the
stream queue files (queue*.csv, shards, batch2) = 1,196 CIKs /
1,632 panel firm-years. This is the population the capture and stream
work has actually drawn on; the full panel-key population definition
stands with the register and the reconciliation proper, which this
pass feeds and does not close.

Result: of the 1,196 CIKs, 671 are covered by the catalog and 525 are
not covered at all. Every covered CIK carries report dates — covered
with zero report-date filings: 0. Per-CIK depth (filings, report-date
filings, earliest/latest report date, distinct report years, against
the CIK's panel years) stands in harvest/spine-validation.json.

Reading: for covered CIKs the spine is date-complete — no reportDate
presence gap exists to cure. The reconciliation's open quantity is
coverage (the 525), which is the catalog's known coverage property,
not a spine defect.
