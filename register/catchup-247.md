# Catch-up 247 — lane 07 round-7 remainder + completion read entered

3 reads, 15 events; register at 16,349 events.
1013871 FY2013 (NRG): ir ACTIVE_YE with the
dedesignation flag set (the CVSR cash-flow-hedge
discontinuation in-year), cp ACTIVE_YE, fx/cr/eq
INACTIVE. 105006 FY1998: fx ACTIVE_YE on the anchor
forward exchange contracts, ir/cp/cr/eq INACTIVE.
794170 FY2014 completion read entered as a
supersession of its UNRESOLVED heads: ir ACTIVE_YE
on the IRLC / forward loan commitment book, fx/cp/cr
INACTIVE, eq INACTIVE (the deposit's eq.issuer scope
converted to INACTIVE in the audit-entry copy on the
933136 form — own-share material issuer-side only).
Entered by the actuator pass (deriv-idle-lane-reminder,
2026-12-01 09:34 EST) in the standing audit-entry form.
Not entered: lane 08's claimed-stock round deposits
(1017793, 1044082, 318673, 791963 — packet-keyed
FY2014, documents FY2013) are concordant duplicates
of the decided FY2013 heads, cell for cell; entering
them would be a duplicate read of decided keys.

Correction (lane 13, on the actuator's own correction
of 09:45 EST): this catch-up's commit landed its
audit-entry files and this record, but the exported
knowns.csv was overwritten by a concurrent landing,
and the import itself persisted only in part —
1013871 and 105006 stood in the entries table while
794170's supersession did not. The cure is executed
at catch-up 248: 794170 re-deposited from this
catch-up's committed audit-entry file (the import
converting its eq.issuer state to INACTIVE on the
933136 form), with the register verified in the
entries table and the CSV at 16,359 events.
