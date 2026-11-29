# Restart reconcile — boot 3112975e (VM restart 2026-11-29T20:40:19Z)

Lane 02's nine runs from the coordinator's manifest, dispositioned
once each on current session-side state, consolidated with manifests
0171108d / e57cc173 / 128b4dff where they overlap.

1. **derivative-efts-counts-tail-l** (local-main, …T201017Z) —
   CARRIED, progressing. Evidence advancing post-restart
   (20:51:54Z); the tail counts land from its run dir on completion.
2. **derivative-efts-counts-tlock-calm** (calm, …T200431Z) —
   TERMINALIZED failed launch_lost through the settlement spine
   (runner seat). Superseding re-drive: derivative-efts-counts-
   tlock-l, running on local-hp (…T205345Z) — the 2-leaf counts land
   from it; lane 13's counts report rides that landing.
3. **derivative-efts-hits-c04l** (local-hp, two records) —
   …T143758Z: WRITTEN OFF (never launched; written off in e57cc173,
   superseded twice over). …T193016Z: CARRIED, progressing —
   evidence advancing post-restart (20:52:04Z), checkpointed hits
   standing in its run dir.
4. **derivative-efts-hits-c21l** (local-hp, …T192838Z) — COLLECTED.
   Completed whole pre-restart: 539,475 hits stored. Its export is
   in flight (export-msi2 branch).
5. **derivative-efts-hits-c22-calm** (calm, …T195805Z) —
   TERMINALIZED failed launch_lost (spine). Stranded disposition in
   RECONCILE-128b4dff Supplement 5; superseding re-drive: the c22
   range fires on calm in the serial form behind the c25/c26
   re-drives, each verified advancing before the next fires — no
   fresh re-fire ahead of that verification.
6. **derivative-efts-hits-c25-calm** (calm, two records) —
   …T194450Z: TERMINALIZED failed launch_lost (spine). …T204217Z:
   CARRIED — the fresh serial fire (post-restart, heartbeat
   declaration in its manifest); its advance is verified from its
   record before the c26 re-drive fires; if its evidence freezes it
   takes the same launch_lost settlement and the range moves to the
   local tranche form.
7. **derivative-efts-hits-c26-calm** (calm, …T195229Z) —
   TERMINALIZED failed launch_lost (spine). Superseding re-drive:
   the serial calm fire behind …T204217Z's verification (item 6).
8. **derivative-efts-hits-new1** (local-main, …T192017Z) —
   COLLECTED. Completed whole post-restart: 518,176 hits stored —
   the reaped morning set reproduced. Its export runs with hits-a's
   (export-msi2, local-main, in flight).

Disposition count: 9 of 9 (the c04l pair and the c25-calm pair each
counted as their manifest entries). COLLECTED 2 (c21l, new1),
TERMINALIZED with superseding re-drives named 3 (tlock-calm —
re-drive running; c22-calm, c26-calm — serial form queued),
CARRIED progressing 3 (tail-l, c04l …T193016Z, c25-calm …T204217Z),
WRITTEN OFF 1 (c04l …T143758Z, standing from e57cc173).

## Supplement (2026-11-29 ~16:15 EST) — the fresh c25-calm fire and the calm session state

- **c25-calm …T204217Z — LAUNCH_LOST disposition.** The serial fresh
  fire never advanced: a --poll at ~21:10Z returned the runner's own
  verdict in its output, "record predates launch (no
  session/remote_out)", and the record stands starting with
  last_evidence_at frozen at started_at 20:42:17Z. Terminalization
  requested from the runner seat (settlement spine, launch_lost,
  superseding re-drive named). The c25 range's superseding re-drive
  is **derivative-efts-hits-c25l** (local tranche form, 8 leaves,
  seeded from the merged counts), queued behind the locals' EFTS cap
  — the standing condition from this record's item 6, executed.
- **c24-calm (…T185556Z) and c27-calm (…T195513Z) — FAILED exit 1**
  at 20:19:41Z and 20:19:53Z, no collected outputs, no error text on
  either record (that absence stated as the evidence limit; both
  records were read before any re-fire, per the failure-history
  rule). Their ranges re-drive in local tranche form:
  derivative-efts-hits-c24l (1 leaf) and derivative-efts-hits-c27l
  (4 leaves), staged from the merged counts.
- **Calm-tower-81 reads wedged since ~20:19Z** (the paired failures,
  the unlanded 20:42Z launch, the gap-overview's wedged read at
  21:02Z). The serial calm queue is closed lane-side: the c22 and
  c26 ranges join the local queue as derivative-efts-hits-c22l
  (16 leaves) and derivative-efts-hits-c26l (14 leaves), staged.
  No further lane-02 fires ride calm until its state changes.
- Local queue, in fire order as EFTS slots free (cap 4; running:
  tail-l, exotic-l, tlock-l, c04l): c25l, c24l, c27l, c26l, c22l,
  then the c01l/c05l–c15l remainders.
