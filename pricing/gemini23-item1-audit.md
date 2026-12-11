# Gemini package 23, item (1) — register-data claim AUDITED, discharged

The claim: knowns.csv read in file order carries stale/superseded
labels; resolving by (resolution_date, resolving_lane)
last-write-wins on (cik, fiscal_year, risk_class) changes 407
labels and cuts hp=0 misses (IR 18->11, CP 29->3 in its runs).
The resolver was read from the package's own code
(clean_dataset_audit_and_run.py, load_clean_knowns): a stable
sort of all rows by (resolution_date, resolving_lane) ascending,
last per key wins. Its docstring claims it respects supersedes;
the code never reads the supersedes column — the sort is the
whole resolver.

Audit on the register of record (knowns.csv, 11,394 events,
9,215 distinct keys), both resolutions computed at lane 13:
- Label differences between the file-order head and the
  Gemini-sort head: 31 — not 407. The 407 figure is
  unreproducible on the register of record; it was measured on
  the package's own working copy (its ROOT points at a different
  repo tree).
- All 31 differences have one shape: the Gemini winner is an
  UNRESOLVED event (the R-B4 document-set-limit and
  delegating-primary forms, plus plain UNRESOLVED) and the
  file-order head is the DECIDED read that superseded it
  (ACTIVE_YE / INACTIVE / EXITED_YE). In 31 of 31 the file-order
  head is the later-entered event, and every differing key
  carries a supersedes-marked event.
- Every adjudicated head checked resolves identically under
  both (1284812 FY2009 fx EXITED_YE; 1035748 FY2008 ir ACTIVE_YE
  / cr INACTIVE; 62709 FY2023 fx INACTIVE; 912595 FY2022 eq
  ACTIVE_YE; 934550 FY2002 fx dedesignated true; 55698 FY2002
  fx INACTIVE; 93384 FY2006 fx INACTIVE).

Disposition: the claim inverts. File order in knowns.csv IS the
register's supersession semantics — the export writes events in
entry order, and entry order is the supersession sequence
(a superseding read is entered when it lands, whatever date the
reader resolved it on; resolution_date records the reader's
resolution, and resolving_lane is an attribution field, not an
ordering). The (date, lane) sort flattens that sequence and
resurrects 31 superseded UNRESOLVED labels over their decided
heads: the package's "clean" labels are the stale ones, on the
register of record, in the direction opposite to its claim. No
register hygiene defect stands. Item (1) is discharged with the
reason named; nothing in the register is touched.
