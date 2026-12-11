# Construction inventory, generator leg — the nonuse family

PHRASE-LOCK-PLAN step 2, lane 11's family. Source: the old2
generator's templates (`defs/template_definitions.py`:
NO_INSTRUMENTS_TEMPLATES, hedge_no_trading_templates,
NOTIONAL_SENTENCE_TEMPLATES["comparative_no_outstanding"];
sentence typing in `defs/notional_definitions.py`). Each entry
is a **construction**, not a term: the template's frame read as a
sentence, its form determined off the sentence (contiguous →
phrase leaf; interrupted → NEAR leg with the interruption
named), its lock slot stated (year in date position via the
time prefix/suffix, present tense, or a present-usage word —
the generator's own lock is the time slot and the tense; no
generator nonuse template carries a present-usage word, that
slot is corpus-side). Thirty-nine templates reduce to eighteen
constructions. Tranche 6 (`pricing/nonuse-phrase-tranche6.md`)
is this family's first authored set under the inventory; its
leaves are cross-referenced as T6.

## A. NO_INSTRUMENTS_TEMPLATES (10 templates → 7 constructions)

- **N1 — "{verb} no {state_descriptor} {instrument}"** ("held no
  outstanding swaps"; also "there were no {descriptor}
  {instrument}"). The denial core "no {descriptor} {instrument}"
  is contiguous → **phrase leaf** (T6: "no outstanding swaps"
  and class siblings). The verb slot precedes the core and does
  not interrupt it. Lock: time prefix leads (year in date
  position at the sentence head); present-tense form "has no …
  outstanding" (T6 lock slot).
- **N2 — "no such {instrument} {state_descriptor}"** ("There
  were no such swaps outstanding"). Contiguous flipped core →
  **phrase leaf** ("no such swaps outstanding" and class
  siblings; not yet authored — stands as this inventory's first
  addition to the family's phrase set). Lock: time suffix
  trails; present tense.
- **N3 — "did not {verb} any {instrument}"** ("did not hold any
  swaps"). The verb slot interrupts frame and instrument →
  **NEAR leg**: `did NEAR(w) {instrument}` is not the form; the
  construction's legs are the denial frame ("did not … any")
  and the instrument, interruption = the verb phrase (1–3
  tokens: hold / enter into / engage in). Standing form: the
  anchored NEAR pairs of tranches 1–2 (`not NEAR(10)
  derivatives/swaps/forwards`) price this interruption family;
  the phrase form survives only where the verb is fixed by the
  specimen (T6: "did not hold any derivative instruments").
  Lock: time suffix; past tense by construction (the lock is
  the date position, not the tense).
- **N4 — "the amounts of {descriptor} {instrument} were
  {immaterial_term}"** ("the amounts of outstanding swaps were
  immaterial"). Contiguous, but the construction asserts an
  **amount, not an absence** — it is the generator's immaterial
  sentence inside the nonuse typing, priced R-D7 at the register
  (a held-but-trivial position). Form: **phrase leaf as a
  composition leg only** ("amounts of … were immaterial" is not
  authored; the immaterial family composes over anchored hits,
  tranches 2/5 terms). Lock: none of its own — it inherits the
  host assertion's date.
- **N5 — "was not a party to any {instrument}"** ("was not a
  party to any swaps"). Contiguous frame "not a party to any
  {instrument}" → **phrase leaf** ("not a party to any" +
  instrument is two-part; the authored form is the full phrase
  per class: "not a party to any swaps" and siblings — stands
  as an inventory addition beside N2). Lock: the sentence's own
  date position; present form "is not a party to any …".
- **N6 — "{verb} no {descriptor} derivative positions"**
  ("held no derivative positions"). Contiguous gen-class core →
  **phrase leaf** (T6: "held no derivative positions", "had no
  derivative positions"; lock forms "has no derivative
  instruments/positions" in the T6 lock slot).
- **N7 — "No {portfolio_term} were {verb} … for hedging
  purposes"** ("No derivative instruments were held … for
  hedging purposes"). The verb slot and the purpose tail
  interrupt and extend the core → **NEAR leg** (frame "no
  {portfolio}" × instrument, interruption = the passive verb
  phrase), and the purpose tail marks the construction
  policy-scoped: it prices with the §B family, not as a class
  denial entire. Lock: time suffix.

## B. hedge_no_trading_templates (25 templates → 8 constructions) — the purpose-scoped family

These assert non-use **for a purpose** (trading / speculative),
not non-use of the class — the register's purpose-scoped denial
shape (R-B8 side: a policy statement is not a class INACTIVE
leg; the Cooper FY2000 cp specimen is their register instance).
They inventory as nonuse constructions with their scope named
on their face; none authors a standalone class leaf.

- **P1 — "does not {verb} derivative transactions/instruments
  for trading (or speculative) purposes"** — verb slot
  interrupts → NEAR leg (denial × derivatives, interruption =
  verb + object span), purpose tail contiguous.
- **P2 — "does not {verb} derivatives for speculative
  investments / trading profits"** — same leg, shorter tail.
- **P3 — "does not conduct proprietary trading in derivatives"**
  — contiguous → phrase form ("does not conduct proprietary
  trading in derivatives"), purpose-scoped.
- **P4 — "derivatives are {verb} solely/exclusively for hedging
  …, not for trading/speculation"** — the positive-frame
  variant: use asserted, purpose denied. NEAR leg (derivatives
  × hedging with the not-tail in span); prices as a use-side
  construction with a purpose denial, never as nonuse.
- **P5 — "policy prohibits / forbids / against using
  derivatives for speculative trading"** — the policy frame:
  contiguous policy phrase ("policy against using derivatives
  for" family), NU-5's home; a policy leaf is a context leaf
  under the cascade rule (mention of a policy is not the
  filer's position population).
- **P6 — "no derivative transactions are {verb} for trading or
  speculative activities" / "no derivatives are {verb} for
  trading accounts"** — passive frame, verb slot interrupts →
  NEAR leg.
- **P7 — "all derivative transactions/activities are {verb} for
  hedging purposes (only), not for trading"** — as P4.
- **P8 — "the use of derivatives is restricted/limited to
  hedging, excluding speculative positions"** — contiguous
  frame → phrase form, policy-scoped like P5.

## C. comparative_no_outstanding (4 templates → 3 constructions) — nonuse with a prior-position tail

The structural zero: present nonuse asserted, the prior year's
position stated in the same sentence. The assertion family is
nonuse; the tail is the closure family's composition partner
(the plan's EXITED composition reads this family from both
sides).

- **C1 — "{verb} no {descriptor} {instrument}, {comparison}
  {amount} in the prior year"** ("held no outstanding swaps,
  compared with $180.0 million in the prior year"). Core as N1 →
  **phrase leaf** (T6 core), the comparative tail a separate
  composition leg (comparison phrase × prior amount); the
  amount in the sentence is the prior year's — the pass-2
  misattribution trap is this construction's named hazard.
  Lock: time prefix (the assertion's own year in date
  position) — the lock is what assigns the zero to the current
  year and the amount to the prior.
- **C2 — "there were no {descriptor} {instrument} {time_suffix},
  {comparison} {amount} at year-end {prev_year}"** — as C1 with
  the lock trailing.
- **C3 — "{instrument} {historical_phrase}, which had a
  {amount_prefix} of {amount}, reached {termination_noun} by
  year-end {year}"** — the closure-worded variant: the
  construction's head is a termination noun, so it inventories
  here for its nonuse assertion and cross-references lane 10's
  closure family, where its termination leg is authored.

## Census facts for the inventory's other legs

- The generator carries **no NPNS construction and no
  potential-only construction**: NU-3 and NU-4 have no
  generator-leg home. Their constructions enter the inventory
  from the corpus source (lane 03's mined templates) or not at
  all — a gap in the generator leg, stated as such.
- The generator's nonuse lock is **the time slot and the
  tense**, entire: every template carries {time_prefix} or
  {time_suffix}, and the present-usage word (currently / now /
  presently) appears in none of them. The word-lock is a
  corpus-side form (T6's lock addendum authors it from filing
  prose, not from the generator).
- Form split across the 18 constructions: 8 phrase-form
  (N1, N2, N5, N6, P3, P8, C1, C2 — C1/C2 sharing N1's core),
  7 NEAR legs (N3, N7, P1, P2, P4, P6, P7 — every one
  interrupted by a verb slot or a passive frame), 1
  composition-only (N4), and the policy frames (P5, P8) are
  context leaves under the cascade rule whatever their form.
