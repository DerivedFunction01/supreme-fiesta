# FX pass 1 — the FX tree priced across eras (lane 05)

Findings first.

**The carrier is a class-named-instrument union, and it is
recall-complete on both held bases.** The carrier (the 17
class-named FX instrument phrases of `battery/fx.json` /
`harvest/build_leaves.py` — currency/cross-currency/foreign-exchange
swap, forward, contract, option, derivative forms, non-deliverable
forwards — ∪ the three currency NEAR(15) instrument forms) fires
**30/30 register ACTIVE_YE on the pre-2001 basis** and **38/39 on
the post-2001 basis**, the one miss being 7084 FY2002, whose primary
is a delegating stub — its FX evidence lives in the EX-13 (see
specimens). Panel: P .476 / R .938 pre-2001, P .593 / R .962
post-2001. The carrier's cost is its INACTIVE fire: 6/45 pre-2001,
22/116 post-2001 (named in the data file's per-doc sets).

**Anchor gates are the precision tier post-2001 and a recall tax
pre-2001 — the era split is the pass's main price.** Post-2001:
carrier ∧ ≥2 anchor families (designated / notional / fair value /
outstanding) NEAR(35) reads **panel P .960 / R .906, register ACTIVE
31/39, INACTIVE fired 0/116** — it dominates its w20 twin (P .956 /
R .811, ACTIVE 28/39, INACTIVE 0/116) on every axis. Carrier ∧
any-anchor w20 is the recall-preserving point: P .944 / R .962,
ACTIVE 32/39, INACTIVE 1/116 (37808 FY2019). Pre-2001 the same
gates collapse: ≥2-anchor w35 keeps only 18/30 ACTIVE (INACTIVE
0/45) and any-anchor w20 keeps 19/30 — the FAS 133 designation
vocabulary the gates lean on does not exist in that era
(`n_carrier_designated` prices P .40 pre-2001 against 1.0/.977
post-2001), and notional/fair-value anchors are sparse in prose-era
disclosure. No anchor gate is adopted for the pre-2001 era; its
separation stays with readers / the decision stage, as lane 07's
commission anticipates.

**The exchange family is context mass post-2001, whatever it priced
on lane 03's small pre-2001 cell.** Lane 03's bake-off priced the
family on the A-fx held-out half (exchange rate 1.0/8, exchange
rates .929/14, currency exchange .90/10, foreign currency exchange
1.0/6, exchange contracts 1.0/6). Re-priced here on the full
post-2001 basis the union reads panel P .402 / R .962 and fires
65/116 register INACTIVE — it is the single largest false mass in
the tree, and as a carrier adjunct (C ∨ X) it buys nothing: ACTIVE
39/39 against the carrier's 38/39 (the +1 is the 7084 primary's
Item 1 business prose) at INACTIVE 65/116 against 22/116. Two
members survive as forms in their own right: `forward foreign`
(ex_forward_foreign, P 1.0, 11 tp / 0 fp post-2001; .80 pre-2001) —
a niche evidence phrase — and `exchange contracts` (.769 / .419).
The rest of the family is carried as context vocabulary, never as
evidence: the bake-off's prices were specimen readings on a
69-unit cell, and this pass's bases are the calibration.

**Generic instruments price exactly as R-B12 says.** Bare
`forward contracts` reads P .656 post-2001 / .435 pre-2001,
`futures contracts` .462 / .211, and the generic ∧ currency-context
NEAR forms (the closest tree form to the 7084 shape) read P .51–.53
post-2001 while firing 30–37/116 INACTIVE. Generic forms are
inputs to combinations, full stop; no generic form is kept as a
verdict form at any width priced.

**Currency specifics are a draw source, not a separator — priced.**
The 12 `fx.cur_*` specifics union fires 29/39 post-2001 ACTIVE at
24/116 INACTIVE (euro alone: 35 panel tp at P .614; Canadian dollar
P .561). Specific ∧ carrier (CUR_and_C) is worse than the carrier
alone on both bases. Their priced role stands as the draw
specification has it: row sources for the thin-cell hunt (below),
with the NEAR(20) hedge/derivative conjunction as their operative
draw shape (CUR_hedgderiv_w20: P .844, ACTIVE 17/39, INACTIVE
4/116 post-2001 — a precision-leaning draw pool, not a cascade
tier).

## Headline pricing

Basis A — post-2001 fixture store (1,000 docs; panel joined 196,
53 fx-positive; register joined 166: 39 ACTIVE / 116 INACTIVE /
2 EXITED / 9 UNRESOLVED):

| combination | docs | panel P / R | reg A | reg I | reg E |
|---|---|---|---|---|---|
| C (carrier) | 322 | .593 / .962 | 38/39 | 22/116 | 2/2 |
| C ∧ any-anchor w20 | 176 | .944 / .962 | 32/39 | 1/116 | 1/2 |
| C ∧ ≥2 anchors w20 | 137 | .956 / .811 | 28/39 | 0/116 | 1/2 |
| C ∧ ≥2 anchors w35 | 154 | .960 / .906 | 31/39 | 0/116 | 1/2 |
| (C∨X) ∧ any-anchor w35 | 275 | .708 / .962 | 36/39 | 10/116 | 2/2 |
| JOIN (carrier ∧ notional/FV anywhere) | 318 | .588 / .943 | 37/39 | 22/116 | 2/2 |
| X (exchange family) | 592 | .402 / .962 | 39/39 | 65/116 | 2/2 |
| GEN ∧ currency w35 | 406 | .510 / .962 | 38/39 | 37/116 | 2/2 |

Basis B — pre-2001 store (458 docs held of 487 cases; panel joined
157, 32 fx-positive; register joined 75: 30 ACTIVE / 45 INACTIVE —
the register's pre-2001 fx ACTIVE cell stands at 32, and the two
bodies not held are lane 03's named pair, 19704 FY2000 and
46640 FY1997, lane 02 capture debt):

| combination | docs | panel P / R | reg A | reg I |
|---|---|---|---|---|
| C (carrier) | 215 | .476 / .938 | 30/30 | 6/45 |
| C ∧ any-anchor w20 | 126 | .611 / .688 | 19/30 | 0/45 |
| C ∧ ≥2 anchors w35 | 97 | .630 / .531 | 18/30 | 0/45 |
| (C∨X) ∧ any-anchor w35 | 190 | .464 / .812 | 29/30 | 2/45 |
| JOIN (filing-level) | 211 | .492 / .938 | 30/30 | 6/45 |
| X (exchange family) | 265 | .370 / .938 | 29/30 | 17/45 |
| GEN ∧ currency w35 | 215 | .458 / .844 | 30/30 | 6/45 |

Era × class separation (fx; register basis A, carrier ∧ ≥2-anchor
w35 / carrier): FAS 133 — A 9/13 gated, 12/13 carrier, I 0/29 gated;
FAS 161 — A 6/8, 8/8, I 0/29; offsetting — A 8/8, 8/8, I 0/27;
ASU 2017-12 — A 8/10, 10/10, I 0/31. The gated tier's ACTIVE cost
concentrates in FAS 133 (4 of its 8 misses), the prose-heaviest
post-2001 era. EXITED_YE: the carrier fires both post-2001 EXITED
register docs; no tree form priced here separates EXITED from
ACTIVE — that state remains reader/decision-stage work (lane 10's
set, unstaffed).

Missed vs false present-use, kept separate: missed (basis A) —
the carrier misses only 7084 FY2002 (document-set cause, below);
the ≥2-anchor w35 tier additionally misses 18230 FY2002, 99780
FY2020, 103730 FY2021, 1064728 FY2011, 1104659 FY2004, 1193125
FY2007 and 1193125 FY2010 (the cross-span specimen, below).
False (basis A) — the carrier's 22 INACTIVE fires are named in
the data file (4127 FY2017 … 1624794 FY2019); the ≥2-anchor tier
fires none of them, which is its whole claim.

## Named specimens

**7084 FY2002 fx (ADM) — the R-D4 era-prose class, priced.**
Register current row: ACTIVE_YE, read from the EX-13
(`evidence_document=ex13`, R-B4). The deciding text is Item 7A
prose with no instrument phrase, no notional, no table: "the
Company follows a policy of hedging substantially all transactions
… denominated in a currency other than the functional currencies
applicable to each of its various entities. The instruments used
for hedging are readily marketable exchange-traded futures
contracts and forward contracts with banks" — over a stated net
currency position at June 30, 2002, with a hypothetical-10%
sensitivity. On the primary alone every FX form in this pass is
silent (the primary's only carrier-adjacent fire is Item 1
business prose); on the document set the specimen is carried by
exactly the R-B12 combination — generic instruments ∧ currency
context ∧ present-tense use over a stated anchor-date position.
That combination as a tree form (GEN ∧ currency w35 ∧ hedg)
prices P .543 / ACTIVE 38/39 / INACTIVE 33/116 on basis A and
ACTIVE 30/30 / INACTIVE 6/45 on basis B: it is a recall-side
spotter for the era-prose class, and its separation is the
decision stage's R-D4 boundary (stated programme with specificity
over a stated position vs policy boilerplate), not a tree tier.
Carried as such: the form spots, readers/the stage decide.

**1193125 FY2010 fx (Regions) — the cross-span join, priced.**
Register current row: ACTIVE_YE (panel fx=0 — a panel miss). The
FX evidence splits across the filing: MD&A prose names foreign
exchange forwards among the customer derivatives sold, while
Note 20's year-end not-designated table carries them only in its
generic "Other contracts" line ($1,331M notional, $21M/$19M fair
values). Per-doc fired sets from this pass: the filing fires the
carrier (ph_fx_forward, ph_fc_contract) and the filing-level JOIN,
and fires **no anchor-gated combination** — no anchor stands
within 35 tokens of an FX phrase, because the anchor and the
instrument live in different sections. The join form that keeps
it (carrier ∧ (notional ∨ fair-value phrase) anywhere in the
filing) prices P .588 / R .943 with INACTIVE 22/116 on basis A —
identical INACTIVE cost to the carrier itself, so the join adds
no separation over the carrier on this basis; its value is
diagnostic: it names why span-window gates structurally lose
this shape, and it prices the fix as a filing-level (not
span-level) combination in the consolidated machine. The
≥2-anchor tier's other FAS 161-era behaviour is clean (I 0/29),
so the tier stands with this specimen named as its priced cost.

## FX hunt draws — composed, execution carried

FX ACTIVE cells below floor (register census of record): FAS 133
13, FAS 161 9, offsetting 8, ASU 10 — each needs its complement to
30 drawn from the currency-specific lists. Counts of record
(`harvest/efts-counts.csv`, 10-K, all years of each era) show every
era's pool carrying the draw many times over — euro alone totals
14,340 (FAS 133) / 7,765 (FAS 161) / 10,672 (offsetting) / 12,415
(ASU) leaf hits, Canadian dollar 4,705–6,364 per era, and the
thinnest specific (Korean won) still 612–926 per era. Draw form
(per the draw specification): the specifics NEAR(20)
hedging/derivative conjunction as the selected stratum, paired
feature-negative and unselected specimens from the same pool, era
and class under the symmetry rule, sized 30 per cell (this lane
has no other live work, so the idle-upsize clause takes the
selected stratum toward 100 where lane 02's hit sets carry it).
**Execution is carried on a named dependency:** the hit sets
themselves are not in the store — `store/efts/` stands unpopulated
and lane 02's local hit-set bulk return is its standing owed item
(blocked on the venue-runner route). The draw composes and sizes
here; it fires the moment the bulk return lands, and specimens
enter lane 13's unseen ledger unseen-unverified, deposits through
lane 13. No ad-hoc EFTS fire substitutes (lane 02's harvest form
only).

## What this pass could not price

- The two no-body pre-2001 ACTIVE filings (19704 FY2000, 46640
  FY1997) — basis B prices 30 of the cell's 32.
- EX-13 document-set effects beyond the ADM specimen (primaries
  only in both stores, as IR passes 1–3).
- The decision stage's separation of the carrier's 22 post-2001 /
  6 pre-2001 INACTIVE fires — per-doc sets are deposited in the
  data file as its baseline, as IR pass 3 left its 14.
- EXITED_YE separation (2 register docs on basis A; no form
  priced separates the state).

## Convergence line

Inventory edition checked: `harvest/acct-cik-inventory-2026-11-29.md`
(this lane's relevant set is named in `lanes/05-fx-cascade.md`,
first-look section). Gaps: none new in either direction — the
currency-specific reconciliation stands as the inventory records
it (programme ⊃ acct-cik, 10 specifics programme-only, no reverse
gap); `forward foreign` enters this lane's vocabulary from
lane 03's priced emission, not from the inventory.

## Run of record

- Venue fire on **local-main (MSI)**: run
  `deriv-fx-pass1-20261129T154906Z`, caller
  `derivative-user:lane-05`, exit 0, 812 s wall over 1,000 + 487
  bodies, 0 failures. Script `pricing/fx_pass1.py`; data
  `pricing/fx-pass1-data.json` (299,323 bytes, sha256
  `6bbec96e…a3927d719`), collected by chunked readback and
  hash-verified on reassembly.
- Stores verified venue-side by sha256 before pricing: post-2001
  fixture `e0e9bbf0…f532f` (assembled from lane 04's staged parts),
  pre-2001 fixture `306e5868…51eaec` (this job's uploaded parts).
- Probe fire `deriv-fx-probe-20261129T154735Z` established the
  staged fixture route before the pass fire.
