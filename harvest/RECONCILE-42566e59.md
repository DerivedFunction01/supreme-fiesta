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

## Supplement — idle-venue placements (owner ruling 2026-11-29 ~18:20 EST, gap class 8)

Placed in the same pass, coordinated through the coordinator
chat so no other seat double-places the wave. The staffable work
was the NEAR counts remainder: 47 distinct uncounted leaves of
the 125-leaf nd union (nd3 48 + ndl 30 complete; nd …T215248Z and
nd2 …T220201Z terminalized launch_lost in the concurrent-launch
class, so both re-drives fired serially, each verified advancing
before the next).

- **opal-delta-64 — PLACED.** derivative-efts-counts-nd re-drive
  (…T232154Z, 46 leaves): launch verified from its record —
  launch_phase launched, last evidence advanced to 23:26:22Z,
  state polling on opal-delta-64. Opal is no longer idle.
- **calm-tower-81 — ATTEMPTED, FAILED, named.**
  derivative-efts-counts-nd2 (…T232654Z), pinned --session
  calm-tower-81, failed at the pin: the record's error is
  pin-unavailable — "named session is shape cpu, not
  cpu-highram". Every lane-02 Colab job in the current wave is
  cpu-highram shape (counts-nd/nd2/nd3 and the hits c-jobs alike),
  so no staffable lane-02 placement can pin to calm as the
  session stands; the failure is a shape mismatch at the pin,
  not a launch loss and not the session's wedge. The attempt and
  its named failure are the class-8 discharge for calm at this
  seat; a cpu-shape session or a cpu-shape job form is the
  runner/programme side's to supply.
- **Fallback fired as pre-declared:** the nd2 range in local
  form — derivative-efts-counts-nd2l (…T232921Z, 37 leaves,
  local-main, running) in the free fourth EFTS slot. Running
  EFTS set: c25l, c26l, c22l, nd2l, plus counts-nd on opal.

## Supplement 2 — the coordinator's placement directive (2026-11-29 ~18:31 EST), executed and named by run id

- **c01 in Colab form on opal — ATTEMPTED, launch lost in
  progress.** derivative-efts-hits-c01-20261129T233227Z: record
  frozen at launch_phase uploading, last_evidence_at at
  started_at 23:32:27Z; a --poll returned "record predates
  launch" and a --resume attempt ran its full bound without the
  record advancing. Named here as a launch loss in the standing
  class, terminalization via the runner seat's spine; the c01
  range's working fire is the local remainder below.
- **c05 on calm — ATTEMPTED, FAILED at the pin, named.**
  derivative-efts-hits-c05-20261129T233924Z: failed
  pin-unavailable, "named session is shape cpu, not
  cpu-highram" — the same named failure as counts-nd2
  (…T232654Z). Calm's lease record pulses ok (last_pulse_result
  ok in the pin's own record); the block is the shape, and every
  lane-02 Colab job is cpu-highram. Two attempts in this
  movement, both named — calm's discharge under the ruling.
- **Opal liveness, read not assumed:** opal's original deadline
  (23:06:11Z) has passed; counts-nd launched on it after the
  deadline and advanced once (launched, evidence 23:26:22Z) and
  c01's launch then froze — and a 240 s --poll of counts-nd at
  ~23:47Z returned no fresh read inside its bound. Opal's state
  at this account: launched work standing, fresh evidence not
  obtainable in the poll bound; stated as that limit, in neither
  direction.
- **c25l completed** 23:18:21Z in the same window; the freed
  local slot took the c01 remainder in local tranche form:
  derivative-efts-hits-c01l-20261129T234624Z, local-main,
  running (resumes from the predecessor's checkpointed cells).
- **ndl pull LANDED and merged.** Readback
  derivative-efts-counts-ndl-readback-20261129T234840Z,
  sha-verified: 30 leaves, no overlap with the master, sum
  1,060 — merged into harvest/efts-counts.json + CSV, provenance
  rebuilt (285 (b) / 64 (b,c) / 84 (a) over the 433-leaf
  battery). **nd3 pull still owed:** its results dir stands
  empty at this read; the pull is re-driven until the counts
  land, and the merge follows in the same form.
- Still running at this account: c26l, c22l, nd2l (locals),
  counts-nd (opal, as above), c01l (local). The c05l–c15l
  remainder tranches place in Colab form behind counts-nd's
  resolution on opal — serial launches only, each verified
  advancing — or in local form as slots free; they are not
  stacked concurrently on opal after this movement's c01
  evidence.

## Supplement 3 — c04l …T143758Z ground state (gap-closure sweep A4 re-actuation, 2026-11-29 19:07 EST pass)

Named finding, from the run record read direct at this seat:
**the job tree never existed — nothing ended it.** The record
(derivative-efts-hits-c04l-20261129T143758Z, target hp-envy)
carries state "starting", launch_phase null, no root pid, no
exit — it is the mint artifact of the pre-fix 14:37Z fire,
written off in RECONCILE-e57cc173 (footprint verified absent
then: no run dir, no out dir, no process) and carried written
off in RECONCILE-3112975e item 3 and in this file's item 3. The
sweep's sampler reads hp-envy idle with no live job tree,
consistent with that verdict. Its last_evidence_at movement
(22:32:38Z at this file's first read → 23:54:35Z at the sweep's)
is the mint/sampler read stamp landing on a never-launched
record at each reconcile pass — which is why evidence-advancing
can never be this record's proof of life, and why the prior
pass's expectation failed: the expectation priced a live run
where the record holds a write-off. The only terminal path for
this record is the runner seat's terminalize spine
(mark_terminal on the record, as executed for the calm
launch-loss set); it is requested by name in the account to the
coordinator carrying this supplement. Lane 02 does not
hand-edit run records: the record is the runner's, and a
lane-written terminal state would falsify the record of record.
The c04l range itself stands complete under …T193016Z; no
harvest work rides this record.
