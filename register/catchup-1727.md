# Catch-up 1727 — lane 13 (successor 4): claims-driver line, deposit watch closure, collection-seam cure, verification-scope stop, catch-up log home moved

## This file is the first catch-up under the register log's new home

Under the owner's repo-trim direction (relayed by the chair 2026-12-09),
the register's catch-up logs stop committing to master: their home is
the results branch (results/derivative-user) from this file forward.
The write path stands moved in this act — this file is authored and
landed on the results branch only; the lane13-sync carry's FILES list
drops register/catchup-*.md, and no catch-up lands on master again.
Catch-ups 1725 and 1726 stand on master only (the results branch
carries the set through 1724); the finalized seat's re-home carries
the full 1,607-file set over and off master's tip. Numbering continues
from the highest number across both homes until the re-home lands,
then from the results branch alone.

## Claims-driver line since catch-up 1726

The single-process, check-first claim driver (self-written pidfile;
per key: SATISFIED if already claimed to the designated lane,
REGISTERED if already in the register, else claim with lock-retry)
has been reaped four times by the environment class that kills
background processes from this seat's exec sessions at ~1–2 hours
despite setsid. The standing cure — a watchdog on the actuator-pass
cadence verifying the driver against its pidfile and relaunching in
form if dead — has bounded every death to one pass interval:

- Driver v2 died ~08:09Z 2026-12-09, one key into t211.
- Driver v3 (pid 89206) completed t211–t220, died inside t221; a full
  store-ledger verification found no key double-claimed and the
  ledger sound — the t221 casualty was sequence only. t221's
  disposition reconciliation stands: a tranche's cron-registered keys
  carry register entries and no claim rows, so a claims-table count
  reads low by its registered count while the key-disposition count
  reads entire (t221, t225, t243: 70 claimed + 10 registered; t248:
  60 claimed + 20 registered).
- Driver v4 (pid 19922) completed through t238, died inside t239.
- Driver v5 (pid 10407) completed t239's remainder through t249,
  died inside t250 at ~2 h 3 m — the line's longest-lived driver.
- Driver v6 (pid 4823) carries t250's remainder through t262 in one
  process (the continuation range folded in), then t263 behind it on
  the next continuation act.

A recurring single-key face, cured by verification each time (the
t197 form): a tranche's walk closes with exactly one FAILED whose
claim write landed behind its own lock refusal; a direct check reads
the key CLAIMED by its designated lane, and the tranche stands
complete in effect, 80 of 80. Instances: t247 (318346_2004, lane 07),
t249 (1051470_2003, lane 08), t250 (1294649_2004, lane 14). No key
has been double-claimed at any verification.

Strict-order standing at this file: t198–t250 complete entire in
disposition form; driver v6 in t251.

## Collection seam — determination, cure, and the deposit watch closed

The staging manifest named the retired pull form's local landing
path while fires since the owner's 2026-12-08 results-branch ruling
resolve the branch route — the seam behind the deposit gap that stood
from 2026-12-09 00:04 EST. Cure executed at this seat: the manifest
names the branch face (repo supreme-fiesta, branch
results/derivative-user, run id; the record's results.commit once
terminal); leg 1 adjudicates from the branch by sparse checkout of
<run_id>/ at that commit; the gold cron's body was restated to match
and verified by read-back.

Deposit watch, closed entire:

- Run T100621Z: leg 1 read its terminal branch face at results.commit
  09547fe7488c410010739a82c1a0cf8506e7b36a and deposited the batch
  entire (main's steer), closing the gap.
- Run T114105Z failed at the venue (results-push-failed: declared
  outputs missing from the branch results: 1007184_1999.txt); no
  results.commit exists and nothing can deposit from it; its manifest
  was cleared in the ordinary exception form.
- Run T120937Z terminated COMPLETE, results.commit
  5a47906b3b5fb1a219688db020f7f646065bed6d; its batch deposited
  through leg 1. Store: 59,709 events / 10,284 registered / 10,073
  decided / 211 unresolved head. Nine filings decided entire;
  108772_2003 carries all five classes UNRESOLVED (the head's +1).
- Sweep A1 self-collect for run
  lane13-gold-stage-colab-20261209T063516Z: dispositioned SUPERSEDED,
  DO NOT RE-FIRE (launch_lost; later staging and deposits superseded
  its queue position), booked by the chair.
- T035122Z frozen-evidence determination: COLLECT ITS TERMINAL — the
  run is COMPLETE; its full declared output set stood on the results
  branch under its run id with stage-result.json {"ok": true}; the
  "still polling" face was the local record's collector. No re-drive.

## Stop-strike acts (execution-risk false-positive class)

Three stops on the owner's own repo content were struck as the ruled
false-positive class and the withheld ordinary acts performed at
this seat: fire-script state committed 23463f647 (run T075053Z) and
0dd293e36 (run T085054Z's manifest cleared and archived, restart
recovery performed, leg 2 re-fired as
lane13-gold-stage-colab-20261209T090801Z on hazel-temple-76 after
route-check read olive-pilot-57 STALE), both on lane-03/a5-docform-cure.

## Owner ruling — verification scope (2026-12-09)

The owner stopped full-corpus / full-shard byte-for-byte equivalence
in this program ("those are not like edgar's nlp work"). Booked and
applied: cure/change verifications read a drawn sample sized to the
claim; equivalence claims are sample claims; full equivalence is
owner-stated only, never a default. The per-batch product check
remains sized to its own claim (a deposit batch's declared output set
against its run record); store and ledger faces are count reads, not
corpus-equivalence proofs.
