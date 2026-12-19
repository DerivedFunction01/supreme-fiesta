# Agent cron spec

This side's recurring agent jobs, recorded as a named spec on the packaged
line so both sides read the same machinery picture. Each job carries its
purpose, cadence, inputs, outputs and verdicts, stop conditions, and its
spec of record. The live cron body remains each job's operative definition;
this document is the standing summary a second reader can reach without the
live registry, and it is updated in place when a job's shape changes.

## ir99-executor (the loop worker)

- Purpose: carry the detection programme's candidate cycle in one worker:
  originate new candidate forms from this side's own false-negative
  evidence, price candidates against the gold register, fold verdicts into
  the reconciliation record, self-audit the run's own output, and publish
  the accounts. One worker holds the whole cycle; there is no queue
  handoff and no second job in the path.
- Cadence: hourly, with a 50-minute work bound per run; the run finishes
  its current batch, folds, stamps, and ends inside the bound.
- Inputs: the standing candidate catalog and the staged batch queue; the
  composed face's false-negative documents; the gold register faces (DEV,
  OOS, ALL) through the pricing harnesses; venue route validations read
  fresh at fire time for the venue legs.
- Outputs and verdicts: one verdict file per priced batch, each carrying
  the gate basis applied; the reconciliation record (covered and
  priced-not-adopted sets, with an exhaustion record only when the
  untested set is empty and the unpriced remainder is stated); a moves
  ledger line per folded batch; a self-audit log with a clean or defect
  verdict per checked artifact; the origination ledger and, on days it
  gains entries, the refreshed origination account, which is owed a
  landing on this line; progress stamps on every workbench line touched.
  A candidate is adoption-ready only under the full gate (DEV precision
  at bar, OOS precision at bar, full-face true positives at floor); the
  worker reports adoption-ready candidates and never adopts.
- Stop conditions: the work bound; no venue leg fires without a fresh
  route validation, and a non-validating venue re-places the leg rather
  than blocking the desk cycle; heavy compute never runs on the authoring
  machine; the run reports to chat only on a completion, a moved face, an
  adoption-ready candidate, an originated gate-clearer, or a defect it
  cannot cure in the run.
- Spec of record: the live cron body (goal-owned cron file). The reusable
  pattern is recorded as the loop-worker skill; this job is its specimen.

## gemini-derivatives-watch

- Purpose: the cross-side intake. Watch the counterpart's drop folder for
  unseen material, account each drop's audit face and, for bundle-shaped
  drops, its code face; price divergence between the two sides; and
  commission the local equivalent of any counterpart-first production in
  the same movement. Its method is recorded in its own section below.
- Cadence: every 2 hours.
- Inputs: one metadata listing of the watched folder per run; the watch
  state file (seen set, accounted-through markers, the code-read
  outstanding register, the plan-watch and sync-watch faces); the
  programme plan's progress records; the origin head read fresh by
  ls-remote.
- Outputs and verdicts: the next delta account in the account series
  (versions covered, verdict, new forms with dispositions, candidates,
  named rejections, basis state); the consolidated code-read outstanding
  record, refreshed in place only when the register changes; direct
  commissions to the executing seats for counterpart-first items and for
  unpushed finalized-surface work, with nudges on the idle test;
  a report to its chat only when analysis ran, an idle nudge or
  escalation issued, or a push commission issued.
- Stop conditions: the cheap gate ends the run silently when nothing is
  unseen, no catch-up or retry is outstanding, the plan is moving, and
  the sync check is clean. Analysis, once started, has no time budget:
  a run ends with downloads incomplete or the account unwritten only on
  a genuine tool failure after an in-run retry, and the failure face is
  recorded rather than deferred.
- Spec of record: the live cron body (goal-owned cron file); the method
  section of this document.

## gap-closure-sweep

- Purpose: the supervision sweep. Measure every programme's open work
  from records, classify the gaps, and actuate closure in the same pass:
  work keeps moving without waiting on any seat's self-report.
- Cadence: every 15 minutes; a scripted actuation leg runs every 5
  minutes and owns the deterministic classes (frozen-evidence
  re-placement, sampler-staleness posting, terminal-unconsumed
  collection); this pass owns the judgment classes and consumes the
  leg's pass record as ground truth.
- Inputs: the scripted overview measure over the work record, the run
  record store, the attention registers, and the sampler's venue-state
  files; the actuation leg's pass record; workbench bundles and their
  conforming progress stamps; each programme's own plan and records;
  new messages in programme threads for the stop scan.
- Outputs and verdicts: per gap class (idle, serial, stall and seam,
  orphan, unreported, and the programme-specific register classes),
  actuations in a fixed order: collection verification, direct
  commissions to the owning lane, successor-step staffing from the
  plan's prerequisites, seat-form defect reports with re-homing of the
  work to a process, expectation verification with escalation, and
  utilization accounting. A pass record per run; an hourly roll-up to
  the main chat; an immediate report when an expectation fails
  verification twice or a gap survives two actuations. A clean pass
  reports nothing.
- Stop conditions: the sweep never pushes, never sends anything
  external, never approves a hard-stop class (permission cards, scope
  expansions, logins, purchases, calendar writes, schedule changes),
  and never starts or kills a leased session. Its verdicts on
  agent-clearable classes are final and are never relayed upward as
  questions; a wait counts as owner-held only when it cites the owner's
  own instruction or a hard-stop class. No actuation repeats on an
  unchanged gap more than once per hour unless its expectation failed
  verification. Successor seats are never an actuation: a stalled
  seat-held line is a seat-form defect, cured by re-homing the work to
  a process.
- Spec of record: the live cron body (goal-owned cron file); the generic
  supervision rules, including the gap-closure section, stand in the
  starter spec and sync to every repo that carries them.

## declaration-reconcile

- Purpose: hold the supervision registry's programme declarations to
  ground truth. Declarations freeze at seed time while seats roll,
  lanes change, and the fleet changes; this pass compares the two and
  executes the cures its checks prescribe.
- Cadence: hourly.
- Inputs: the seat-truth file (caller to chat mappings, which outranks
  every binding it covers); the registry's handler bindings and
  declaration rows; the active chat set; the served freshness registry's
  vocabulary and evidence windows; the last 7 days of run records for
  venue drift.
- Outputs and verdicts: one line per act: a binding cure line naming the
  handle and the old and new binding; a seed-drift amendment formed and
  sent to the owning seat's gate (never landed by this pass), with a
  standing-amendment count on later passes; an unresolved-drift line
  where no truth source covers the drift; freshness verdicts written
  through the attention endpoint for every handler row. A pass with no
  drift prints exactly CLEAN and reports nothing.
- Stop conditions: the pass never invents a chat id, lane, or venue;
  never commits, merges, or restarts a service; never touches ruled
  content (the staffing contract, measure classes, cadences): it
  reconciles volatile facts only (bindings, lane census, venues); a
  cure never widens past its check's truth coverage.
- Spec of record: the live cron body (goal-owned cron file); the generic
  registry rules stand in the starter spec.

## heartbeat

- Purpose: the runtime's liveness pass over the standing checklist:
  surface what needs attention between conversations.
- Cadence: every 30 minutes.
- Inputs: the heartbeat checklist file at the workspace root.
- Outputs and verdicts: whatever the checklist's items produce for that
  pass; a pass with nothing to surface is silent.
- Stop conditions: none of its own; it is a platform primitive, a
  runtime mode rather than an authored job body.
- Spec of record: the checklist file itself; the cron definition is the
  runtime's.

## The watch method

The intake method the derivatives watch runs, recorded once here because
it exists nowhere else as a spec.

- Cheap gate first. One metadata listing prices the whole run: unseen
  files, an outstanding bundle-code catch-up, an outstanding code-read
  retry, the plan-idle check, and the sync check. When all five are
  quiet, the run ends without downloads, reads, writes, or messages.
- Text-only handling. Drop contents are read as text, never run,
  imported, or copied into any repo. Bundle-shaped drops are read by
  script, end to end, through the scheduler ops route: the server
  process unpacks the drop into a throwaway scratch tree seeded from
  the local clone (the bundles are incremental and resolve only
  against that object store), runs the ruled-form greps, and emits the
  code face as data. The run's agent never operates on drop content
  directly; a security or execution-risk notice on this leg is a
  standing false-positive class: the flagged output is dropped, the
  read script is authored fresh, and the leg is re-submitted through
  the ops route in the same run.
- Two faces, separately tracked. Every drop is accounted on its audit
  face (the drop's own reported figures) and, when bundle-shaped, its
  code face (the script read). The accounting never waits on the code
  read: a read the ops route cannot perform after submission is
  entered in the code-read outstanding register with its failure face,
  the drop's files are recorded as seen with that state, and the run
  completes; later runs retry the register, and a successful read
  supplements the account for that line.
- Divergence in three classes. Tree divergence (each side's query tree
  is its own work product) and scanner divergence (sanctioned as an
  interim state, reported with its convergence state) are priced as
  standing faces; sync divergence (material landed on this side that
  reaches the counterpart's read surface late or never) is a defect
  owned on this side. Every account states the origin head it read,
  the counterpart's import pin where the drop shows one, and the lag.
- Lead and lag. For every material counterpart production, the account
  states whether this side had the equivalent first. A counterpart-first
  item is commissioned in the same movement by a direct message to the
  executing seat instructing it to begin work in that movement;
  generator2-subject items route to the gen2 gap thread instead. A
  commission is discharged only on the executor's progress evidence:
  a stamp, a run record, or a priced result; a register entry, a sealed
  formation, or a booking acknowledgement is bookkeeping, never work.
  The same idle test covers commissions: no progress evidence by the
  next run draws a direct nudge, and a seat that no longer exists is
  replaced by the watch itself under the successor fallback.
- Sync-push actuation. The counterpart reads this side only through
  what is pushed to origin. Each run compares the origin head against
  local heads, lane worktrees, and uncommitted work on the read surface
  (rules, checklist text, spec, skills, scanner specs, the generator
  and its fixtures). An unpushed item is commissioned to the programme
  coordinator in the same run and clears only on ls-remote evidence:
  either the substance already stands on origin under a named commit,
  or a landing act carries its current form and pushes it. No item
  carries a permanent exception, and a census disposition is a step
  toward landing, never a terminal state.
- Fork discipline. The counterpart works from a fork; its figures are
  computed on its own frame and are not evidence on this side's frame.
  Anything taken up is re-derived and re-priced on this side's frame
  at the unlowered bar. Candidates and named rejections from a drop
  are reported for routing, never adopted from the drop itself.
