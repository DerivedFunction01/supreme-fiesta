# Tabtok5 — account (lane 03, by the named successor)

Findings first. **Tabtok5 produced no table-token data, no
captured log, and no run-directory listing at any seat —
its entire return is the run record's terminal.** The run
(`derivative-mining-tabtok5-20261201T053440Z`, Colab
coral-lantern-57, caller derivative-user:lane-03) stands
failed / ran-red, error "job payload exited 2", finished
2026-12-01T05:51:57Z, collector collector-sweep,
`pulled: []`, `last_checkpoint_units: 0` (tabtok2 and
tabtok4 each carried 1). No further construction is owed
at this seat: the disposition below routes the defect
under the escalation condition recorded in advance
(coordinator account 111).

## (1) The in-job error — verbatim: unreachable, not reconstructed

The captured in-job log exists in exactly one place —
the job directory on the Colab session — and it did not
return by any channel:

- The run record carries no in-job output; its only
  error text is the record's own, quoted above.
- No readback branch returned: an origin listing taken
  for this account shows the lane-03 readback branches
  for tabtok3 and tabtok4 only; there is no
  lane-03-tabtok5-readback branch.
- The runner pulled no outputs (`pulled: []`), and no
  tabtok5 payload directory exists in the local venue
  results or staging areas read for this account.

Read instead, and relied on for everything below: the
tabtok5 run record entire, the sibling run records
(tabtok2/3/4), the job's launch and wrapper construction
as staged locally, and accounts 108 and 111. The verbatim
error is **not** reconstructed from any of that.

What the record does establish about the failure stage:
exit 2 in this construction is ambiguous between two
pre-instrument paths, and both produce exactly the
observed return (no branch, no listing, no data):

- the interpreter's own exit when its entry file cannot
  be opened — the wrapper-miss form; or
- an early setup failure inside the wrapper's script
  (fixture assembly / environment build stage), which
  the script itself codes as exit 2 and which runs
  before the instrument and before the gitback stage.

A run that had reached the instrument and failed there
would have exited 3 after its gitback push, leaving the
readback branch as evidence. No branch exists and the
exit is not 3 (nor 4, the gitback stage's own code), so
**the instrument stage is not evidenced as reached, and
no table-token output is accounted as produced.**
Separating the two exit-2 paths requires the job-dir
log and listing, which are venue-side only (see
Disposition).

## (2) Wrapper-upload verdict — the listing did not return

The run-directory listing that decides this verdict in
the payload form of the earlier accounts was created
inside the job directory and was returnable only through
the same gitback stage that never ran. It is therefore
**unreachable from every record this seat can read**,
and this account does not claim a listing verdict in
either direction.

The circumstantial record, named as such and not as a
listing: `last_checkpoint_units: 0` against 1 for both
snippet-form predecessors (no heartbeat/checkpoint from
the wrapper was ever collected), `pulled: []`, and the
exit-2 ambiguity above. The wrapper form is **not proven
to have landed its uploads beside the wrapper, and not
proven to have missed them**; it is proven to have
returned nothing by which the question can be answered
at this seat.

One construction defect in the tabtok5 script adaptation
is established from the staged script itself, independent
of the upload question: the gitback copy step was only
partly adapted from tabtok4 — part of it still names the
previous run's log form and the previous run's payload
directory, and the content-listing step was dropped while
its copy remained. Even on an instrument success, the
table-token output file would not have been copied into
the tabtok5 payload by that step. This defect is lane
03's construction, recorded here; it does not decide the
upload question, and it is not the disposition's basis.

## (3) Disposition — escalation condition engaged, routed to the venue owner

Under account 111's condition, recorded in advance: if
the wrapper form also misses its uploads, the defect is
the runner's Colab upload delivery itself and routes to
the venue owner with three runs of listing evidence, and
the question does not get a fourth construction at this
seat.

This account's disposition, on the evidence above:

- **No lane-13 intake.** No table-token data landed, and
  none is routed; lane 13 prices nothing from tabtok5.
- **No fourth construction at lane 03.** The seat's
  construction series (snippet form, copy cure, wrapper
  form) is closed by the condition's own terms.
- **Routed to the venue owner** as a runner Colab
  upload-delivery / return-path defect, with the three
  runs' evidence as it stands: tabtok2/3 (snippet form;
  verbatim error and branch-log evidence, account 108),
  tabtok4 (payload listings proving the uploads land
  beside neither the executed script nor the VM root,
  account 111), and tabtok5 (this account: exit 2,
  checkpoint units 0, `pulled: []`, no readback branch —
  the negative-evidence form, with the two exit-2 paths
  named and the deciding log/listing identified as
  venue-side only, in the venue owner's reach to read
  from the session's job directory). The venue owner's
  read of that job directory is the one remaining step
  that can separate an upload miss from an in-wrapper
  setup failure; this seat cannot take it, and does not
  guess it.

## (4) Superseded sibling T052657Z — accounted superseded

`derivative-mining-tabtok5-20261201T052657Z`, from its
run record entire: state "starting", launch phase
"uploading", started 2026-12-01T05:26:57Z with its last
evidence at the same instant, transport bytes moved 0,
and no launch, root pid, collector, or finish fields at
all. It is the superseded first tabtok5 fire: **never
launched, 0 bytes moved, written off** — the keeper-side
disposition already recorded in the sweep's 01:07 EST
account. Nothing is owed from its directory. Its record
still reads "starting" because terminalization is the
machinery's act, not a hand edit; this account is the
programme-side accounting of it as superseded.
