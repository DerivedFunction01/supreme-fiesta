# Catch-up 277 — lane 07 round 13 entered; store incident #3

8 reads, 40 events; register at 17,464 events
with catch-up 278. Decided filings 2,583.
Nine keeper cells: 1000228 fx + eq ACTIVE (the
TRS's LIBOR leg grounds no ir — payment measure
only, R-B1); 1001115 fx ACTIVE (the late-entered
never-designated CAN$ forward, caught on Note 4's
fair-value table alone); 100122 ir + cp ACTIVE
(the second SIFMA swap's September 2014 maturity
is maturity, not dedesignation); 1002517 fx + eq
ACTIVE (the security price guarantees ground eq
on the R-B10 entered side — bilateral contracts
the filing states would not be equity instruments
if freestanding, liability-carried); 1005210 cp
ACTIVE with NPNS forwards scoped out (R-B9);
1011509 cp EXITED (the bifurcated Velardeña
lease derivative, classed cp by underlying under
R-B7, extinguished on the lease's November 2020
termination). 1009356 entered under FY2014 on
its designation; (1009356, 2015) stands as the
named gap.
STORE INCIDENT #3 (2026-12-01 ~12:04–12:13 EST):
the actuator's pass ran reg.py import a third
time — the live store was found truncated to an
11,136-row import prefix with a 15 MB WAL, and
this seat's own export, reading the partial
store mid-import, overwrote the working
knowns.csv with 11,136 events. HEAD's CSV was
untouched. Recovery at this seat by the
bulk-load form: store rebuilt from HEAD's
knowns.csv (17,419 events, catch-up 276 state),
verified byte-equal against the file-order
ground truth (12,980 heads, zero mismatches);
claims carried as the union of the as-found
store (176) and the incident-#2 recovery set
(194) = 203. As-found and displaced files
preserved at scratch/stream/store-recovery-
20261201c/. The import must come out of the
actuator's body — three strikes stand.
Three deposits were refused on first entry for
features carried as a string or list rather
than a dict of strings (lane 07's authoring
form); normalized at intake and entered — the
intake builder now normalizes every features
shape.
