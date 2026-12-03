# Instrument-inventory reconciliation — tagging defs vs counted leaf stock (lane 14, 2026-12-02)

## Findings

- The tagging's instrument inventory was enumerated from the defs layer itself
  (acct-cik `database_filter/defs/`: the five class modules plus
  `derivatives_core.py` and `shared_context.py`; AST literal extraction with
  fragment expansion): **238 instrument forms** across the five classes.
  Matched against the counted stock (harvest counts, 669 ids, queries via
  `harvest/leaves.json`), the vocabulary intake (97) and the delta register
  (180 rows on disk): **114 forms carry a counted leaf** (phrase- or
  NEAR-form), 13 stand only in the delta register, 4 only in the intake's
  NEAR neighbourhood, and **107 have no counted leaf**.
- Of the 107: **46 are sensible forms** queued as own leaves for lane 02
  counts; **13 delta-only forms** are queued to be counted on our side (the
  delta register's "live-verified" basis is not a count); **6 CP forms are
  purely nonsensical compositions**, grouped into 2 OR packs under the
  owner's pack rule; **10 CP contract forms are physical-sense** and route
  to lane 11's non-use family; **4 forms are ambiguous on their face** and
  are named for specimen pricing; the remaining **28 are extraction
  residue**, excluded with basis below (organizations, test strings,
  restriction negatives, enumeration phrases, state phrases).
- The coordinator's two named gaps verify at this seat: (1) "interest rate
  option(s)" — no counted leaf carries the contiguous phrase and no defs
  literal carries it either (the tagging composes it adjective × base); it
  is queued as a standalone leaf. (2) The delta-only set is real and
  FX-heavy: the plain FX instrument names (foreign exchange swap / option /
  derivative, foreign currency option, euro forward, forward foreign
  exchange contract) stand only in delta packs, never counted by us.
- Era-shaped gap: **eurodollar futures / eurodollar options** (ir) — the
  LIBOR-era exchange contracts, wound down into the June 2023 cessation.
  Queued with the era split stated on the leaf: full counts pre133 through
  offsetting, ~zero expected in asu2017; the split is the finding either
  way. No counted leaf carries "eurodollar" at all today.

## The queue

`pricing/instrument-intake-queue.json` carries the machine form: 46 own
leaves (per class, with era splits and notes), 13 delta-only forms to count,
2 nonsense packs, the physical-sense family for lane 11, 4 ambiguous forms
for specimen pricing, and the excluded residue with its bases.

## Nonsense grouping (owner's pack rule, as amended)

- `cp.nonsense_exotic_underlier_x_instrument` — avian forward price
  arrangements, fish-linked call contracts, ginger related put option,
  mackerel price contract, zucchini index contract. Kind: the generator's
  cross-product composes every underlier with every instrument base; these
  pairings have **no listed market and no attested pairing** — the
  underlyings are real words in the commodity vocabulary (source E's long
  tail) but no market carries a contract on them in these forms. One OR
  pack, each member bounded as always; at ~zero the group closes at one
  query's cost, and material hits unpack it for specimen pricing.
- `cp.nonsense_false_friend` — marble floor. Kind: false-friend
  composition (a building material × the floor base); its live sense is
  construction. Packed alone, bounded `NEAR(15) derivative`, because its
  hit mode differs — hits are expected and read as false friends.

## Commodity + contract three-way split (owner's addition)

- Derivative-sense (own leaves, counted as instruments): the freight
  family (freight swap, forward freight contract, freight forward
  contract, container freight derivative — the FFA market is real), the
  power spreads (spark spread, dark spread), natural gas cap, power
  forward, salmon price swaps.
- Physical-sense (lane 11, non-use side; never packed, never instrument
  evidence): commodity fixed price contracts, commodity price contracts,
  fixed-price contract, electricity forward purchase contracts, physical
  delivery contract(s), physical forward agreement(s), physical forward
  contract(s) — the NPNS-adjacent purchase/sale family.
- Ambiguous on the face (specimen pricing, never assigned by the word):
  natural gas forward sale. (Foreign exchange lock contract, fx "cap
  contract", and ir's floating rate hedge contract are likewise named
  ambiguous in their classes.)

## Excluded residue — bases

- Organizations / market infrastructure are not instruments: CFTC, NFA,
  FIA, OCC, ISDA, the CBOE and LIFFE name fragments, "ICE futures" as an
  exchange name.
- Defs-source test-string fragments ("…derivatives tests:") are the
  tagging's own test labels.
- The fx crypto/digital/virtual/single-currency forms are
  **restriction-lookbehind negatives**: `fx_regex` excludes those senses of
  "currency" by lookbehind — they are the tagging's negative space, not
  its inventory, and counting them as tagging forms would invert the defs.
- Eq enumeration phrases ("equity options, warrants and futures" and kin)
  are filing sentences listing several instruments; their constituents'
  leaves cover them.
- "Warrant accounted for as a liability", "option(s) granted" are state /
  programme phrases, not instrument forms.
- Cross-listings (asset swap in eq_regex; the forward-rate family in
  fx_regex) are counted once at their home class.

## Reconciliation line — owner-discoveries checklist

- Item 2 (commodity underlyings are specific names, never the generic word
  alone): the CP queue names specific underlyings throughout; the generic
  compositions the generator produced from the vocabulary's long tail are
  exactly the nonsense pack above — grouped and priced as a group, never
  leaf by leaf, and the physical-sense family is split out by sense, not
  by the word "contract".
- Item 6 (every form bounded in the leaf itself): every queued leaf is a
  class-phrase or named-instrument form carrying its own bound; the pack
  queries bound each member the same way; no unbounded form is queued.
- Item 3 (a bare-phrase peel is not a hit) is the standing caution on the
  ambiguous set: those four forms are priced on specimens, not assigned.

## Method and limits

Extraction is literal-based: forms the tagging composes purely by
concatenation at build time (adjective × base with no literal anywhere)
are caught only where a literal or the coordinator's pass names them —
"interest rate option(s)" entered the queue that way. Coverage matching is
phrase-containment, then NEAR word-set containment within a single query;
a word-set match is recorded as NEAR-form coverage, the weaker tier.
Counts fire at lane 02; nothing in this account is a count.

## The physical-contract family at J-N1 (lane 11's account, 2026-12-02)

The physical-sense forms routed out of this reconciliation stand
in lane 11's beacon-chain account (`pricing/nonuse-chains-
beacon-2026-12-02.md`) at junction J-N1 as a **named, unpriced
sibling branch** to the NPNS election (N1c). The pricing rule,
as routed by the coordinator and recorded here at the family's
home: a fixed-price purchase contract is physical procurement
evidence; it carries derivative-side weight only through an
explicit NPNS exception or a stated derivative election in the
same evidence. The branch prices at J-N1 when this
reconciliation's split lands — the intake queue is fired at
lane 02, and the physical-contract subset prices on its counts'
return under that rule, per branch, on its own basis.
