# Generative statement template family — register and dimension prices (lane 11)

Commission: coordinator successor II, owner direction
2026-12-03. Hypothesis under test: precise usage statements
compose from slots — [subject] [adverb?] [verb] [risk prefix]
[derivative core] [suffix] — so any attested verb crossed with
any instrument yields a candidate realization leaf.

Generator: pricing/family_gentemplate_generator.py.
Inventories: pricing/family_gentemplate_extract.py +
family-gentemplate-inventory.json (gold-attested only, ACTIVE_YE
chain-head evidence; ACTIVE heads 5,058 at extraction).
Register: pricing/family-gentemplate-register.json (234 leaves).
Counts queue: pricing/family-gentemplate-queue.json (lane 02,
counts-first; only leaves passing the count screen — nonzero
counts in their class partitions — go to hit sets). Pricing of
record for the cascade is lane 14's by the chain method; lane
03 rates on landing. Prices below are this seat's
register-evidence dimension prices (chain heads), the form in
which the owner question — does the template generalize — is
answered per slot dimension.

## Slot inventories (attested)

- **Subjects** (context dimension only — the register's
  self-reference list; never crossed into leaves): the company
  1,753 ACTIVE evidence rows, we 415, management 324, the
  registrant 223, the partnership 112, the corporation 65,
  the bank / the fund / the trust ~60 each.
- **Adverbs** (the present-usage lock words and kin):
  currently 92, presently 8, now 16; periodically 32, from
  time to time 31, regularly 10, occasionally 11; generally
  144, primarily 242 (manner, not lock).
- **Verbs** (ACTIVE evidence rows): entered into 514, enters
  into 271, use 539 / uses 275 / used 397, purchase 712 /
  purchases 362 / purchased 625, sell 280 / sold 363, holds
  170, utilizes 65, engage in 15, maintains 17, employs ~6.
  (held 1,376 and carries 1,411 are contaminated counts —
  "held for trading", "carries at fair value" are measurement
  prose, not usage verbs; both are excluded from the verb
  slot and priced below as the contamination specimens.)
- **Instrument phrases** per class (prefix+core+suffix,
  attested; top forms): ir — interest rate swaps 985, swap
  agreements 286, caps 112, contracts 147, futures 85; fx —
  currency forward 384, foreign currency forward contracts
  257, currency swaps 280, foreign exchange contracts 271,
  currency options 70; cp — commodity contracts 167, futures
  143, swaps 53, derivative contracts 38; cr — credit
  derivatives 121, credit derivative 52, credit default swaps
  (in the phrase stock); eq — equity swap 59, contracts 58,
  options 46, warrants 24.

## Generation rule (on the register's face)

Leaves = 8 verb forms (entered into, enters into, use, uses,
hold, holds, purchase, maintain) × the class's attested
instrument phrases (ir/fx/cp 6 each, cr 4, eq 6) in the
attested contiguous shape (entry verbs take the a/an article
form before singular phrases; plural phrases bare), plus 10
adverb-lock NEAR leaves (currently/presently NEAR verb NEAR
derivative, terminal anchor the core token). **Cap: 234
leaves.** A leaf whose exact text (article form included)
appears in ACTIVE evidence is **attested**, marked with up to
3 seed keys: **54 attested**. The other **180 are
generated-unattested — the test population**, named as such in
the register and the queue. Realizations are EFTS-legal:
contiguous forms as exact quoted phrases; the lock leaves as
bare-token NEAR chains (no quoted operand inside NEAR).

## Dimension prices (register-evidence basis; ACTIVE share of decided rows)

**Verb dimension — the template's load-bearing slot, and it
is a morphology slot.** Verb NEAR(6) any class core:
- enters into **0.741**, uses **0.764**, utilizes 0.676,
  entered into 0.586 — inflected forms (third-person singular
  present, past) carry.
- use **0.175**, hold **0.126**, held 0.120, purchase 0.228,
  utilize 0.163, engage in 0.102 — the bare/infinitive forms
  collapse: they live in capability and policy prose ("may
  use", "to purchase commitments", "does not engage in").
  **Correction (2026-12-04, lane 14's rev2 shard-A body
  pricing, pricing/gentemplate-rev2-scoring-20261204.md):**
  this dimension priced the verb in NEAR-window form. In
  contiguous exact form on bodies, use/uses both carry
  (pooled .863/.923; the five shard-A adoptions are all
  use/uses forms) — the bare-use collapse is a property of
  the window form, not the lexeme. The collapse stands for
  hold/holds/purchase/maintain, which are near-absent from
  bodies as exact phrases (on-frame n ≤ 25 each).
- maintain ~0.00 in window form (sub-floor), employ ~0.00,
  sell 0.531 / sells 0.600 (thin), carries 0.506
  (contaminated both sides, as flagged).
So generation generalizes **only across the inflected forms**:
the same lexeme in bare form is a different leaf with the
opposite price. A generator that crosses lexemes without
their attested inflection manufactures the collapsed half of
the family.

**Core/phrase dimension** (any verb, phrase present):
ir 0.541, fx 0.570, cp 0.389, cr 0.239, eq 0.280 — the
instrument phrase alone is class context, never a realization
(fires across INACTIVE evidence quoting the phrase), exactly
as the chains require: realization is verb × phrase, priced
at the intersection, dimensions kept separate.

**Adverb-lock dimension:** currently-locked verb+core
statements price 0.097 ACTIVE (97 INACTIVE / 11 ACTIVE) —
the lock marks **statementhood, not use**: present-locked
statements are where non-use attestations also live ("currently
holds no…" family), so the lock's price is as a form gate
(locked statement vs historical/potential), state-neutral.
From-time-to-time locks 0.062 — capability form, potential
chain, as before.

**Crossings that collapse (generated-unattested, fired on
evidence):** the entry-verb × plural-core crossings without
the article/singular shape — "entered into interest rate
caps" (generated form) fires 6 INACTIVE / 0 ACTIVE, because
the attested shape is "entered into an interest rate cap
agreement": the generator's plural-bare crossing is a form
defect the test itself exposes, named for the generator's
next revision (entry verbs cross with singular+article or
with suffix-bearing phrases, not bare plurals). Attested
leaves skew ACTIVE as priced (uses × interest rate swaps
17/0; uses × commodity futures 7/0 +1 EXITED; entered into ×
interest rate swaps 10/1 +2 EXITED).

## Answer to the owner question, per dimension

The template generalizes **conditionally**: subject is
context (priced, not crossed); the adverb lock is a form gate
(state-neutral); the instrument phrase is class context
(0.24–0.57 alone); and the verb slot carries the realization
**only in its attested inflections** — crossed bare, the same
template manufactures potential-prose leaves at 0.10–0.23.
Generated-unattested crossings are therefore a legitimate
candidate population exactly when the crossing preserves the
attested shapes (inflection, article, suffix); the counts
screen at lane 02 and lane 14's chain pricing decide them
leaf by leaf, with the dimension prices above as the prior.

Bycatch, for lane 13: 4 register rows carry a malformed state
value (a prose string beginning "UNRESOLVED - Amendment No.
1 supplies Part III…" in the state field, surfaced by the
held-dimension counter). Named here; the register's cure is
lane 13's.
