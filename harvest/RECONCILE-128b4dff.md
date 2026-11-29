# Restart reconcile — boot 128b4dff (VM restart 2026-11-29T18:42:33Z)

Lane 02's eight orphaned runs from the coordinator's manifest,
dispositioned once each on current session-side state. Overlaps with
the standing manifests 0171108d and e57cc173 are noted per run.

1. **derivative-clone-verify** (opal, …T181855Z) — COLLECTED.
   Wedge-reaped once post-plant (Supplement 2's class), resumed, and
   completed: its collected log reads CLONE VERIFY OK over the planted
   key. With the local-main verification (…T180614Z), the repo-clone
   transport stands verified on both venue classes.
2. **derivative-efts-counts-pnl** (local-main, …T175306Z) — COLLECTED.
   Completed whole; its 19 leaves' counts were read back, merged into
   harvest/efts-counts.json (commit 9647f5b) and reported before this
   manifest arrived. Its stored hits (242,760) stand in its run dir.
3. **derivative-efts-counts-tail** (opal, …T182410Z) — RE-DRIVEN.
   Record stood "starting" through repeated polls after the restart
   (its launch was interrupted by the restart); resumed on opal under
   the same run id with the heartbeat payload staged in its job dir.
4. **derivative-efts-export** (locals) — COLLECTED, superseded in
   flight. The orphaned records are the v1–v3 attempts (torn-seam
   failure, then the 100 MB push wall, then the part-rollover guard
   bug — each named in its turn). The v4 pair (…T190115Z MSI,
   …T190138Z hp) completed with push rc 0 / EXPORT DONE: branches
   export-msi and export-hp stand on origin; store assembly proceeds
   from them.
5. **derivative-efts-hits-c04l** (local-hp) — FAILED → HELD FOR
   RE-DRIVE under the named-cause item. Latest attempt …T165916Z
   failed on the 403 wall (Supplement 1's cause) with checkpointed
   hits standing in its run dir (the …T161800Z attempt's 54,113,585 B
   likewise; the …T143758Z "starting" record was already written off
   in e57cc173 as never launched). Re-drive rides the cured form
   (heartbeat payload, staged) in the bounded c-wave under the
   4-client EFTS cap, gated on the cr1 probe's verdict — which has
   now landed (item 8), so the wave is released.
6. **derivative-efts-hits-c22** (opal, …T180305Z) — RE-DRIVEN under
   the named-cause item. Record stood "starting" through the restart;
   resumed on opal under the same run id with the heartbeat payload.
   Its checkpointed session-side progress stands in its remote out
   dir and the resume continues from it.
7. **derivative-efts-hits-c23** (opal, …T180747Z) — RE-DRIVEN, same
   form and basis as c22.
8. **derivative-efts-hits-cr1** (local-hp, …T171951Z) — COLLECTED.
   **The wall-probe completed rc=0: 486,511 hits stored over the
   12-leaf CR-priority set** (hits.jsonl 159,690,521 B in its run
   dir). The cured payload holds: the probe rode the wall episodes
   out in-job and finished — the resumption form for the held c-wave
   (item 5 and its siblings) is proven on this record.

Disposition count: 8 of 8. COLLECTED 4 (clone-verify, counts-pnl,
export, cr1), RE-DRIVEN 3 (counts-tail, c22, c23), FAILED → held for
re-drive under the named cause 1 (c04l, released by item 8's verdict).

## Supplement (2026-11-29 ~14:15 EST) — two hit sets lost venue-side

Assembling the store from the landed export branches surfaced a loss:
the MSI export's manifest records hits-a and hits-new1 as "NO RUN
DIR", and a session-side listing confirms it — the run dirs for
derivative-efts-hits-a-20261129T065330Z and
derivative-efts-hits-new1-20261129T072341Z no longer exist on
local-main (spec1's dir, from 16:05Z, survives; 456 run dirs remain).
Both jobs completed whole in the morning (~379K and ~502K hits); their
hit sets lived only in those run dirs and were reaped with them
sometime before the first export at 18:04Z — the trim-exposure class:
a payload held only venue-side is not held. Disposition: both ranges
re-drive as hits-only harvests against the merged counts (the counts
and splits stand in the master table, so the re-drive reproduces the
sets deterministically), cured payload, and their exports ride the
next branch once landed. The hp-side sets (hits-b, crypto, new2,
spec2, c02l) exported whole and are unaffected; spec1 and c03l
exported whole from MSI.

## Supplement 2 (2026-11-29 ~14:57 EST) — c22/c23 venue-side read

Read directly under the gap-closure sweep's A4 escalation (its
evidence predated the resumes). c23 (…T180747Z): the resume took —
last_evidence_at advanced to 2026-11-29T19:55:24Z, collected progress
21 cells / 74,960 hits; genuinely progressing on opal. c22
(…T180305Z): STRANDED — resumed flag set, but last_evidence_at frozen
at 2026-11-29T18:03:05Z and no collected progress; the resume never
took session-side. Disposition: c22's range moves to calm-tower-81 as
a cpu twin (c22-calm) under the migration; the opal record stands as
the stranded evidence. Clone-verify on calm completed in the same
window (…T193952Z, CLONE VERIFY OK) — calm's repo transport is
verified like the other classes.

## Supplement 3 (2026-11-29 ~15:12 EST) — sweep re-actuation dispositions

Four records dispositioned on direct venue-side reads:

- **c22 (opal, …T180305Z) — STRANDED** (Supplement 2). Its range
  re-drives as c22-calm on calm-tower-81 (fired; registration in the
  runner's records). The opal record stands as the stranded evidence.
- **counts-tail (opal, …T182410Z) — STRANDED.** Evidence frozen at
  18:24:10Z through two resumes and a direct poll; nothing collected
  session-side. Its counts re-drive in local tranche form
  (derivative-efts-counts-tail-l, running on local-main …T201017Z,
  heartbeat declared) — the counts land from the run dir on
  completion and merge in the ordinary form.
- **c24-calm (calm, …T185556Z) — launch-window casualty, re-resumed.**
  The runner seat's read: its uploads were partial in calm's
  kernel-saturation window and the resume re-sends; re-resumed in
  this movement with the kernel free. If its evidence stays frozen,
  its range follows the local tranche form like c21's.
- **exotic-calm (calm, …T185129Z) — FAILED after launching.** Its
  resume did launch (evidence advanced to 19:37:39Z) and the run
  then failed exit 1 with no collected wrap log — the failure's
  session-side detail is not reachable from the records, stated as
  that limit. Its counts (18 leaves) re-drive in local form
  (derivative-efts-counts-exotic-l, staged) firing when a local EFTS
  slot frees — the locals stand at five EFTS clients against the
  named cap of four with tail-l's fire, so no sixth fire rides until
  one completes.
- c23 (opal) is NOT stranded: evidence 20:07:22Z, counts.json and
  progress collected — progressing under its pre-cure resume.

## Supplement 4 (2026-11-29 ~15:40 EST) — c25-calm / c26-calm stranded

Both calm hits records (…T194450Z, …T195229Z) read venue-side
directly: polls collect nothing, resumes stamp but evidence stays
frozen at launch (19:44:50Z / 19:52:29Z), no progress files — the
launch-lost signature of the c22/tail pair, from calm's saturation
window. Disposition: STRANDED at their records; terminalization
requested from the runner seat with the superseding re-drives named
on the records. Their ranges re-drive FRESH on calm-tower-81 (the
session runs c27-calm and c24-calm fine post-saturation; the fresh
manifests carry the heartbeat declaration). c27-calm runs; tlock-calm
counts are in flight on calm; tail counts re-drive runs on local-main.

## Supplement 5 (2026-11-29 ~15:45 EST) — the calm launch-lost class

c22-calm (…T195805Z) and counts-tlock-calm (…T200431Z) read the same
way as c25/c26-calm: evidence frozen at launch, nothing collected.
Four of the calm wave's launches died in or after the session's
saturation window while others took (plant, clone-verify, c24's
second resume, c27) — the class is concurrent-launch loss on the
session, not payload or venue death: launches fired while other
launches were in flight queued past their bound. Cure at this seat:
calm launches fire SERIALLY — one launch in flight, verified
advancing from its record before the next fires. Dispositions:
c22-calm and tlock-calm STRANDED at their records, terminalization
requested with the pair already in flight (c25/c26-calm); their
ranges re-drive in the serial form — tlock counts (2 leaves) and the
c22 range behind the c25/c26 fresh fires, one at a time. The tlock
counts report owed to lane 13 rides whichever of the serial fires
lands them; the local exotic-l form is the standing fallback if the
serial form also fails.
