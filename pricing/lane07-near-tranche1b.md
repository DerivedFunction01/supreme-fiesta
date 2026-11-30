# Lane 07 — NEAR tranche 1b (anchored re-expression of tranche 1's unmarked shapes)

Owner rule (2026-11-30, SPEC §7): every EFTS probe anchors to a derivative or
hedging term. Tranche 1's 13 unmarked tuples dropped the specimen sentences'
anchors and kept only the intervening spans; this tranche re-expresses the
same 13 shapes with the anchor restored as an operand. Same specimens, same
families, same roles as tranche 1 (`pricing/lane07-near-tranche1.md`, anchor
audit at its head). Standing valid forms only: bare-token NEAR, width in the
query, no quoted operands, no parenthesized groups. Widths are the specimen
span plus a small margin, stated per tuple. Counting is lane 02's (era-grid
form, FY1996–2008, era split pre-133 / FAS 133, firing bodies' keys returned);
survivors stage at lane 13. A count is a price input, never a state.

## Nil-at-anchor family (was: no / agreements / instruments / longer spans)

The specimen sentences state non-use over an instrument list; the anchor is
the instrument noun.

- ("nil-no-swaps", "gen", "near", "no NEAR(6) swaps", "lane07-near-t1b", "spot") — Transmation 99302 FY2001: "no interest rate swap agreements in place" (span no→swaps 3; width 6 also reaches the closed-book "no longer holds swaps" span, folding tranche 1's nil-no-longer shape into the per-instrument nil set).
- ("nil-no-forwards", "gen", "near", "no NEAR(5) forwards", "lane07-near-t1b", "spot") — Middleby 1144204 FY2005: "had no forward and option purchase contracts outstanding" (no→forward 1).
- ("nil-no-options", "gen", "near", "no NEAR(5) options", "lane07-near-t1b", "spot") — same Middleby sentence, the option leg (no→option 3).
- ("nil-derivative-outstanding", "gen", "near", "derivative NEAR(4) outstanding", "lane07-near-t1b", "spot") — Optical Cable 1000230 FY2004 form family: "derivative financial instruments … outstanding" under negation in the same span; anchor "derivative" restored.

## Position-at-anchor family (was: contracts-outstanding control, contracts-purchase, remains-effect)

- ("pos-swaps-outstanding", "gen", "near", "swaps NEAR(2) outstanding", "lane07-near-t1b", "control") — the anchored control pair, swap leg.
- ("pos-forwards-outstanding", "gen", "near", "forwards NEAR(2) outstanding", "lane07-near-t1b", "control") — the anchored control pair, forward leg.
- ("pos-purchase-grain", "cp", "near", "purchase NEAR(4) grain", "lane07-near-t1b", "spot") — Seaboard 88121 FY1996: "net contracts to purchase 5.1M bushels grain"; anchor is the underlying (grain), the class term.
- ("pos-swap-effect", "ir", "near", "swap NEAR(4) effect", "lane07-near-t1b", "spot") — Middleby 1144204 FY2005: the Feb 2003 swap "remains in effect through December 2005"; anchor swap, the future-maturity sentence's position end.

## In-year closure family (was: terminated / settled / matured spans)

- ("exit-swaps-terminated", "gen", "near", "swaps NEAR(4) terminated", "lane07-near-t1b", "spot") — Albertson's 3333 FY1999 form family (ASC swap terminated in-year).
- ("exit-swaps-settled", "gen", "near", "swaps NEAR(4) settled", "lane07-near-t1b", "spot") — the settlement-verb variant.
- ("exit-swap-matured", "ir", "near", "swap NEAR(4) matured", "lane07-near-t1b", "spot") — Transmation 99302 FY2001: the $5M tranche's in-year (Feb 2001) maturity is what makes the row EXITED.

## Practice / permission family (R-B8 false friends, anchored)

A false-friend price needs an anchored population to be a false friend of;
these fire on the programme sentences themselves, anchor included.

- ("practice-time-swaps", "gen", "near", "time NEAR(8) swaps", "lane07-near-t1b", "false_friend") — "from time to time … interest rate swaps" programme span (Seaboard 88121 FY1996 ir form family; span time→swaps ~7).
- ("practice-time-forwards", "gen", "near", "time NEAR(8) forwards", "lane07-near-t1b", "false_friend") — the forward leg of the same form.
- ("practice-periodically-forward", "fx", "near", "periodically NEAR(5) forward", "lane07-near-t1b", "false_friend") — Tetra Tech 831641 FY2003: "We periodically enter into forward exchange contracts…" (periodically→forward 3).
- ("practice-may-swaps", "gen", "near", "may NEAR(5) swaps", "lane07-near-t1b", "false_friend") — the permissive form's span, anchored ("may enter into … swaps").

## Staging classification (owner rule, 2026-11-30; SPEC §7 — cascade leaves anchor for usage and activity)

A leaf composed into a class cascade must return the filer's own
position/activity population; a mention-finding query is a context/
population leaf, never a cascade leaf. Applied per tuple — survivors stage
at lane 13 under this classification, and every tuple above already carries
its literal EFTS query expression in the record, per the companion rule:

- **Cascade candidates** (the filer's own position/activity population):
  pos-swaps-outstanding, pos-forwards-outstanding (position held at the
  anchor), pos-purchase-grain (own purchase position), pos-swap-effect
  (position continuing in effect), exit-swaps-terminated, exit-swaps-settled,
  exit-swap-matured (own in-year closure activity).
- **Context/population only** (never cascade leaves): the nil family entire
  (nil-no-swaps, nil-no-forwards, nil-no-options, nil-derivative-outstanding)
  — these return the filer's stated non-use population for INACTIVE-side
  discrimination, not a usage population; and the practice family entire
  (practice-time-swaps, practice-time-forwards, practice-periodically-forward,
  practice-may-swaps) — false-friend populations, priced so the cascade does
  not fire on them.

## Counting request (to lane 02)

Count each tuple over the era stock (FY1996–2008) in the era-grid form of
run l07era, split pre-133 (FY<2001) / FAS 133 (FY2001–2008), firing bodies'
keys returned for pricing against gold at lane 13. Fifteen tuples. On the
return, yield is reported for tranche 1's anchored subset and tranche 1b
together, per family.
