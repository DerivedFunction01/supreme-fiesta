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

## Extension — the prefixed usage-verb family (SPEC 0425471)

The amendment binds anchor *phrases*: a phrase enters an anchor
set only with its first-person usage-verb prefix attached, so a
negated statement cannot match the positive form. Checked against
the set above: the carrier/currency/conjunction families are
NEAR *operands* (anchor tokens and instrument phrases composed
by NEAR), not free-standing anchor phrases; the set carried no
destination phrases. The phrase-anchor family the amendment
binds is the usage-verb family, priced here on the same two
bases (run `deriv-fx-anchor-ext-20261129T220400Z`; register
reference is the current export, 2,149 events; basis B is the
re-landed pre-2001 store, 464 of 487 bodies held — six more
than pass 1's landing). Subjects priced: "we" and "the company"
(the subjects the pass's specimens carry; the register's tracked
list names the wider set). Verbs: use, enter into, hold, employ,
purchase — present and perfect forms as the specimens carry
them. 61 rows appended to the CSV (`prefixed_usage` +
`negated_frame_excluded` families):

- **fxstmt tier** — (subject + verb) NEAR20 (fx carrier phrase |
  currency specific): the composed anchor. Post-2001 P .875,
  goldA 11, goldE 1, INACTIVE fired 3. Its strongest component
  is `"we" + enter-into` at P 1.0, goldA 7, INACTIVE 0;
  `"the company" + enter-into` also P 1.0 (goldA 2).
- **stmt tier** — (subject + verb) NEAR10 (derivative* | hedg*):
  the unscoped usage statement is mid-tier post-2001 (P .494,
  goldA 33 of 39 — policy prose carries it), with one precision
  niche (`"we" + hold`, P .833). It is a combination input, not
  a standalone anchor.
- **stem tier** — the adjacent prefix alone: post-2001 P .279
  at full register recall (goldA 39/39, goldE 2/2) — a spotting
  form, not an anchor; the prefix does its work inside the
  composed tiers, not alone.
- **The excluded side, priced**: the negated frames themselves
  ("we do not use", "we have not entered into", "the company
  does not use", …) fire 44 of 120 register INACTIVE post-2001
  (and 15 ACTIVE — firms state non-use of one class beside use
  of another; the prefix blocks the negated *match*, it does not
  make a filing negative). Pre-2001 the negated frames fire 20
  panel negatives at P 0. This is the mass the prefix rule
  removes from unprefixed verb matching.
- **Era bound**: the family prices post-2001. Pre-2001 the
  "we"-subject forms nearly vanish (the era speaks as "the
  Company": `"the company" + use` stem goldA 13 against
  `"we" + use` goldA 1), the fxstmt tier thins to P .60 / goldA 5,
  and the stems weaken (stem_any P .178). Pre-2001 leaves ride
  the set's notional/fair-value anchors; the prefixed family is
  a FAS 133+ anchor family.

The interaction with the set's standing guard is unchanged and
is carried in the priced forms: "we use … not designated" in
substance is a usage anchor (the fxstmt/stmt tiers fire on the
usage statement; the designation state is a separate operand),
never a NOT form.
