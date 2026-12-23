# Agent entry point

This file is the repo's one instruction source. Any other
harness's file (a bridge file, an editor-rules entry) is a thin
pointer to this file, never a copy of its content.

Read in order: `SPEC.md` at the root (the adopted strategy),
`docs/INDEX.md` (the standing documents, each with its present
role), `docs/SPEC.md` (the disposition and pricing rules), then
`docs/CHECKLIST.md` (the measured entries and the binding query
procedure). The register's own documents state the register's
form; the goal and plan records live outside the tree.

## Branch and landing discipline

- `finalized` is the standing face. Work lands on it as gated
  packets: one packet, one commit chain, ancestry verified
  against the current tip before the push.
- Scratch and transport branches fork from `finalized` and are
  deleted when their work lands. A branch is never the record
  of finished work; the landed tree is.
- Data changes ride `tools/data_rewrite.py` from a full clone,
  so a data act does not cost history. Authored data stays in
  the repo as tracked content.
- Runtime state lives under `var/` and is never tracked.

## The gate

- `check.py` is the root gate: change-aware by default,
  `--scan` for the policy scanners only, `--all` for the full
  tree. A red is cured by whoever owns its origin, never
  skipped for being unrelated.
- The policy scanners live under `tools/scanners/` and run as
  one registry (`run_all`). A new scanner joins the registry
  with fictional-fixture tests in the same landing.
- File length: the structure scanner's cap and creep band bind
  every code file (`tools/scanners/structure/length.py` owns the
  values); a file approaching the cap is decomposed along its
  real seams, never routed around.
- One home per recognizer or helper: extend the home module,
  never define a second copy. No reexports, no shims; import
  from the leaf module.

## Content discipline

- Living documents state the present: no dates, no history, no
  correction logs. A dynamic fact (a count, a roster, a status)
  is pointed at the module or record that owns it, never
  restated where it can rot.
- Tracked content carries no live specifics: no real filings,
  firms, people, hosts, or job names as specimens. Tests and
  fixtures are fictional in construction.
- The denylist is provisioned per clone as an untracked local
  file and bound through the environment; it is never
  committed, and no string workaround reconstructs a stripped
  literal.

## Compute and evidence

- No filing fetch and no compute run on the authoring machine.
  Compute-bound work runs on the venue fleet, placement
  validated fresh at fire time, results collected from the run
  records.
- Every measurement names its frame: the assembly, the
  instrument, and the bar it was priced against. A claim about
  a population is earned on that population's evidence, never
  carried over from a neighbouring one.

## Skills

- `skills/` carries the repo's skill set. A skill shared with
  the starter stays byte-identical to the starter canonical;
  when the starter changes, the change syncs down in the same
  act. A repo-own skill lives here only. The repo's execution
  flow is owned by its repo-own skills: rule-generation for
  generation, frame-pricing for analysis, audit-gates for
  auditing.
- A skill states its present form: purpose, governing rules,
  procedure, verification. No dates, no changelogs, no trial
  narrative.
