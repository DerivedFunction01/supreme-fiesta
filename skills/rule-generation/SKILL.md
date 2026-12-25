# Rule generation

## Purpose and when to use

- Use to generate, refine, or batch-stage candidate classifier
  forms under `classifier/forms/` and `classifier/formset.py`.
  Scoring a built form set on a frame is `frame-pricing`;
  non-blocking wide sweeps are `async-probe-loop`; checking a
  built face is `audit-gates`.

## Governing rules

- Per-filing, entire (`classifier/RULES.md` rule 1): rules match
  against a single filing's indexed document set (`primary` +
  `ex13` exhibit where present) with span-scoped or
  sentence-scoped negations. No EFTS cascade or cross-filing
  lookup stands in any generated rule.
- Universal, entity-free phrasing: candidate leaves must express
  reusable accounting, contract, or instrument language — zero
  company names, firm-specific literals, or single-filing
  overfitting.
- Every candidate carries its anchor: the error bucket and
  disposition it answers to (`classifier/SCHEMA.md` §11), the
  fixture material it was drawn from where it was drawn from
  fixtures, plus provenance metadata on the form JSON record.
- A rule's definition carries its own behavior entire. No
  registry, allowlist, or side table alters or exempts a rule;
  the one admission record is the unpinned-{fy} exception
  registry, which carries a rule's leakage pricing and changes
  nothing the rule does.
- An unpinned {fy} form is admissible only with an exception
  registry entry carrying its leakage pricing. Unpinned without
  the pricing is a shortcut and is invalid at compile time.
- Default to structured trie primitives (`classifier/SCHEMA.md`
  §§14–15, `classifier/RULES.md` rule 25) instead of literal
  per-form negations or bare `or_series`: use shared-anchor
  `ENearChain`/`near_chain` for chained proximity,
  `EBetween`/`between` for beacon-bounded regions,
  `classifier/boilerplate.py` sentence-class tagging
  (`BOILERPLATE_CLASSES`) to exclude recurring boilerplate once
  across scenarios, and `classifier/temporal.py`
  (`classify_temporal_span`) to separate `duration`, `maturity`,
  `point_in_time`, and `{fy}`-relative spans.
- Source provenance caveat (`classifier/SCHEMA.md` §15.4):
  `acct-CIK` is old and flawed (true in some places, wrong in
  others), whereas `generator2` templates and rules are backed by
  fixtures and eras. Any pattern mined from `acct-CIK` is strictly
  an unverified candidate seed that must be priced and tested
  against the fixture-and-era-backed gold set before adoption —
  never treated as authoritative ground truth.
- Cross-project patterns (`near_chain`, `between`, reusable
  boilerplate sentence-class tagging, duration-vs-time role
  separation, source-provenance grading, and `form-feature-usage`
  diagnostics) are flagged for `spec-driven-starter` rather than
  folded silently into repo-only skills.
- Combination pricing via single-pass trie batches governs
  growth (`classifier/RULES.md` rule 22): pre-authored candidate
  leaves compile alongside the incumbent form set into one sweep
  and price in combination with per-leaf marginal attribution.
  Unpromoted or reverted leaves are recorded in `fold_ins` so
  unchanged spaces are not re-tested.

## Procedure

1. Partition FP/FN clusters by `(class, era_branch)` from the
   latest collected probe outputs and check ingestion before
   attributing a vocabulary gap.
2. When authoring candidate leaves, bind structured legs with
   `near_chain` / `between`, filter recurring boilerplate via
   `classifier/boilerplate.py` sentence classes, and separate
   duration/tenor expressions from reporting-period `{fy}` anchors
   via `classifier/temporal.py`. Tag any pattern mined from
   `acct-CIK` as an unverified candidate seed pending gold-set
   pricing.

## Verification

- `classifier/formset.py` computes a deterministic SHA-256
  version hash covering compiled bindings, legs, negations, and
  sections; identical sets produce identical hashes.
- `python3 -m classifier.check` exits 0 with all checks PASS,
  including `forms-census-parity` and `rounds-ledger-schema`.

## Anti-patterns

- Hardcoding entity names or tailoring a rule to a single
  filing's wording.
- Testing one candidate leaf serially per round instead of
  batching pre-authored leaves into a single-pass trie sweep.
- A generated form whose only evidence is the frame it will be
  priced on.
- A rule admitted through a side table instead of its own
  definition.
- An unpinned {fy} form carried on the promise of later
  pricing.
- A generation count reported without its per-class split.
- Appending duplicated literal per-form negation strings where a
  reusable `classifier/boilerplate.py` sentence class applies, or
  falling back to bare `or_series` where `near_chain`/`between` or
  `classifier/temporal.py` disambiguation applies.
- Treating patterns mined from `acct-CIK` as authoritative ground
  truth without pricing them against the fixture-and-era-backed
  gold set.
