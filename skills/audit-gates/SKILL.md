# Audit gates

## Purpose and when to use

- Use to run the repo's auditing flow over a tree or a face:
  the audit family under tools/scanners/audits/, the battery
  gate, and the policy scanner registry, and to carry a
  finding from verdict to cure. Building rules is
  rule-generation; pricing a face is frame-pricing.

## Governing rules

- Validity has one home per check. An audit consumes the
  owning check's callable form; it never re-derives a second
  definition of the same violation beside it.
- An audit's verdict is its findings list: each finding names
  its rule, its subject, and the evidence the subject carries.
  A verdict of pass is a findings list of zero, stated as a
  count.
- A finding routes to a cure packet owned by the finding's
  origin. The audit itself is never patched to make a finding
  disappear, and an exception mechanism is not a cure: a
  subject stands cured when the check passes over it, or it
  stands named as an owned exception with its pricing on the
  record.
- Audits run delta-relative for landings and full-tree for
  censuses, and the report states which. A delta gate's zero
  is a statement about the delta, never about the tree.
- The auditor does not grade its own building. A face or a
  packet is adopted on a verification run by a context other
  than the one that built it.

## Procedure

1. Name the audit's scope: the tree or face, the audit set in
   scope, and whether the run is delta-relative or a census.
2. Run the audits and the scanner registry through their
   entrypoints (tools/scanners/run_all.py for the registry;
   each audit's own entrypoint for the family; the battery
   gate for the battery surface).
3. Record findings per audit: rule, subject, evidence, and
   the count. Record zero-finding audits by name with their
   zero.
4. Route every finding to its cure: the owning packet or line,
   named in the audit's report. Findings with no route are
   themselves reported as unrouted.
5. At adoption, re-run the audit set over the cured tree and
   report the before and after counts side by side.

## Verification

- An audit report's counts recompute from a re-run over the
  same tree; a count that only the original run can produce
  is not a verdict.
- A cured finding is verified over its subject by the same
  check that raised it, in the cured tree, not by the cure
  packet's own account.

## Anti-patterns

- A second definition of a violation homed inside an audit
  for convenience.
- A finding closed by an allowlist entry with no pricing.
- A census reported from a delta run, or a delta zero
  reported as a tree zero.
- A builder's own audit run offered as the adoption proof.
- Repo-specific structural anti-regression checks skipped or
  masked: review `classifier/LOOP_GUARDS.md` (bound vs. inert
  form ratio, literal-negation-only diffs, dead/silent no-op
  features, and per-class control agreement with locked subsets)
  and the non-breaking `form-feature-usage` diagnostic output
  from `python3 -m classifier.check` on every audit pass.
  (Spec-specific / cross-project audit-gate patterns — such as
  non-vacuous diagnostic counts, active-vs-inert surface ratios,
  and per-class agreement alongside locked subsets — are flagged
  for routing through `spec-driven-starter` rather than folded
  silently into repo-only skills.)
