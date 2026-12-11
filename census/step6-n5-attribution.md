# Step-6 N5 attribution — the 320 manufactured-truth candidates, per instance

Findings first. The measurement (`census/step6-coverage-measurement.md`,
N5) left 320 candidate instances unattributed: specimens where a class
stands ACTIVE_YE and no render names any placed instrument of that
class, under the realization-aware standard. This pass reproduced the
measurement's corpus on the venue and attributed **every one of the
320** to the record + leg + fill that produced it. No instance
resisted attribution.

**Verdict split: 193 manufactured truth, 127 naming-standard false
alarm, 0 collapsed-form residue.** The measurement's two named blind
spots account for none of the 320: no candidate's placed instrument is
named by a table row under any readable form (row-label and variant
match both zero across all 320), and no candidate's text carries a
pair-prefixed realization (zero pair prefixes in 320 texts). The
largest single mechanism is not a naming channel at all: in 147
instances the placed position's only leg is a consequences record —
the composer placed the position and drew no leg that names or
evidences it.

## Mechanism table

Prices are hours per act under the spec's supervision-rules Estimates
passage (`docs/supervision-rules.md` in the starter repo), cited as
the governing source and not restated. **Total cure price: 14h**
(M5 6h, M2 3h, M4 2h, M6 2h, M3 1h). This itemization supersedes the
cure half of gap-register act G-18 (which priced this attribution
pass and the residue's cures as one 4h line); the attribution half of
G-18 is this record.

| # | Mechanism | Instances | Verdict | Cure | Home | Price |
|---|---|---|---|---|---|---|
| M5 | Unevidenced placement: the position's only own-class leg is a consequences record (AOCI reclassification prose); no render names or class-evidences it | 147 (IR 107, CP 25, CR 15) | Manufactured truth (record-side: ACTIVE_YE stands with no prose carrying the class's activity) | Leg-draw guarantee: every placed position draws at least one naming leg (a position-form/entity render naming it, or a grouped-instruments table row carrying it); a book that would leave a position leg-less is repaired at draw or refused | Engine act (composer/derive) | 6h |
| M4 | Class-level carriage: a class-scoped record asserts the class's activity in class-generic terms (or a class-aggregate table row carries the position's notional); the instrument is a member of the class so asserted | 127 (CP 55, CR 72) | Naming-standard false alarm (the standard demands instrument naming where the design carries the class at class level) | The N5 standard gains a class-level evidence tier: a class-scoped asserting record or class-aggregate row counts as naming evidence for the class verdict; the instrument tier is reported separately, not merged | Standard act (measurement harness) | 2h |
| M2 | Canned CP table line: the comparative/maturity/futures-stance tables carry a fixed row line — "<commodity> costless price collars and basis swaps — open positions by period…" — keyed to the commodity fill, naming two instruments regardless of the placed CP position, which gets no row of its own | 25 (all CP) | Manufactured truth (the table claims collar and basis-swap positions the StateRecord does not carry, and omits the one it does) | The canned line leaves the table row pool; the grouped-instruments derivation emits a row for every placed position, CP spreads/freight/weather included | Data act (table row records) + engine act (grouped-instruments derivation) | 3h |
| M6 | Fixed-frame leg misdescription: a record whose fixed prose describes one instrument's mechanics (or one side's frame) legs a position it does not describe — `ir/positions:pos_pay_fixed_counterparty` (pay-fixed swap mechanics, no instrument slot) under caps, collars, locks, FRAs, swaptions and basis swaps; `cr/protection:cr_prot_seller_max_payments_prose` (seller frame) over bought-protection `cds_insured` positions | 15 (IR 10, CR 5) | Manufactured truth (the prose claims the described instrument/side; the record carries another) | `pos_pay_fixed_counterparty` binds an instrument slot filtered to `interest_rate_swap` (the shape its sibling `pos_pay_fixed_conversion` already carries) or is attested swap-only at draw; the seller-frame record is frame-conditioned against bought-protection positions (the protection-direction distinction is the same fact gap G-1's field work touches — cross-referenced, not duplicated) | Data act (the two records) | 2h |
| M3 | Combined-surface misdescription: `fx/positions:fx_pos_combined_surface_pre2001` — fixed prose "we use interest rate and currency swaps…" — is the only FX leg, over `currency_forward` and `currency_futures` placements | 6 (all FX, all pre2001) | Manufactured truth (the leg asserts currency swaps; the record carries forwards/futures, never named) | The combined surface is restricted to swap-family FX placements, or gains a position slot that names the placed instrument | Data act (the one record) | 1h |
| M1 | Own-prose naming of an unplaced class instrument (a class-scoped prose leg naming, in so many words, an instrument placed nowhere in the book) | 0 | — | No cure priced: the class is empty — prose-side manufacture runs entirely through M3's and M6's fixed prose, never through a naming fill | — | 0h |
| — | Collapsed-form residue as the naming mechanism | 0 | — | No cure priced here: 35 of the 320 instances carry a co-occurring doubled-token seam (32 the table caption/header "year" seam, 3 the "rate rate" seam in another class's leg), but in none does the seam garble the flagged class's naming; the seams stand owned by gap-register act G-16 (3h, already priced there) and are cross-referenced, not duplicated | — | 0h |

Source split of the mechanisms (measurement sources): M5 — panel 127,
active 10, persona 7, F9 2, F10conj 1. M4 — panel 65, persona 37,
active 14, F9 11. M2 — panel 14, persona 6, F9 3, active 2. M6 —
panel 14, active 1. M3 — persona 4, active 2.

## Per-mechanism evidence

### M5 — unevidenced placement (147)

Every M5 instance's own-class render set is exactly one consequences
record — `ir/consequences:cons_aoci_after_dedesignation` (57),
`ir/consequences:cons_reclass_nonoccurrence` (50), `cp/consequences:
con-aoci-reclass` (25), `cr/consequences:cr_con_reclass_to_earnings`
(15) — plus class-generic tables. The
consequences renders carry paradigm fills only — no position fill,
no instrument fill; several specimens' positions are referenced by
**no render at all**.

- `panel:13` (seed 20291219, fas161, IR): placed `treasury_lock`
  beside FX `currency_collar`, CP `spark_spread`, CR
  `credit_linked_note` — all three named by their legs. IR's only leg
  is `ir/consequences:cons_reclass_nonoccurrence` ("In the unlikely
  event that the underlying transaction do not occur, the amount
  classified in accumulated other comprehensive income would be
  reclassified…"). The lock is placed and nowhere evidenced.
- `active:cp:fas161` (seed 20262426, CP): placed `spark_spread`;
  legs `cp/consequences:con-aoci-reclass` + `tables/aoci:aoci_
  rollforward`. Nothing in the specimen mentions commodity activity.
- `F10conj:fas161` (seed 20274407, IR): placed `rate_lock_
  commitment` under the multi-class-conjunction pattern; IR's only
  leg is `cons_aoci_after_dedesignation`. The FX leg names its
  collar in prose and in the maturity table; the IR position has
  neither.

### M4 — class-level carriage (127)

The class-scoped asserting records are designed class-level forms:
`cr/positions:cr_pos_class_level_position` (31 instances),
`cr/protection:cr_prot_seller_max_payments_prose` over sold-side
carriers (26), `cp/positions:pos-programme-objective` (24),
`cp/positions:pos-long-short-book` (20), `cp/positions:pos-deferral-
frame` (6), `cp/positions:pos-physical-short-uncovered` (4); 16
further instances are carried by a class-aggregate table row alone.

- `persona:cr:pre2001` (seed 20271206, CR): placed `cds_single_
  name`; leg `cr_pos_class_level_position` — "we has also entered
  into credit derivative transactions to hedge our credit risk
  associated with $172,234,000 of these securities" (the position's
  own notional, carried on a `state:notional=position` fill) — plus
  the comparative table's row "Total credit-related product
  exposure, after purchased credit protection $172,234,000". The
  class truth is fully evidenced at class level; only the CDS's
  identity is absent.
- `active:cp:pre2001` (seed 20262408, CP): placed `commodity_swap`;
  leg `pos-physical-short-uncovered` ("our short positions were not
  covered by generation assets… natural gas prices") plus the
  maturity schedule's category rows ("Futures contracts purchase…;
  Forward contracts purchase…; Swaps $128,717,000") — the placed
  swap stands inside the schedule's swap category at the position's
  notional.

### M2 — the canned CP table line (25)

The line "<commodity> costless price collars and basis swaps — open
positions by period: volume, floor price, ceiling price." is a fixed
row in the CP table row pool (comparative, maturity, and
futures-stance kinds), drawn by the commodity fill. The same tables'
grouped-instruments rows name the book's other placed instruments
correctly — the CP position is the one the derivation skips.

- `active:cp:fas133` (seed 20262416, CP): placed `spark_spread`;
  the three-year comparative table's only instrument line is
  "natural gas costless price collars and basis swaps — open
  positions by period…". Neither a collar nor a basis swap is
  placed; the spark spread has no row.
- `panel:263` (seed 20291470, CP): placed `forward_freight_
  agreement` beside IR `interest_rate_swap` and FX `participating_
  forward`. The comparative table's grouped rows name both
  ("U.S. Treasury rate interest rate swap", "euro agreements:
  receive British pound sterling / pay U.S. dollar"); CP's row is
  the canned "corn costless price collars and basis swaps" line.
- Side census: across the 300 distinct books carrying the 320
  instances, the canned line fires in 47 books, and in 46 of them
  neither a commodity collar nor a commodity basis swap is placed
  anywhere in the book — the line manufactures its claim in every
  book it fires in, including books where CP is not the flagged
  class (there the N5 standard does not surface it, because CP's
  own position is named in prose). The 25 attributions are the
  flagged subset of a 46-book defect.

### M6 — fixed-frame leg misdescription (15)

- `ir/positions:pos_pay_fixed_counterparty` — skeleton inspected in
  the stock: fixed prose ("{subject} pays independent
  counterparties a fixed rate and the counterparties pay {obj}
  three-month {index}; these agreements effectively fix the
  interest rate at {rate}% through maturity…") with slots for
  subject, object, index, rate, amount — **no instrument slot**.
  Drawn as the IR leg over `treasury_lock` (`panel:171`, seed
  20291378), `interest_rate_cap` (`panel:237`, `panel:332`),
  `rate_lock_commitment` (`panel:240`), `interest_rate_collar`
  (`panel:201`, `panel:708`), `fra` (`panel:702`), `swaption`
  (`panel:625`), and `basis_swap` (`panel:267`, seed
  20291474 — where the prose's "effectively fix the interest rate"
  manufactures a fixed leg a basis swap does not have).
- `cr/protection:cr_prot_seller_max_payments_prose` over
  `cds_insured` (5: `active:cr:fas161` seed 20262534; `panel:528`,
  `panel:573`, `panel:756`, `panel:763`): "The maximum potential
  amount of future payments is the notional amount of credit
  derivatives in which we has sold protection, $X" — a seller-frame
  statement over a position whose economics are bought protection.

### M3 — combined-surface misdescription (6)

All six are pre2001, all legged solely by
`fx/positions:fx_pos_combined_surface_pre2001` ("we use interest
rate and currency swaps to manage our exposure to fluctuations in
interest rates and foreign currency exchange rates") over
`currency_forward` (`active:fx:pre2001` seeds 20262309, 20262316;
`persona:fx:pre2001` seed 20269236) and `currency_futures`
(`persona:fx:pre2001` seeds 20269214, 20269225, 20269241). The era's
combined IR+FX surface names swaps as its fixed prose; forwards
and futures placed under it are never named. (The same record
evidences IR+FX activity in class terms — it is a misdescription
of the instrument, not an unevidenced placement, and is priced
separately from M5 for that reason.)

## Reproduction

- Record-tree run `deriv-gen2-step6-n5-rec-20261206-
  20261206T211659Z` (tree at the measurement commit `9900c009a`,
  venue local-main, ran-green): corpus 2,477 specimens, N5 = 320,
  source split panel 220 / persona 54 / active 29 / F9 16 /
  F10conj 1, class split IR 117 / CP 105 / CR 92 / FX 6 — identical
  to the committed `census/step6-results.json` on every figure. The
  attribution predicate was cross-checked against the harness's own
  `analyze_nonsense` over the same corpus (counts equal).
- Head run `deriv-gen2-step6-n5-head-20261206-20261206T211621Z`
  (tree at `cdfe01668`): all 320 instances reproduce with identical
  mechanism assignments, plus 6 new EQ persona instances from the
  step-6 top-up's `w_emb` stock (4 M4 class-level carriage, 2 M2
  table naming) — the candidate count at head is 326, and the
  top-up's EQ stock enters the same two mechanisms, no new one.
- Attribution method: per instance, the flagged class's placed
  positions, every render (record + fills) with its aligned text
  block (all 320 specimens' blocks align 1:1 with renders), and
  naming diagnostics — longest-match instrument naming with
  plural-tolerant word boundaries, identical-span precedence for
  forms shared between compositions (the "basis swap" form is
  carried by both `basis_swap` and `commodity_basis_swap`;
  `panel:160`'s hierarchy-table rows name the book's placed IR
  basis swap and are spoken for by it, not CP manufacture),
  table-row labels, pair prefixes, doubled tokens. Denials and
  falsepos renders never count as naming evidence.
- Named ambiguity, resolved as stated: forms shared across
  compositions and legs of other classes naming their own placed
  instruments (the CCIRS named in FX legs of IR-flagged panel
  books) are the two systematic false signals; both are excluded
  by the placed-anywhere and own-leg rules above, and the
  exclusions are what move the naive counts (a first pass that
  credited any same-class naming anywhere in the book over-counted
  manufactured truth by 82 instances).

## What this leaves standing

With M4's standard tier in place, the N5 bar's genuine residue is
the 193 manufactured instances, cured by the M5/M2/M6/M3 acts
(12h of the 14h; the remaining 2h is the standard tier itself).
None of the five mechanisms is a threshold or attestation failure:
the crossing classes (N1/N2/N3/N4/N6) stay clean under the same
corpus, and every cure above is a leg-draw, row-pool, record-form,
or standard-form act — no new stock is required by any of them.
