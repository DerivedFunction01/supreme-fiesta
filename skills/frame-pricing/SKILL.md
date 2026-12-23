# Frame pricing

## Purpose and when to use

- Use to price a built face on a named frame: execute the face
  over the frame's documents and report per-class precision and
  recall against the frame's register states at the standing
  bar. Building the face is rule-generation; checking its form
  is audit-gates.

## Governing rules

- Every price names its frame before it fires: the frame's
  assembly, the instrument (the face and its configuration),
  and the bar. A number without its frame statement is not a
  price.
- Frames stay separate. A face's price on one frame is never
  carried to another frame, and a comparison face is reported
  as comparison only, in its own frame's terms.
- Positives are the register's active states. A claimed
  document in an inactive state is a false positive, never a
  true positive; the counting rule is part of the price and is
  stated with it.
- The harness is part of the instrument. A query construction
  that reshapes the result set voids the price's recall leg;
  a price stands only on a harness whose behavior on known
  controls is verified in the same run.
- A price fires on the venue fleet over an index built from
  the frame's own texts. The index builder's frame declaration
  states the frame's full size, and a short or undeclared index
  is refused, never silently priced.

## Procedure

1. State the frame: its source, its size, its register states,
   and the bar the price is read against.
2. Build the index from the frame's own filing texts with the
   index builder; the build writes the frame declaration the
   scorer's cohort guard checks.
3. Verify the harness on known controls inside the run: a
   known positive the construction must return, per form class
   in use. A control failure stops the price.
4. Execute the face per class through the scorer's class
   composition, never as a bare union over rules.
5. Report per class and pooled: true positives, false
   positives, false negatives, precision, recall, the counting
   rule, the fetch failures by key, and the run's identity.

## Verification

- The reported counts recompute from the run's own firing
  records; a price whose counts cannot be recomputed from its
  artifacts is withdrawn, not footnoted.
- Fetch failures are named by key and their register states
  carried in the report, so a missing positive is visible in
  the recall denominator's accounting.

## Anti-patterns

- A recall figure from a harness whose form construction was
  never control-verified.
- A pooled figure reported without its per-class split.
- A comparison face's numbers stated in the priced frame's
  terms.
- A subset index priced under a full frame's name.
