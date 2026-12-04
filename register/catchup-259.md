# Catch-up 259 — lane 14 tranche 13 entered entire; register store recovered

8 reads, 40 events; register at 16,789 events.
Decided filings 2,462. One keeper, one payload.
1076939 FY2010: eq ACTIVE_YE — 309,100 warrants
reclassified from equity to derivative liability
on the January 1, 2009 ASC 815-40 adoption and
revalued through earnings in-year (R-B2 v3 on the
filer's own classification). 1015383: issued
warrants ride as eq.issuer payload beside a
no-bifurcation determination on its converts.
1055726's extinguished Bonds derivative liability
is the embedded-feature exit form, no payload;
1096325's swaps settled in fiscal 2012.
STORE RECOVERY (the entry delay on this and the
next two catch-ups): the actuator's 10:19 EST
pass raced its own collect against catch-ups
257/258 and its reg.py import was killed at its
timeout, leaving the DuckDB store partial (13,025
of 16,749 events, then 4,430 after a further
killed import — the import's row-by-row inserts
run at ~22 rows/sec on this filesystem, so a
16,749-row rebuild cannot finish inside a pass
window). The store was rebuilt at this seat in
one transaction from knowns.csv (the source of
truth, whole at HEAD throughout): bulk CSV load
with entry_id in file order, claims copied entire
(185 rows), and verification by full head
equality against a Python-side computation from
the CSV — all 12,355 heads equal, 2,454 decided
filings reproduced exactly. The partial files are
kept at scratch/stream/store-recovery-20261201/.
Standing consequence: reg.py import is not a
viable recovery path at this register size in
this environment; the bulk-load form is. The
actuator's collect step should not run imports
concurrent with this seat's catch-ups.
