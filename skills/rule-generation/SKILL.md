# Rule generation

## Purpose and when to use

- Use to generate or extend the detection rules that make up a
  face: candidate forms drawn from fixture material, expressed
  as compiler trees, and assembled into a face under the
  compiler's validity modes. Scoring a built face on a frame is
  frame-pricing; checking a built face is audit-gates.

## Governing rules

- Generation is doc-level only. A sentence-unit form is never
  generated as a rule; a sentence form enters only as input to
  the PseudoSentenceTranslator contract, which emits explicit
  doc-level NEAR forms (docs/CHECKLIST.md 11.R10).
- Every candidate carries its anchor: the fixture material it
  was drawn from and the disposition it answers to in
  docs/SPEC.md. An unanchored candidate is not generated.
- A rule's definition carries its own behavior entire. No
  registry, allowlist, or side table alters or exempts a rule;
  the one admission record is the unpinned-{fy} exception
  registry, which carries a rule's leakage pricing and changes
  nothing the rule does.
- An unpinned {fy} form is admissible only with an exception
  registry entry carrying its leakage pricing. Unpinned without
  the pricing is a shortcut and is invalid at compile time.
- Combination pricing governs growth: a candidate that only
  separates in combination is priced as that combination, and
  an exhaustion claim over a space of forms is earned only by
  pricing the space, never by sampling its head.

## Procedure

1. Draw candidates from the fixture material for the class and
   era in scope; record each candidate's anchor.
2. Express each candidate as a compiler tree over the doc-level
   vocabulary (the chainspec and class-compiler forms under
   production/).
3. Assemble the face and compile it under the face compiler's
   FAIL mode (docs/CHECKLIST.md 11.R11). Every invalid rule is
   named with its class and reason; the face does not assemble
   around an unnamed invalidity.
4. Where an override compile is the commissioned act, use
   WARN-OVERRIDE explicitly; the compiled artifact records the
   mode and every exclusion on its face.
5. Land the generation as a gated packet whose record states
   the face's rule count per class before and after.

## Verification

- The compiled face's canonical dump is the identity check:
  two assemblies of the same generation produce byte-identical
  dumps, and a landing that changes no rule changes no dump.
- The sentence-level scanner returns zero over the generated
  tree, and the gate's scanner leg shows no new finding in any
  generated file.

## Anti-patterns

- A generated form whose only evidence is the frame it will be
  priced on.
- A rule admitted through a side table instead of its own
  definition.
- An unpinned {fy} form carried on the promise of later
  pricing.
- A generation count reported without its per-class split.
