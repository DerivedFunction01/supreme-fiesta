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
2. Draft minimal, universal candidate phrases or scoped
   negations as form records in the lane's own worktree, each
   carrying its anchor and provenance.
3. Freeze ready candidates into a batch manifest and price the
   batch against the standing baseline through the batch
   pricing mode (`classifier/jobs/`, kind `batch-price`),
   submitted asynchronously through `async-probe-loop`.
4. Read per-leaf marginal TP/FP/FN prices from the batch's
   accounting; promote only non-conflicting winners that
   satisfy the adoption gate (`classifier/RULES.md` rules
   19–20), priced in combination at adoption.
5. Land the generation as a gated packet: the round's entry is
   appended to `classifier/rounds/ledger.jsonl` through the
   ledger's appender by the landing seat, carrying the
   deduplicated provenance and reconciled error censuses.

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
