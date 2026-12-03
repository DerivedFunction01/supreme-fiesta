# Scratch — organization scheme

All new scratch lands under this scheme. The legacy flat entries in
this directory are frozen: no new top-level entries in scratch/ itself.

Layout:
- inbox/<YYYY-MM-DD>-<slug>/ — unfiled arrivals; filed or deleted
  within 7 days.
- lanes/lane-<NN>/<run-id>/ — per-lane working material. NN is the
  two-digit lane number; a lane writes only inside its own directory.
  Run-id form: <YYYY-MM-DD>-<slug>.
- families/<class>/<run-id>/ — per-family work spanning lanes;
  class in ir, fx, cp, cr, eq.
- runs/<YYYY-MM-DD>-<slug>/ — fleet run outputs: run record, outputs
  and logs together in one directory.
- shared/ — draft material several lanes consume.
- _index/ — manifest.jsonl (source of record) and its schema;
  INDEX.md at this level is the roll-up generated from the manifest.

Rules:
- One JSON line per run directory in _index/manifest.jsonl, appended
  when the directory is created; see _index/manifest.schema.md.
- Binaries over 10 MB never land here; regenerate them or hold them in
  the body store and leave a pointer file in the run directory.
- Nothing here is a module's home and nothing here is a fixture of
  record; promotion to finalized or fixtures is the cross-branch act
  described in BRANCHES.md and the structural plan.

Retention / trim (weekly):
- inbox: expires 7 days after creation.
- lanes, families, runs: expire 30 days after the manifest state
  leaves open, unless pin_until is set with a reason.
- promoted entries: trimmed once the promotion is verified on its
  target branch.
- shared: reviewed at each trim; pinned with a date or trimmed.
- The trim deletes only manifest-listed expired entries and records
  each deletion as a manifest state change to trimmed.
