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

## Supplement 2 (2026-11-29 ~16:35 EST) — successor seat: c25 terminalized, first local fires verified, calm launch-death cause named

- **c25-calm …T204217Z — TERMINALIZED failed launch_lost on its
  record.** The record's terminal text verifies the footprint absent
  session-side (uploads only in its run dir, no out dir, no live
  process; session wedged since ~20:19Z) and names the superseding
  re-drive on the record itself: derivative-efts-hits-c25l, local
  tranche form. Item 1 of the succession commission is discharged on
  venue-side evidence, not on the request.
- **First serial fires launched and verified at the manifest.**
  tlock-l completed 20:57:17Z and c04l completed 21:10:43Z, freeing
  two slots under the cap of 4. derivative-efts-hits-c25l fired
  21:25:11Z on local-main (msi-hx18) and derivative-efts-hits-c24l
  fired 21:25:42Z on local-hp (hp-envy), both state running, caller
  derivative-user:lane-02. Each job's manifest (job.json) carries
  the heartbeat declaration ("heartbeat": "efts-heartbeat.json"),
  read directly at this seat; leaf counts match the staged tranches
  (c25l 8 leaves, c24l 1 leaf). Running set at this account:
  tail-l, exotic-l, c25l, c24l — cap 4 full. The remaining staged
  tranches (c27l 4 leaves, c26l 14, c22l 16) each carry the same
  heartbeat declaration in their manifests and fire in the order
  c27l, c26l, c22l as slots free, ahead of the c01l/c05l–c15l
  remainders. tlock-l's 2-leaf counts and c04l's hit set land from
  their venue run dirs in the export-immediately form.
- **Cause of the calm launch deaths, named from the records' own
  failure text.** Five consecutive launch-phase deaths on
  calm-tower-81 — c22-calm (…T195805Z), c24-calm (…T185556Z),
  c25-calm (both …T194450Z and …T204217Z), c26-calm (…T195229Z),
  counts-tlock-calm (…T200431Z) — share one signature in their
  terminal text: the record froze in the upload/launch phase with
  last_evidence_at at started_at, the in-session read verifies no
  footprint (no run dir or uploads only, no out dir, no live
  process), and the lane's resume/poll attempts timed out against
  the session's saturated kernel. None reached payload execution;
  no EFTS error, no payload traceback, and no collected output
  exists on any of the five. c24-calm is the boundary case: it
  advanced to launching and failed exit 1 at 20:19:41Z, the moment
  the session's reads wedge (c27-calm failed in the same minute,
  20:19:53Z). Verdict: **session-side launch loss on calm-tower-81 —
  launches queued against a kernel saturated past the launch exec's
  client bound never landed, and the session has read wedged since
  ~20:19Z** — the runner seat's machinery observation is consistent
  with every record's text and is adopted as the mechanism. The
  payload is excluded as cause: the identical cured payload
  completes cleanly on both locals (c21l, new1, cr1, c04l, tlock-l).
  Standing consequence, already in force: no further lane-02 fires
  ride calm until its state changes; the c-ranges complete in local
  tranche form.

## Supplement 3 (2026-11-29 ~17:25 EST) — exotic and tail counts closed, c26l fired, NEAR supply complete

- **Exotic counts MERGED** (exotic-l complete 21:23:25Z; readback
  …T214314Z sha-verified): 18 leaves, 1,350 cells, sum 70,418 into
  the master (commit d28f66b) — 285 leaves, 22,206 cells.
- **Tail counts VERIFIED, no merge owed.** tail-l completed
  21:40:56Z; its readback (…T222240Z, sha-verified, 44 leaves) is
  byte-identical to the counts already standing in the master for
  every one of the 44 leaves — the tail family was merged by the
  earlier route, and this readback is its verification, not a
  second merge. With tlock's identical verification (Supplement 2),
  the counts phase of the merged table is closed: every leaf in
  the 285-leaf master carries counts.
- **c26l FIRED** in the slot tail-l freed:
  derivative-efts-hits-c26l-20261129T222005Z, local-hp, running,
  caller derivative-user:lane-02, heartbeat declaration in its
  manifest. Running set: c25l, c24l, c27l, c26l (cap 4). c22l is
  the last tranche in the chain and fires on the next free slot.
- **NEAR supply complete.** Lane 05's FX prefix extension landed
  (58621b0: 131 CSV rows; fxstmt tier NEAR20 P .875 post-2001,
  we + enter-into P 1.0; era-bound, pre-2001 FX leaves ride the
  notional/fair-value anchors) — the substitution note falls away
  and all five classes build on landed prefixed families. The
  class lanes have built the NEAR vocabulary into build_leaves.py
  (battery 433 leaves; the nd/ndv families stand at provenance
  (a)); lane 02's remaining NEAR act is the counts-first fire over
  that vocabulary behind c22l, hits after the counts report.

## Correction (2026-11-29 ~19:30 EST) — c04l …T143758Z footprint

Item 3's "never launched" is corrected on the runner seat's
verification read: the run dir on local-hp is NOT absent — it stands
with a partial harvest (hits.jsonl 11,075,584 B, counts.json 28,287 B,
leaves.json, run.sh, tmp/), no exit file, and no live process (a /proc
cwd/fd scan). The record never took a launch stamp (no remote_out, no
root_pid): the tree died unstamped after producing ~11 MB. The
disposition is unaffected — written off, the range complete under
…T193016Z — and the record's terminal text names the partial harvest
as it stands. The same correction applies to the "never launched"
line in RECONCILE-e57cc173's c04l row.
