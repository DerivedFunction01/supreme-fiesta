# The instrument-menu family — pairwise clique decomposition, priced (lane 14, 2026-12-02)

## The construction, stated as a named family

A derivatives disclosure sentence of the form *"Derivative
instruments, including interest rate swaps, caps, floors and
collars, with aggregate notional amounts of…"* is a **menu**: a
list of instrument nouns from one class's set, closed by a
position term. The wide-window treatment — one leaf spanning
the list at NEAR(15)+ — prices the span. This family prices the
**pairs** instead. In the real sentence every adjacent pair
sits 1–2 words apart and the position term sits next to the
list's tail, so no pair needs a wide window; the construction
is evidenced by the pairs firing **jointly in one filing** (the
clique), never by any pair alone.

Template source: generator2's archetype stock
(`acct-cik-scout2/main/old/old2/generator2.py` +
`defs/scenario_definitions.py`) supplies the menu templates;
the per-class instrument noun sets are the defs layer's
(`database_filter/defs/`, the inventory reconciled in
`pricing/instrument-reconciliation.md`).

**Pair classes** (per class, nouns from that class's set):

- **Instrument–instrument adjacency pairs** — every unordered
  pair of the class's instrument nouns at **NEAR(5)**: in a
  comma list, neighbours sit ~2–3 tokens apart and skip-one
  pairs ~4–5 in either order; the end-to-end pair of a
  four-item list (~6) is the only casualty, and sub-clique
  scoring does not need it.
- **Instrument–position pairs** — every instrument noun at
  **NEAR(6)** to the class's position anchors {notional,
  "fair value"}: the list's tail instrument sits ~4–5 tokens
  from the position term; the head instrument spans the whole
  list, which is exactly why the priced unit is the conjunction
  (below) and not any single pair.

**The priced unit is the conjunction over accession-level hit
sets** (lane 02's hit stores; counts alone cannot intersect).
A filing is a clique hit for a class when (i) at least one
instrument–position pair fires in it, and (ii) the
instrument–instrument pairs firing in it connect at least two
instruments. Sub-cliques score by connected-component size —
2 (a two-instrument list is the same construction with fewer
members), 3, 4+ — each size priced separately.

**Seeding-rule status:** the pairs are combination-only
features. Singly they are weak co-occurrences and their single
prices will look like rejections — provisional, revivable in
combination, the rule's exact case. No pair is adopted or
dropped on its single price.

**Checklist reconciliation (owner-discoveries checklist):**
item 3 — no pair is a bare-phrase peel; every pair is anchored
to two instrument nouns, or to an instrument noun and a priced
position anchor. Item 5 — the family is the combination form
itself; single-pair rejections are provisional by construction.
Item 6 — every leaf's bound is in the leaf: both operands are
named instrument nouns from one class's set (the class bound),
or the instrument noun plus the position anchor (the
derivative-context bound). Class attribution rides the noun
sets, which are class-specific by construction.

## The price

Noun sets and pair counts (mechanical over the defs-layer
sets):

| class | instrument nouns | instr–instr pairs @5 | instr–position pairs @6 (×2 anchors) |
|---|---|---|---|
| ir | swap, cap, floor, collar, swaption, future, forward, option (8) | 28 | 16 |
| fx | forward, option, swap, future, collar (5) | 10 | 10 |
| cp | future, forward, option, swap, collar (5) | 10 | 10 |
| eq | option, warrant, forward, swap (4) | 6 | 8 |
| cr | swap, protection, participation, guarantee (4) | 6 | 8 |
| **total** | | **60** | **52** |

- **Counts:** 112 new leaves at their one construction width
  (no stepping — width is by construction, 5 and 6 as above) =
  **112 leaf-counts = 5,600 cells**, one to two tranches at
  lane 02 in the standing form (counts + accession-level hit
  sets — the hit sets are the deliverable the scoring runs on).
  cr is the thinnest menu class (its instruments are contract
  names more than menu nouns); it is included at the same form
  so its price is measured, not assumed.
- **Gold specimen base:** one body-side mining pass over the
  held body stores for the menu pattern (≥2 instrument nouns
  from one class's set inside a sentence window, closed by a
  position term), run against the register's gold heads —
  ACTIVE carriers sized by the pass, INACTIVE gold as controls.
  No EFTS cost; the pass is a venue-light scripted run at this
  seat.
- **Scoring:** one scripted pass at this seat over lane 02's
  accession-level hit stores: per class, per sub-clique size
  (2 / 3 / 4+), precision and recall on the gold base.
- **The comparison it is priced against:** the same gold
  specimens under the incumbent wide-window forms — for cp,
  `commodity NEAR(15) instruments` (document-side price
  P .667 / R .194 standing in the instruments account); for
  the other classes, the best NEAR(15) list-spanning form in
  each class's account, named in the scoring run. Clique P/R
  vs incumbent P/R on identical specimens is the family's
  verdict surface; a class whose clique does not beat its
  incumbent keeps the incumbent and the pairs stay
  combination-only stock.

**Adoption form on the price:** per class, the clique (at its
best sub-clique size) enters the class's cascade composition
as a SynergyRule — a combination whose members are pairwise
leaves — replacing the wide-window list leaf it beat, or
standing beside it where the prices split by sub-clique size.
Nothing fires until the coordinator takes this price.
