# knowns.csv sync to the Gemini side (transport-fiesta)

The Gemini side explores from ~/workspace/transport-fiesta/
register/knowns.csv. That copy silently staled at the
Nov 29 round-1c state (2,039 events, gold N=1,256) while
the register grew to 4,474 decided — cured 2026-12-02 by
the catch-up 640 sync (sha256 7133c018... on both sides,
transport-fiesta commit e83ddfd).

STANDING FORM (lane 13 owns the carry):
1. Every catch-up landing that changes the decided count
   re-runs the copy in the same movement: cp register/
   knowns.csv to transport-fiesta, sha256 verified equal
   on both sides, committed in transport-fiesta with the
   catch-up number, event count, and decided count in the
   message.
2. No delta intake is analyzed at lane 13 against a
   transport-fiesta copy older than the register state
   the intake claims — the intake path checks the copy's
   hash against the live register first; a stale copy is
   re-synced before the analysis, never analyzed against.
