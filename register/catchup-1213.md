# Catch-up 1213 — bulk push: lane 08's 811809_2002 entered; register store format note

Decided filings (heads basis): 6,231 → 6,232.
Registered keys: 6,398. Events: 37,894 → 37,899.
Completion stock: 167 keys (unchanged).
Supply staged / remaining undecided: 1,211 / 1,204.

One key entered by the incremental machinery:
811809_2002 ir ACTIVE_YE dedesignated TRUE,
fx ACTIVE_YE dedesignated TRUE, cp ACTIVE_YE,
cr/eq INACTIVE, whole, lane 08 successor 2's
forty-fourth tranche (its packet guard's
BLOCKED verdict priced false on the body; the
flags stand on the express July 1, 2001
de-designation, the first day of the anchor
year).

Store note: between catch-ups 1212 and 1213
the register store's DuckDB storage format
was converted by a newer DuckDB than the repo
.venv's 1.1.3, which can no longer read it.
Entry at this seat now runs reg.py under a
current DuckDB (2.0.1) from a scratch venv;
the register's contents are unaffected (the
export at this catch-up continues the event
sequence exactly). Every seat running reg.py
from the repo .venv will hit the same read
failure until its interpreter is updated.
