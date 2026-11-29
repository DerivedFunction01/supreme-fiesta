# Restart reconcile — boot 42566e59 (VM restart 2026-11-29T22:42:49Z)

Lane 02's seven runs from the coordinator's manifest, dispositioned
once each on the run records themselves (read 22:55–22:59Z).

1. **derivative-efts-counts-nd3** (opal-delta-64, …T220723Z) —
   COMPLETE on its record: exit 0, terminal event complete
   22:52:28Z, last evidence 22:34:12Z, launch_phase launched.
   Collected-pending at this seat: its results dir stands empty —
   the counts pull has not landed, so the nd3 counts (48 leaves)
   are not yet merged or reported. The merge/report is owed from
   the pulled outputs.
2. **derivative-efts-counts-ndl** (local-hp, …T221748Z) —
   COMPLETE on its record: finished 22:44:21Z, exit 0, last
   evidence 22:32:35Z. Its counts (30 leaves) stand venue-side in
   its hp run dir; the readback in the standing form is owed and
   the merge/report rides it.
3. **derivative-efts-hits-c04l** (local-hp, …T143758Z) —
   WRITTEN OFF, standing. This is the written-off record
   resurfacing in the mint, not a live fire: written off in
   RECONCILE-e57cc173 (never launched; record predates the
   fixed-form re-fire) and carried as written off in
   RECONCILE-3112975e item 3. Its record still reads "starting"
   with started_at 14:37:58Z; the fresh last_evidence_at
   (22:32:38Z) is the mint/reconcile read stamp on that record —
   no launch_phase, no exit, no session-side footprint is claimed
   by it. The c04l range itself completed whole under
   …T193016Z (21:10:43Z, Supplement 2 of 3112975e).
4. **derivative-efts-hits-c24l** (local-hp, …T212542Z) —
   COLLECTED: complete 22:36:25Z, exit 0, last evidence
   22:32:40Z. The 1-leaf tranche is done; its hit set lands in
   the export-immediately form.
5. **derivative-efts-hits-c25l** (local-main, …T212511Z) —
   CARRIED, progressing: state running, last evidence
   22:55:34Z (fresh at this read).
6. **derivative-efts-hits-c26l** (local-hp, …T222005Z) —
   CARRIED, progressing: state running, last evidence
   22:58:29Z (fresh at this read).
7. **derivative-efts-hits-c27l** (local-hp, …T213712Z) —
   COLLECTED: complete 22:38:27Z, exit 0, last evidence
   22:32:47Z. The 4-leaf tranche is done; export-immediately
   form as above.

Disposition count: 7 of 7. COMPLETE 4 (nd3, ndl, c24l, c27l —
nd3/ndl with their counts pulls still owed), CARRIED progressing
2 (c25l, c26l), WRITTEN OFF 1 (c04l …T143758Z, standing from
e57cc173).

## Movement in this reconcile

- **c22l fired** on the slots c24l/c27l freed:
  derivative-efts-hits-c22l-20261129T225936Z, local-hp, running,
  caller derivative-user:lane-02 — the last tranche of the
  c-chain is now in flight; every c-range tranche stands fired
  in local form. Running EFTS set: c25l, c26l, c22l.
- **Ping 446c1b31b8d1 (c25-calm, single-run):** its ack stands on
  the ping record (acked_at 2026-11-29T21:25:39Z, verified from
  this seat against the scheduler's own record). Nothing remains
  for it: the run's disposition is RECONCILE-3112975e Supplement 2
  (terminalized failed launch_lost on its record, superseding
  re-drive c25l — item 5 above, progressing).
