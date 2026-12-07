# IR 0.9/0.9 — Phase 0 freeze of record (register seat)

Findings first. The gold frame stands frozen entire at the plan base: the register at catch-up 1675 (origin/master 6591d454e; knowns.csv sha256 28d70a9c00b6dd3effa4cac41a7f57ce144cc64bdd517cf38243bb9282b18088). The frozen frame file is `register/ir99-frozen-frame-1675.csv` (sha256 efbbad9c7a26c31585151e4eb96ee2c37746f0a4887056eff134001d8592efa4): one row per decided key, 8,671 rows, carrying the key's IR cell (state, dedesignated flag, head accession) and its era. The live register has since advanced to catch-up 1676 (8,700 decided); the frozen frame does not move with it — later entries are Phase 1+ population, never frame amendments. The threshold freeze and the scoring harness are the finalized seat's Phase 0 half; this record is the yardstick's register half.

## The frozen population

- Decided keys: 8,671. IR cells by state: ACTIVE_YE 2,153 · INACTIVE 6,310 · EXITED_YE 208. Dedesignated TRUE: 74 cells (58 over ACTIVE_YE, 15 over EXITED_YE, 1 over INACTIVE).
- Per era (era by fiscal year — pre133 ≤2000, fas133 2001–2008, fas161 2009–2012, offsetting 2013–2016, asu2017 ≥2017): pre133 1,770 (506 / 1,231 / 33) · fas133 1,837 (596 / 1,196 / 45) · fas161 1,617 (258 / 1,310 / 49) · offsetting 1,215 (299 / 883 / 33) · asu2017 2,232 (494 / 1,690 / 48), each triple ACTIVE_YE / INACTIVE / EXITED_YE.

## Reconciliation against the plan's starting figures — named, not smoothed

The plan's starting line (P .8992 / R .5562 parity pooled at threshold 0.5) and its frame figures (1,932 full-frame ACTIVE_YE cells; 1,768 reachable; 164 no-body; 44 stub; 64 dedesignated cells) were measured on the classifier scoring account's population, and they do not reproduce on the frozen frame entire: the register's full-frame ACTIVE_YE count is 2,153 and its dedesignated count is 74. The frozen frame governs as the plan's yardstick population; the scoring account's figures stand as measurements over its reachable subset. The finalized seat's Phase 0 act reconciles its scoring population against this frame cell-for-cell and names the subset's boundary on its own face; recall reports against both denominators until Phase 1 closes, per the plan.

## Phase 1 register-side standing

The no-body and stub populations are capture defects, not evidence. Their register-side identification stands on the frame's face by accession and coverage: keys whose decided IR cells rest on partial-coverage reads and the named-failure/paper population are the Phase 1 capture list's register half; lane 02's census re-measures reachability against the store, and the ceiling, when measured, is named on this record by amendment — the frame itself never re-opens.
