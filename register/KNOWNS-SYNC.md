# knowns.csv sync to the Gemini side (transport-fiesta)

The Gemini side explores from ~/workspace/transport-fiesta/
register/knowns.csv. That copy silently staled at the
Nov 29 round-1c state (2,039 events, gold N=1,256) while
the register grew to 4,474 decided — cured 2026-12-02 by
the catch-up 640 sync (sha256 7133c018... on both sides,
transport-fiesta commit e83ddfd).

STANDING FORM (lane 13 owns the carry; cadence amended by
the owner 2026-12-02):
1. HOURLY CADENCE — per-catch-up commits are NOT required.
   At least once an hour, lane 13 hash-checks the
   transport-fiesta copy against the live register; only
   when the hashes differ does it re-sync (copy, sha256
   verified equal on both sides) and commit in
   transport-fiesta, carrying the then-current catch-up
   number, event count, and decided count in the message.
   Mechanism: the check rides the 15-minute actuator
   cadence at this seat — each actuator pass measures the
   register's state, and the first pass in any hour whose
   live hash differs from the copy's performs the carry.
   No new cron.
2. INTAKE HASH-CHECK (unchanged) — no delta intake is
   analyzed at lane 13 against a transport-fiesta copy
   older than the register state the intake claims: the
   intake path checks the copy's hash against the live
   register first and re-syncs before the analysis, never
   after. An intake never waits for the hourly pass when
   the copy is stale at intake time.
