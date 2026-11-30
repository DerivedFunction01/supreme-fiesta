# Designation family — construction inventory (lane 14)

PHRASE-LOCK-PLAN step 1 (this seat's family): the designation
constructions inventoried as constructions, each annotated by
the attributes it supplies and the slots it lacks, from the
plan's attribute list — activity, class, designation,
polarity, lock, quantity. The family feeds the **designation
axis** (the dedesignated flag, R-B6), not a class cascade;
both stated branches of the designation slot are activity —
"not designated" is a freestanding user, never a nonuse
reading. The basis is the family specification
(`pricing/designation-family-spec.md`, 22 leaves,
`pricing/designation-family.json`); every leaf record carries
its literal query.

## The seed frame (the plan's example of record)

**Possession + designation**: "have / hold / use … contracts
(not) designated as [a cash flow / fair value hedge]".

- **Supplies**: activity (the possession verb is the filer's
  own usage assertion) and designation (both branches stated
  in the frame; the "(not)" branch is the not-designated
  branch, activity either way).
- **Lacks**: class (class-blind by construction — "contracts"
  is the generic instrument), quantity.
- **Form**: interrupted — the instrument and the hedge-type
  phrase intervene between the verb and "designated as"
  ("has interest rate swaps designated as cash flow hedges");
  where the object is the generic noun the tail is contiguous
  ("contracts designated as"). Its leaf realization is the
  possession stem composed with the designation stem at the
  measured width, and the D5 phrase forms below.
- **Lock slot**: set-level, per plan form 3 — the year leg or
  the present-usage leg NEAR the designation head token, in
  lane 02's settled realization.
- **Composing partner**: the class-supplying frame —
  "notional value of [the/our] [risk class] …" (class +
  quantity, designation-blind). The pair closes a
  designated-user determination for the class by set
  intersection over the filing, because both halves are
  assertions: a stated designation is an accounting
  assertion, which is why its precision is high.

## The event constructions (the flag's supply)

- **D1 — the dedesignation stems**: "De-designated interest
  rate swaps …", "The swap was de-designated as a cash flow
  hedge". **Supplies** designation (the event itself, the
  negative branch of the slot: designation removed in the
  row's year) and polarity by construction; class only where
  the instrument is named inside the construction (the first
  specimen supplies ir by its instrument). **Lacks** activity
  as a present assertion (the event presupposes a book; it
  does not assert one standing), quantity — except the
  destination composition, dedesignated NEAR notional, which
  supplies quantity for the dedesignated book. **Form**: the
  stem is a single token (term leaves); the compositions are
  interrupted (the hedge-type phrase, the notional object
  intervene). **Lock slot**: none in-leaf — the flag read
  dates the event from its own sentence; the leaf carries the
  population.
- **D2 — discontinuation**: "hedge accounting was
  discontinued", "discontinued hedge accounting on certain
  contracts", "discontinued the hedging relationship".
  **Supplies** designation (the discontinuation event) and
  polarity. **Lacks** class (an accounting-level statement,
  class-blind unless its contract object names the
  instrument), activity as a present assertion, quantity.
  **Form**: the two head constructions are contiguous
  ("discontinued hedge accounting" is counted as a phrase
  leaf in the battery); the NEAR variants price the
  interrupted residue — the interruption named: the hedged
  item or instrument phrase between the verb and its object
  ("discontinued the use of hedge accounting for its
  interest rate swaps"). **Lock slot**: set-level, as the
  seed frame's.
- **D3 — removal**: "removes the original swap's designation
  as a cash flow hedge". **Supplies** designation (the
  removal event) and polarity; class partially, by the
  instrument noun the construction names ("swap", generic —
  the specimen's class comes from its context, not the
  construction). **Lacks** activity, quantity. **Form**:
  interrupted — the instrument phrase ("the original
  swap's") intervenes between the verb and "designation";
  the NEAR form prices exactly that interruption.
  **Lock slot**: set-level.
- **D4 — criteria failure and cessation**: "no longer met
  the criteria for hedge accounting" (and was marked to
  market), hedges that "ceased to be highly correlated" and
  lost hedge accounting. **Supplies** designation (the
  cessation event language) and polarity. **Lacks** class,
  activity, quantity. **Form**: interrupted — the criteria
  clause intervenes between the stem and the hedge object;
  NEAR pairs (ceased / lost / criteria NEAR hedge).
  **Boundary carried in the annotation**: the construction
  supplies the event *language*, and the read adjudicates
  the framing under R-B6 — a filer's defined-discontinuation
  framing sets the flag; a documentation-failure framing is
  non-qualification from inception (never-designated form,
  flag unset). The leaf never decides it. **Lock slot**:
  set-level.

## The standing-designation constructions (the axis's population)

- **D5 — the designation side**: "designated as a cash flow
  hedge", "designated as a fair value hedge", "[instrument]
  designated as …". **Supplies** designation (the positive
  branch — a present designation assertion, an accounting
  assertion with the seed pairing's high precision).
  **Lacks** activity as its own assertion (designation
  presupposes held contracts; the possession comes from the
  composing frame — the seed frame's verb or the position
  families), quantity; class only in the interrupted
  composition where the instrument precedes the phrase.
  **Form**: the hedge-type phrases are contiguous (phrase
  leaves); the class-supplying composition is interrupted
  (the instrument intervenes). **Lock slot**: set-level —
  the assertion is present-tense, and the lock is what dates
  it to the anchor year.
- **The not-designated branch, standing alone**: "not
  designated as a hedge", "derivative instruments not
  designated as hedging instruments" (the counted
  `gen.not_designated_hedging_instr` is this construction's
  battery form). **Supplies** designation (the negative
  branch) and — by the plan's ruling, carried here as the
  family's standing annotation — activity: the branch
  asserts contracts in use without designation, a
  freestanding user; it never reads as nonuse. **Lacks**
  class (the generic instrument is class-blind), quantity.
  For the flag axis this population is the named contrast:
  the never-designated mass the event constructions must
  separate from, priced so the separation is measured, not
  assumed.

## What the family never supplies (the gap-table input)

Class and quantity, on its own, except where a construction
names its instrument (D1's first specimen, D3 partially).
Its composing partners, by missing slot: the notional-of-
class frame supplies class + quantity to the seed frame;
the position families supply activity + class to D5; the
closure family is the sibling axis, not a partner — a
dedesignation event and a termination are distinct events
(R-B6), and neither leg of the EXITED composition draws on
this family. Every construction's lock slot is set-level
(plan form 3), on lane 02's probe outcome; counts and hit
sets ride the standing tranche form, and a count on any
construction here is a candidate population for the flag
axis, never flag evidence.
