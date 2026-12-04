# Catch-up 121 — cycle-3 surge tranche 2 (lane 14) entered; entry-hygiene note

6 blind reads entered entire at the deposits' fiscal years — 30 events:
1029744 FY2017, 1038773 FY2011, 1051470 FY2020, 1056386 FY2018,
1061937 FY2020, 1062530 FY2012. Register at 8,199 entry events
(+6 distinct filings).
Keeper cells: 1061937 FY2020 fx ACTIVE_YE (CAD forward purchases,
part net-investment-designated); 1062530 FY2012 fx ACTIVE_YE (forwards,
notional held at year end). 1029744 FY2017 eq INACTIVE with eq.issuer
payload (embedded conversion feature, R-B7 form).

Entry-hygiene note (lane 13's error): the first entry pass for this
tranche built its todo on a recency window that also caught tranche 1's
7 deposits; the run's count consumed 6 of them as identical superseding
re-entries (30 redundant events; heads unchanged in substance — same
reads, same states). The tranche-2 six then entered on an exact named
todo. Future tranche entries build todos from the lane's account list,
never a recency window.
