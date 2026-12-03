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

## Extension (owner, 2026-12-02) — more bases, fired

The clique treatment extends to the option-family bases.
Class-bound treatment per base, since the bases are not
class-neutral: calls and puts join the ir/fx/cp/eq sets as
bare bases (their class rides the set membership and the pair
partner — the bound named in each leaf); **spreads enter only
in compound form**, the class adjective as an AND leg —
credit spreads → cr, crack spreads → cp, call spreads → eq
(the defs stock's own forms: cp_regex "(?:dark|crack|spark)
spreads?", eq_regex "call spreads?"); **bid-ask is excluded
by name as noise**. Options were already members of the
ir/fx/cp/eq sets; the underlier-bound forms (equity options,
commodity options, currency options, index options) ride
their class sets through that membership. Register:
`pricing/tuning-menu-clique-ext.json` — **87 leaves = 4,350
cells** (ir 21, fx 15, cp 24, eq 21, cr 6; pairs involving at
least one new base, plus the new bases' position pairs),
fired at lane 02 on the coordinator's word with the base
family, same hit-set deliverable.

## More constructions — candidates, priced, not fired

The same geometry (a span that defeats one leaf's window,
members pairwise-close) stands in other list-shaped
constructions in the defs/generator stock. Each is priced as
a candidate in the family's form: the fired pair sets (base
112 + extension 87) are reused free; the new leaves are the
construction's frame anchors; scoring is the family's scoring
with the strata below.

- **C1 — "consisting of / comprised of" enumerations.** Frame
  anchors: {consisting, comprised} NEAR(4) each class noun —
  2 frames × 31 members (base + extension sets) = **62 leaves
  = 3,100 cells**. The enumeration's members then price
  through the fired clique unchanged.
- **C2 — "such as" menus.** Frame anchors: "such as" carried
  as an AND leg with noun NEAR(4) noun is not the form; the
  candidate's leaves are `such NEAR(3) <noun>` per member —
  **31 leaves = 1,550 cells** — plus the fired clique over the
  listed members.
- **C3 — Item 7A opening instrument menus.** No new leaves:
  the fired sets scored with the firing restricted to the
  Item 7A span, a body-side scoring restriction over the held
  bodies (one scripted pass at this seat, no EFTS cost). The
  candidate's price is the scoring pass alone.
- **C4 — Hedge-programme enumerations** ("we use X, Y and Z
  to manage…"). Frame anchors: {use, uses, used} NEAR(4) each
  member + manage NEAR(8) member — priced at **62 leaves =
  3,100 cells**. Checklist item 1 caution named on the
  candidate: programme prose is the capability-adjacent form,
  so C4's earning form is expected to be its position-carrying
  stratum only; the strata decide, not the prior.

Each candidate fires only on the coordinator's word, in this
order of expected value: C1, C2, C4, C3 (C3 last because its
evidence is scoring-side only).

**Priced-vs-authored delta (recorded 2026-12-02, the tuning
pass's correction form):** the candidate prices above were
computed on a member census of 31; the true per-class member
census (base sets + extension bases, counted per class since
the class rides the member's set) is **37** (ir 10, fx 7,
cp 8, eq 7, cr 5), and C4's verb set {use, uses, used} is
three distinct EFTS tokens where the price assumed two
frames. On the coordinator's word for the corrected total,
C1/C2/C4 were authored and fired at: C1 **74 leaves**
(priced 62), C2 **37** (priced 31), C4 **148** (priced 62) —
**259 leaves = 12,950 cells against the priced ≈155 /
≈7,750**. The trim (dropping "used") was declined by the
coordinator on the merits: the past-tense programme form is
substantively the tense the EXITED side of the family reads.
Registers: `pricing/tuning-menu-c1.json`,
`pricing/tuning-menu-c2.json`, `pricing/tuning-menu-c4.json`.
C3 stands as designed (no fire; a scoring restriction on the
fired sets).

## The boilerplate gradient — strata of the scoring

A bare list of derivative bases is disproportionately
boilerplate or definition (the stock "derivative instruments
include…" sentence lives in policy notes and glossary prose),
so no clique price is reported unstratified. Every clique
firing is stratified by:

- **(a) Position stratum:** position-pair present (the full
  clique form) vs **menu-only** (adjacency pairs firing with
  no instrument–position pair in the filing).
- **(b) Frame stratum:** definitional frame present vs absent,
  the frame source being **lane 03's definitional pricing —
  `refer.py` DEFINITION_INDICATORS** (defs layer). This seat
  consumes lane 03's detector output; no second detector is
  built. **Detector identity, for citation:** acct-cik
  `database_filter/defs/refer.py`, `build_definition_regex`,
  compiled as DEFINITION_INDICATORS, run unmodified in form
  (2); form (1)'s EFTS counts are its projection (tokens
  {defined, definition, means, represents, refers} at NEAR(6)
  from a class term; lane 02's fire, run
  derivative-efts-counts-defprice-20261202T211706Z).
  **Emit form as confirmed by lane 03 (2026-12-02,
  definitional pricing spec addendum, its local master
  ce33cb8a): span-level** — one row per instrument sentence:
  accession, risk_class, sent_start/sent_end (character
  offsets into the fixture-store body_text), is_definitional,
  instrument_term; the accession-level roll-up (counts,
  definitional share, definition_only) rides in the same file
  set. The stratum's **PRESENT test**: a definitional
  sentence's span intersects a menu window. A definitional
  hit is an instrument-anchored definitional sentence — the
  frame measures the prose manner inside the window, not the
  pair's own term — which is the boilerplate gradient's
  intent. **Text basis:** this seat's body-side menu windows
  are computed as character spans over the same store
  body_text the offsets index (the detector's basis, adopted
  at this seat), so the intersection is exact; the
  accession-level roll-up is the (b) form wherever only
  accession-level data exists (the EFTS hit-set scoring),
  named as the coarser stratum there. **The basis string,
  named by lane 03 (2026-12-02):** the one cleaning path —
  `mine_full.html_to_text`, as `kmeans_extract.body_text`
  applies it over the decompressed blob: UTF-8 decode with
  errors=replace; an HTMLParser extractor (tags stripped,
  character references decoded by the parser,
  convert_charrefs), text parts concatenated; then whitespace
  fully collapsed — body_text is
  `" ".join("".join(parts).split())`, every whitespace run a
  single ASCII space, no newlines. Offsets index that
  collapsed string in its original case; consumers lowercase
  after the fact. This seat's scoring applies html_to_text
  identically (the function itself, from its home — not a
  re-implementation), so the bases are the same string by
  construction.
  **Population, named at this seat (2026-12-02): all
  fixture-held bodies (914 accessions)** — a separate detector
  run over the stores at lane 03's seat under commission, same
  emit shape — chosen over the gold-specimen emit riding lane
  13's pricing run, because that emit is a drawn subset and
  the stratum needs flags for every gold accession the
  scoring touches that has a held body; the fixture-held
  population is the maximal, draw-independent joinable set.
  The (b)-stratified prices are therefore computed on the
  gold ∩ fixture-held population and are named as
  sub-population prices wherever they report; the (a) stratum
  and the pooled prices run over the full gold. One detector,
  one run, both consumers.

Prices report per class × sub-clique size × (a) × (b). The
owner's expectation, stated as the hypothesis the scoring
tests: the menu-only clique inside a definitional frame
prices near the false-friend side; the position-carrying
clique in a usage frame is the construction's earning form.
Adoption reads the strata, not the pooled price: a stratum
that prices as boilerplate is excluded from the SynergyRule's
firing condition rather than diluting it.

## The standing corrective for clique residue — guard legs (owner, 2026-12-02)

Where the clique's false positives or false negatives do not
separate cleanly on the strata, the corrective instrument is
**another NEAR statement, not a threshold move** — a guard
leg priced as part of the combination. This is the
anti-bleed pattern in NEAR form, and it is the family's
standing corrective: residue is never answered by moving a
stratum cut or a sub-clique size.

Two forms, both priced on the unseparated specimens the
scoring returns:

1. **Positive guard.** The incorrectly-pairing clique must
   ALSO stand near a discriminating context term — the
   pairing is wrong when the pair fires without its context.
   Leaf form: the clique's conjunction plus
   `<context term> NEAR(k)` over the filing, k at the
   construction's own widths (5–6) unless the specimen's
   geometry prices wider. Context terms are named per class
   from the residue specimens: position context (outstanding,
   aggregate, carrying amount) on the earning side;
   valuation-model or definitional context on the
   false-friend side.
2. **Negative pairing.** The pair is discounted when it pairs
   with a named false-friend term instead — the incorrect
   pairing made explicit as its own NEAR leaf, subtracted in
   the conjunction. Leaf form: `<pair operand> NEAR(k)
   <false-friend term>`, the false-friend named per class
   from the FP specimens (the term the incorrect pairing
   actually stands near), and the conjunction reads
   clique ∧ ¬(negative-pairing leaf).

**Pricing protocol.** Guards are stated per class, from the
FP/FN specimens the scoring returns — never in advance of
the residue they address. Each guard's statement names: the
unseparated residue it addresses (the specimens, by class
and stratum), the leg's own leaf form (bounded, per the
checklist's item 6 — both operands named in the leaf), and
its price as an amendment to the clique's conjunction.
**Adoption bar:** a guard is adopted only where it separates
what the strata could not — it prices on the residue subset,
and it must separate there without cutting the strata that
already separated. A guard that merely re-prices the pooled
set is a threshold move in costume and is not adopted.

## Body-side sizing — landed (2026-12-02)

The sizing pass over the held stores (`pricing/menu_sizing_
pass.py`; machine record `pricing/instrument-menu-sizing.
json`) joined **681 held bodies** to gold by accession and
detected the menu pattern body-side (≥2 distinct class nouns
+ a position term inside a 45-token window). Carrier rates
among held gold rows:

| class | ACTIVE held → carriers | INACTIVE held → carriers | carrier sizes |
|---|---|---|---|
| ir | 78 → 30 (38%) | 140 → 7 (5%) | 2–6 |
| fx | 67 → 29 (43%) | 155 → 10 (6%) | 2–4 |
| cp | 64 → 27 (42%) | 158 → 11 (7%) | 2–4 |
| eq | 27 → 14 (52%) | 194 → 26 (13%) | 2–3 |
| cr | 13 → 3 (23%) | 211 → 2 (1%) | 2 |

The gold base for the comparison is real for ir/fx/cp (27–30
ACTIVE carriers each on held bodies), scorable-thin for eq
(14, with an INACTIVE carrier rate of 13% that the strata
must explain) and specimen-thin for cr (3). The EFTS-side
scoring over lane 02's hit sets runs over the full gold, not
only the held bodies; the held-body numbers size the pattern
and stand as the body-side cross-check.

## The chain form — priced beside the clique (owner's mapping, 2026-12-02)

The owner's mapping, verified first-hand in the source and
relayed by the coordinator: **GLUE is our NEAR chain.** In
acct-cik, `derivative_lib.py`'s GLUE_MAP holds the class
modifiers — "interest rate", "foreign currency", the commodity
names, "equity", "credit/default" — and `classify_users.py`'s
chained-instrument logic reconstructs chained instruments:
strip conjunctions/commas, strip other categories' glue, and
the strict instrument matches the residue ("interest rate and
foreign currency swaps" → the IR strict form matches after FX
glue removal). The modifier **distributes** over the conjoined
nouns. `find_hedging_context`'s DOUBLE_BASE_REGEX ("swaps,
locks", "cap and floor") adds that two conjoined bases in one
sentence is itself a context signal.

The EFTS translation, in the owner's form: **one
specific-enough phrase + a chain that connects, at document
level**, priced beside the clique on the same specimens.
Anchor = one strict specific phrase per class (double-quoted,
standalone/AND leg — never inside NEAR, per the settled rule).
Links = the remaining terms — conjoined instrument nouns plus
the class-glue modifiers — each connected to the chain by a
narrow NEAR pair or document-level co-presence, intersected
over hit sets. Topology is a **path, not a complete graph**:
n−1 links against the clique's n(n−1)/2. The chain is the
cheaper form, and the comparison question is where the
clique's extra pairs earn anything the path doesn't. The
chain's target construction is exactly the tagger's:
shared-modifier distribution over conjoined nouns ("interest
rate swaps, caps and floors" — the phrase anchors IR, the
chain connects caps/floors under the same distributed
modifier).

Register: `pricing/tuning-menu-chain.json` — **5 anchor
leaves, 250 cells**. The links are not re-authored: the path
edges are a named subset of the fired clique pairs and the
position pairs are the clique register's own, both reused by
leaf id in the register's note, so the chain's marginal fire
is the anchors alone and its hit sets intersect lane 02's
clique returns. Chain hit, per class: anchor fires ∧ a path
component of ≥2 class nouns ∧ a position pair on a component
noun; sub-cliques by component size 2 / 3 / 4+; strata (a)
and (b) read exactly as the clique's. Adoption per class
against the clique and the wide-window incumbent as before;
a class whose chain matches its clique keeps the cheaper
form, the delta recorded as a price. The DOUBLE_BASE signal
joins the scoring as a body-side context feature on held
bodies — two conjoined bases in one sentence — and carries
no leaf.

## Beacon-anchored chains — the pricing protocol (owner's extension, 2026-12-02)

Lane 11 is re-stating the termination / nonuse / potential-use
families as **beacon-anchored chains with OR junctions**:
semantic forks stand as branches at a node, priced per branch.
When that register reaches this seat, the pricing runs over
this seat's hit-set machinery under the following protocol,
recorded now so the account stands before the register lands:

- **Successive intersections, enumerated link by link.** The
  chain fires as successive intersections over the hit sets —
  anchor set first, then one intersection per link, in chain
  order — and the account reports the set size at each link.
  The closing-in curve is itself evidence: a chain whose set
  collapses at one link is carried by that link (the link is
  the discriminating member and is priced as such); a chain
  that stays wide to the end is document-level noise wearing
  chain dress, and is priced as a population form, not a
  chain.
- **OR junctions price per branch, never pooled.** At each
  junction the branches are enumerated and priced separately
  from the junction node onward; no price is ever quoted
  across a fork. A branch that earns and a branch that does
  not are two prices, and the junction's account names both.
- **The beacon combination keeps two prices.** In the beacon
  combination the beacon node is fixed — it carries class
  certainty — and the chain links carry state semantics
  (termination / nonuse / potential-use). The class price and
  the state price are kept separate in the account: the
  beacon's certainty is never spent on the state question,
  and a link's state price never borrows the beacon's class
  precision. Adoption reads the pair of prices, not a merged
  figure.

The protocol binds the pricing, not the authoring: lane 11's
register is priced as it arrives, junctions as authored.
