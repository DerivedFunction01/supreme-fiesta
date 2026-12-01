# Peel3 — re-key diff account (lane 03, by the named successor)

Findings first. **Peel3 produced no diff and no output of
any kind: the run's script never executed on the venue.**
The uploads landed entire on local-main (msi-hx18) by
2026-12-01T03:30:24Z, and nothing happened after that —
no `output.log`, no exit file, no fixture clones, no
`.venv`, no `verb-peel3.json`, no process, and no root
pid ever stamped on the run record. The record stands
"starting" at the time of this account (last evidence
2026-12-01T06:59:47Z, collector collector-sweep), ~3.5
hours after its 03:29:06Z start and ~2.5 hours past its
own 3600 s timeout. **The re-key diff is therefore
unproduced, not zero:** the affected rung count, the
shared-accession rows re-priced, the reconciliation
against the guard population, and which rungs moved and
by how much are all unreachable, and none of them is
reconstructed here. The last priced peel form stands
unchanged: peel2 (`mining/verb-peel2.json`, 1,246 rungs,
literal-form cure moving exactly 3 — see
`mining/gemini-cures-account.md`).

## (1) State word — from the run record and the venue, not a relay

Run `derivative-mining-peel3-20261201T032906Z`, job
`derivative-mining-peel3`, caller
`derivative-user:lane-03`, venue local / session
local-main / target msi-hx18, read entire at this seat:

- state "starting", started 2026-12-01T03:29:06Z,
  `timeout_s` 3600, detached launch;
- no `root_pid`, no launch, finish, exit-code, outcome,
  `output_tail`, or pulled-output fields at all;
- `last_evidence_at` 2026-12-01T06:59:47Z and
  `collector_at` 06:59:45Z, collector collector-sweep —
  the record is attended, and its evidence clock kept
  advancing long after all venue-side activity stopped.

The venue-side read (the runner's own tri-state reader
over the MSI run directory, plus a direct listing of
that directory, both taken at this seat ~07:03Z):

- The run directory exists and holds exactly the ten
  uploads and `run.sh`, file times 03:29:10–03:30:24Z,
  and an empty `tmp/` — the upload stage completed.
- There is no `output.log` (the script's first act is
  to echo its start line into it), no exit file, no
  `preparts/` or `postparts/` clone, no `.venv`, and no
  output JSON. A process search on the venue names no
  peel3 process. The directory's own mtime is
  03:30:19Z — the last venue-side activity, one minute
  after start.
- The tri-state reader accordingly returns "running"
  in its narrow sense — run directory present, no exit
  file — which is a statement about the directory, not
  about a live job tree; the msi-hx18 venue-state file
  sampled 07:00:19Z (venue advancing) lists peel2 as
  gone and does not list peel3 at all, consistent with
  a run that never registered a root pid.
- `venue-run --poll` through the scheduler route
  returns only `{"state": "running"}` for this record;
  on the local attach path that form is also what an
  absent or unconfirmed read returns, so it is not
  evidence of progression and is not relied on here.

What this establishes: **the failure sits between the
completed upload stage and the script's first line** —
the launch never took, or died before the wrapper
could stamp a pid, open a log, or run. What it does not
establish: any in-job error (there is no log to quote,
and none is reconstructed), and any part of the diff.

## (2) The diff — unproduced; the direction's basis, verified where readable

The direction of record (lane 13's ruling, coordinator
account 99): the verb-peel loader stands re-keyed from
(accession, risk_class) to the register key (cik,
fiscal_year, risk_class), last row in file order per
key (master `316c4ac`, in `mining/verb_peel.py` as
read at this seat), and only the rungs whose gold
panel touches a shared accession were to move, the
single-CIK rungs standing as priced in peel2.

Verification performed at this seat, from records:

- **No readback branch.** An origin listing taken for
  this account carries no `lane-03-peel3-readback`
  branch (the tabtok3/tabtok4 readback branches are
  present; peel3's is not), and no peel3 payload
  directory or output file exists in the local venue
  results or in this repo. There is nothing to collect.
- **Guard population, partial check.** The staged
  snapshot the run itself uploaded
  (`var/deriv-mining-peel3/knowns.csv`, 11,934 rows,
  9,220 distinct register keys) recounts to exactly
  **14 accessions serving more than one CIK** — the
  commission's 14 shared accessions, verified on the
  run's own input. The commission's 161 anchors are
  the fixture-panel subset of that population; the
  anchor count depends on the held-body panel the
  instrument joins, which only the run itself reads,
  so it is carried here as the direction's stated
  basis and is not re-derived.
- **The diff fields are all unreachable.** Affected
  rung count: unproduced. Shared-accession rows
  re-priced: unproduced. Reconciliation against the
  14 / 161 guard: cannot be performed — there is no
  output to reconcile. Which rungs moved and by how
  much: unproduced. No figure for any of these is
  stated, estimated, or reconstructed in this account.

## (3) Disposition — no intake of a diff; the ledger item stays open; the launch defect routes to the venue owner

- **No lane-13 diff intake exists to price.** This
  account is routed to lane 13's intake in the diff's
  place, so the register seat holds the fact of record:
  the re-key diff was never produced, and peel2's
  numbers stand as the peel ladder's priced form until
  a re-run lands. The Gemini ledger's last open item
  (the re-key diff, per `mining/gemini-cures-account.md`
  §Label basis) remains open on this evidence — it is
  not closed by assertion at this seat.
- **No re-fire is commissioned at this seat**, per the
  commission's own terms; what follows — a re-fire in
  what form — is decided on this account by the
  coordinator and lane 13.
- **Routed to the venue owner** as a runner
  launch-stage defect, with the evidence as it stands:
  a local-venue run whose uploads completed
  (03:29:10–03:30:24Z), whose run directory and record
  were created, and whose payload then never started —
  no root pid stamped, no log opened, no exit file
  written, the record held at "starting" ~2.5 hours
  past its own timeout while its collector evidence
  clock kept advancing on directory presence alone.
  Terminalization of the record and any cure of the
  launch seam are the venue machinery's acts, not a
  hand edit at this seat; this account is the
  programme-side accounting of the run as died at
  launch, without output.
