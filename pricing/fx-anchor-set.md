# FX priced positive-use anchor set — lane 05's supply for the NEAR-draw form

For lane 02's NEAR leaves under SPEC §7's NEAR-draw paragraph
(commit 2c43015): the anchor side is (needed form) NEAR (known
positive-use terms). Joinable form: `pricing/fx-anchor-set.csv`
(70 rows: form × basis, with panel P/R and register gold fired by
state). All prices are lane 05 pass 1's, on its two bases — basis A
post-2001 (1,000 held bodies; register joined 166) and basis B
pre-2001 (487 register cases, 458 held). Widths are token windows.

## The anchor families

**Carrier anchors** — an fx phrase carrier (any `ph_*` phrase or
the NEAR-15 instrument conjunctions) NEAR an anchor token:
- `designated` — the designation-language stem (filing text:
  "designated as cash flow hedges", "designated as hedging
  instruments", "designated as a hedge of the net investment";
  pass 1 priced the stem). Post-2001: w20 P 1.0 / goldA 26 /
  INACTIVE fired 0; w35 P .977 / 28 / 0. Pre-2001: P .40 / .417 —
  **era-bound, does not price pre-2001** (the era's designated
  language prices P .40 in pass 1's basis B).
- `notional` — post w20 P .969 / goldA 16, w35 P .974 / 21,
  INACTIVE 0 both; pre w20 P .684 / 10, w35 P .640 / 18. Prices
  both eras.
- `fair value` — post w20 P .956 / 28, w35 P .906 / 31; pre w20
  P .633 / 11, w35 P .618 / 20. Prices both eras.
- `outstanding` — post w20 P .933 / 16 (goldE 1), w35 P .939 / 18
  (goldE 1); pre w20 P .688 / 7, w35 P .632 / 9.
- `"foreign exchange" NEAR20 notional` (fxe anchor) — post P .947
  / goldA 9, INACTIVE 0; pre P .857 / 2 — the strongest single
  pre-2001 anchor priced.

**Currency anchors** — a currency specific (the 12 `fx.cur_*`
names) NEAR: `hedg*`/`deriv*` (post w20 P .852 / goldA 17, w35
P .794 / 18; pre P .30 / .40 — **era-bound the other way: does not
price pre-2001**), `deriv*` alone (post .80 / .857; pre .333),
or a carrier phrase (post w20 P .90 / 8, w35 P .938 / 10; pre
.60 / .50).

**Instrument conjunctions (NEAR-15)** — `currency NEAR15 swap /
forward / contract`: post P .729 / .742 / .681, goldA 25 / 35 /
37; pre P .60 / .531 / .481, goldA 25 / 28 / 29. The recall-side
anchor family: they carry the most gold of any anchor form in
both eras.

**Phrase carriers carrying ACTIVE-side prices** (the positive-use
terms themselves; full per-form prices in the CSV): currency
forward (P .868 post / .542 pre), currency swap (.923 / .655),
cross currency swap (.90 / .778), foreign exchange contract
(.955 / .471), foreign currency contract (.875 / .571), foreign
currency exchange contracts (.933 / 1.0), currency option
(.857 / .615), foreign exchange forward (.923 / .75), forward
foreign (1.0 / .80), foreign currency forward contracts
(.889 / .571).

## For the two named first uses

- **FX × participating forward**: the needed side is lane 13's
  tail leaf (`fx.tail_participating_forward(s)` — zero specimens
  on the priced bases, one read-side gold). Pair it with the
  carrier anchors at their priced widths: designated/notional/
  fairvalue/outstanding NEAR20 and NEAR35 post-2001 (the
  participating forward's era is FAS 133+), and the NEAR-15
  forward conjunction as the recall-side pair. An unpriced width
  for this needed form enters undesignated and gets both widths
  counted, per the SPEC paragraph.
- **EXITED × fx**: the cell rides the same anchors — the two
  basis-A EXITED specimens fire them (950144 FY2005 fires every
  carrier anchor at both widths plus `ph_fxe_contract` /
  `ph_fce_contracts`; 42888 FY2002 fires the NEAR-15 conjunctions)
  — plus the exit-language anchors from the entered reads, which
  are position statements in negative form: "no foreign currency
  contracts outstanding" and "positions … have been settled"
  (732712 FY2005, entered fx EXITED_YE). Undesignated-use language
  is positive-use, not exit: "not designated as hedging
  instruments" rides the designated stem's neighbourhood and must
  not be built as a NOT form (Black Hills / Forrester specimens,
  entered).

Era bounds are stated per anchor in the CSV's prices; a form
whose price collapses in an era is named era-bound above, not
silently carried into that era's leaves.
