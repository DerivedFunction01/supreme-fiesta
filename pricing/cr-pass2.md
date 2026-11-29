# Lane 14 (CR cascade) — pass 2: the pass-1 tree re-priced against the enlarged register, participation stratum priced

Findings first.

- **The tree's Tier-1 candidate set now prices at full gold recall.** Against
  the enlarged register (222 distinct filings carrying CR rows — 13 ACTIVE_YE,
  200 INACTIVE, 9 UNRESOLVED, all 222 bodies present in corpus), the tree
  `T_full = T_tier1 ∪ P_general` fires on **13/13 ACTIVE_YE** and **3/200
  INACTIVE** (gold precision 13/16 = .813). Pass 1 could not price recall at
  all (zero register positives then); this is the first CR recall price.
- **The participation family is carried by the general form — no anchor
  amendment is needed, and the anchor amendment on offer loses a specimen.**
  `P_general` (the three phrase leaves `risk participation agreements`,
  `swap participations`, `swap guarantees`, plus `participation NEAR(30)
  credit protection`) fires on **5/5 family specimens and 0/200 gold
  INACTIVE**. The named/anchored form `P_named` (general ∧ a credit/swap/
  notional/recourse NEAR) fires on only **4/5** — it loses WSFS FY2010,
  whose swap-guarantee recourse sits more than a NEAR window from every
  anchor. The amendment that earns its place is therefore the
  **`swap guarantees` leaf itself, as a standalone STRICT-class carrier**
  (the swaption form: one unambiguous instrument name decides alone),
  not a conjunction. The single cleanest conjunction is
  `participation NEAR(30) credit protection`: 4/5 specimens (Regions, NBT,
  BankUnited, FNB), 0/200 INACTIVE, 4 population docs.
- **ACTIVE_YE (Tier-2) gating does not separate at recall — combination
  pricing below.** Every anchored combination that reaches zero gold
  false fires caps at 6/13 ACTIVE. The remaining 7 ACTIVE are leaf-only
  carriers (AIG ×5 on `credit derivatives` alone, Annaly FY2020 on the
  CMBX leaf, WSFS on the guarantee leaf), and the 3 false fires are also
  leaf-only (a plan-asset CDS mention, a bare CDS mention, an index
  stated-practice text). Leaf-only ACTIVE and leaf-only false fire differ
  only in read context, not in any operator priced here — that residue is
  named, by shape, at the end; it is the typed-decision/reader stage's
  territory, not a phrase problem.
- **The workhorse leaf is `credit derivatives`, not the CDS phrase.**
  `credit derivatives` fires 9/13 ACTIVE (all five pre-133 AIG positives,
  both rich FAS-161 filers, the offsetting insurer, Annaly FY2020) at
  0/200 INACTIVE. `credit default swap(s)` fires only 3/13 ACTIVE and
  carries 2 of the 3 false fires. The battery's strict core is the
  class's *minority* form in gold.

## Run of record

Venue job `derivative-cr-pass2-20261129` on local-main (msi-hx18), caller
`derivative-user:cr-pass1`: run `…T121027Z` failed at corpus assertion
(the pass-1b fixture copy in the EQ lane's run dir has been **trimmed
venue-side** — every sibling symlink to it dangles, the trim-exposure
class); run `…T121707Z` failed on the seg stores' narrower cases schema
(script cured to a column-tolerant read); **run of record
`derivative-cr-pass2-20261129-20261129T121928Z`, exit 0**. Script
`pricing/cr_pass2.py`; full per-form/per-doc record
`pricing/cr-pass2-results.json`; readbacks `derivative-cr-pass2-rb-20261129`
runs `…T122440Z` (tables), `…T122607Z` / `…T122757Z` (results transfer).

Corpus (678 docs, deduped by accession): lane 06's pass-3 register-bodies
store (222 filings, integrity-asserted venue-side — the gold corpus
proper), lane 13's seg1–3 stores (64 new docs), lane 02's pre-2001
bodylabel store (392 new docs). **The 1,000-fixture population was not
re-priced for the new forms** — its only venue-side copy is the trimmed
one; population counts below are over this 678-doc union, and pass 1's
1,000-population counts stand for the forms the two passes share.
Scoring is accession-keyed (register rows sharing an accession collapse
to the later row, the supersession order).

## The tree (as priced)

- `T_strict` = `cds_phrase ∨ credit_linked_note ∨ basket_default ∨ first_to_default`
- `T_tier1` = `T_strict ∨ credit_derivatives ∨ CDX ∨ iTraxx ∨ CMBX ∨ reference_entity`
- `P_general` = `rpa_phrase ∨ swap_participation ∨ swap_guarantee ∨ (participation NEAR30 credit_protection)`
- `P_named` = `P_general ∧ (rpa/partic NEAR30 credit_protection ∨ credit_risk ∨ swap ∨ notional, ∨ guarantee NEAR20 recourse)`
- `T_full` = `T_tier1 ∨ P_general` — the Tier-1 candidate node
- Anchors: `cds NEAR20 notional / fair value / outstanding`; `credit_protection` leaf

## Per-form pricing (gold: fired of 13 ACTIVE / of 200 INACTIVE; pop = docs in the 678 corpus)

| form | pop | ACTIVE | INACTIVE fired |
|---|---|---|---|
| credit_derivatives | 16 | 9 | 0 |
| cds_phrase | 11 | 3 | 2 |
| credit_default_bare | 13 | 3 | 3 |
| credit_linked_note | 4 | 3 | 0 |
| credit_protection (leaf) | 13 | 6 | 0 |
| CDX | 5 | 1 | 1 |
| CMBX | 2 | 1 | 1 |
| iTraxx | 1 | 1 | 0 |
| reference_entity | 4 | 1 | 0 |
| protection_role ("protection sold/bought…") | 4 | 2 | 0 |
| credit_event | 16 | 2 | 1 |
| total_return_swap | 5 | 1 | 2 |
| cds_acronym | 11 | 1 | 3 |
| rpa_phrase | 5 | 3 | 0 |
| swap_participation | 1 | 1 | 0 |
| swap_guarantee | 1 | 1 | 0 |
| participation NEAR30 credit_protection | 4 | 4 | 0 |
| participation NEAR30 credit_risk | 16 | 5 | 1 |
| guarantee NEAR20 recourse | 37 | 2 | 9 |
| cds NEAR20 notional | 5 | 2 | 0 |
| cds NEAR20 fair value | 4 | 2 | 0 |
| CMBX NEAR20 protection (either role form) | 0 | 0 | 0 |
| participation_token (bare) | 535 | 13 | 171 |
| **T_strict** | 13 | 5 | 2 |
| **T_tier1** | 23 | 9 | 3 |
| **P_general** | 7 | 5 | 0 |
| **P_named** | 6 | 4 | 0 |
| **T_full** | 28 | **13** | **3** |

## Per-era results (T_full; gold ACTIVE fired/total, INACTIVE fired/total)

| era | ACTIVE | INACTIVE fired | note |
|---|---|---|---|
| pre-133 | 5/5 | 0/66 | all five are AIG `credit derivatives` prose; the leaf carries the era alone |
| FAS 133 | — /0 | 0/38 | **no gold positives in era: recall unpriced**, precision-side clean |
| FAS 161 | 3/3 | 1/29 | the false fire is Sanmina (bare CDS mention) |
| offsetting | 2/2 | 2/33 | false fires: Cummins (plan-asset CDS), Annaly FY2018 (practice) |
| ASU 2017-12 | 3/3 | 0/34 | both RPA specimens + Annaly FY2020 |

## Participation stratum, per specimen

| specimen | carrying form(s) | anchored? |
|---|---|---|
| Regions FY2010 (1193125) | `swap_participation` leaf; also cds_phrase/credit_derivatives | yes — partic NEAR credit protection / credit risk / swap all fire |
| NBT FY2017 (1140361) | `rpa_phrase` leaf | yes — every RPA NEAR fires |
| BankUnited FY2023 (1504008) | `rpa_phrase` leaf | yes — rpa NEAR credit protection fires |
| FNB FY2019 (37808) | `rpa_phrase` leaf | yes — every RPA NEAR fires |
| WSFS FY2010 (828944) | **`swap_guarantee` leaf alone** | **no** — guarantee/recourse tokens both present but >20 words apart; no NEAR fires |

Verdict for the enlarged panel's question: **the general form carries
neighbour shapes** — the family's five specimens arrive under three
different leaves, and the union of the leaves plus the one NEAR is exact
on gold (5/5, 0/200). A named amendment is earned in exactly one place:
`swap guarantees` must sit in the tree as a standalone carrier, because
the WSFS shape (recourse on referred customers' swaps, bank holding
neither loan nor swap) states its position in policy-note prose with no
anchor within any priced window. Requiring the anchor (P_named) is
priced as a *loss*, not a refinement.

## Combination pricing (Tier-2 / ACTIVE_YE gating; SPEC §8 exhaustion form)

| combination | ACTIVE | INACTIVE fired |
|---|---|---|
| T_full | 13/13 | 3 |
| T_full ∧ cds-anchor (notional ∨ fair value ∨ outstanding) | 2/13 | 0 |
| T_full ∧ credit_protection leaf | 6/13 | 0 |
| T_full ∧ (anchor ∨ credit_protection ∨ P_named) | 6/13 | 0 |
| T_tier1 ∨ P_named | 12/13 | 3 |

No combination priced separates ACTIVE_YE at recall. The zero-false-fire
combinations all stop at the same 6 (the two tabled CDS filers, Regions,
and the three anchored RPAs); the 7 they miss are exactly the leaf-only
carriers named in the findings. This is a combination-priced exhaustion
result for the *gating* question over these operators — not for the
class: Tier-1 (USER_ANY) is priced and build-ready at 13/13 / 3.

## Home-ground contrast (Annaly, as commissioned)

- **FY2020 ACTIVE_YE**: caught by T_tier1 via `credit_derivatives` +
  `CMBX` + `protection_role` — the classifier-side vocabulary's ground,
  as expected; its YE derivative table is not what the tree reads (the
  leaves fire on the prose around it).
- **FY2018 INACTIVE (R-B8 stated practice)**: fires T_tier1 via `CDX` +
  `CMBX` leaves and is one of the 3 false fires — the practice/position
  boundary is invisible to the leaves, exactly as R-B8 records.
- **CMBX NEAR protection prices zero in both directions, both years** —
  a form defect, named: the priced protection-role forms are order-fixed
  (`protection sold/bought`), while the filings write the reversed order
  (*sold / selling / purchasing protection*), and the CMBX token sits
  outside a 20-word window of either. Pass-3 form: reversed-order
  protection-role phrases as leaves, CMBX NEAR re-priced at mined width.

## Residue, named by shape

1. **Plan-asset CDS mention** — Cummins FY2016 (26172): cds_phrase inside
   a table segment (pension plan assets, the pass-1 specimen shape).
   Separator candidate: plan-asset NOT node (lane 09/11 territory).
2. **Bare CDS mention, no anchor** — Sanmina FY2011 (897723): cds_phrase
   with every anchor NEAR silent. Same surface as a leaf-only ACTIVE;
   separation is contextual (the decision stage's present_use test).
3. **Index stated-practice** — Annaly FY2018: R-B8's form; separator is
   position evidence (YE table / stated notional at anchor), which its
   FY2020 sibling carries and it does not.
4. **Guarantee/recourse NEAR — rejected**: 37 pop docs, 9/200 INACTIVE
   fired, its 2 ACTIVE fires incidental (NBT, Annaly FY2020). Generic
   guarantee prose is a false-friend family, not a carrier; the WSFS
   specimen is carried by the leaf, not this NEAR.
5. **Bare participation token — rejected outright**: 535/678 pop docs,
   171/200 INACTIVE. Participation is a subject gate, never a form.
6. **FAS 133 era recall — unpriced, not failed**: the register holds no
   CR positive in FY2001–2008. The era's first positive is a lane-13
   draw question (financial-heavy strata), carried as this lane's open
   debt alongside pass 1's.

## What this pass could not price

- EFTS-store pricing of the new leaves: the participation and guarantee
  leaves have not run as harvest leaves (lane 02's store); the prices
  here are over held bodies, the store-side equivalent, and the EFTS
  leaf runs are the pass-3 commission for the store population.
- The 1,000-fixture population counts for the new forms (venue copy
  trimmed, above); pass-1 population counts stand for shared forms.
- UNRESOLVED gold (9 filings) is excluded from every denominator; the
  P_general population count (7) includes 2 non-gold docs whose state
  no register row decides.
