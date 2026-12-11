# Gentemplate rev2 — shard B scoring (lane 14, 2026-12-04)

Register: `pricing/family-gentemplate-rev2-register.json` (253 leaves). Shard B = the 126 leaves shard A did not price: 81 usage (all eq usage; the entered_into/enters_into crossings of every class), 10 lock, 16 mechanics B, 10 mechanics C, 9 alias. Shard A (127 usage leaves, ir/fx/cp/cr) stands at `pricing/gentemplate-rev2-scoring-20261204.md` (0811ebd6); this fragment discharges its four carried points — axes B and C, the alias axis, the cured entry forms, the lock axis.

Hit sets: the delivered pair. Shard 1: run `derivative-efts-hits-gtrev2b1-20261204T072811Z` (76,665 rows). Shard 2: run `derivative-efts-hits-gtrev2b2rd2-20261204T125809Z` (697,171 rows, hits.jsonl sha256 c08b8a4e…) UNION the completing resume `derivative-efts-hits-gtrev2b2rd4-20261204T190026Z` (319,187 rows, sha256 c7d6f2cd…), under one assembly rule: rd2 carries 2,300 partial-pagination rows for `gt2_c_amounts_reclassified_bound`, form 10-Q, year 2015 (stored before that cell's HTTP 500; the cell never entered rd2's harvested set) and rd4 re-walked that cell entire (3,112 rows = its counts total) — the delivery set takes rd4's complete cell walk **in place of** rd2's partial rows for that one cell. The alias2 set `derivative-efts-hits-alias2-20261204T073420Z` (14,818 rows) prices the one unqualified cp alias leaf. rd3's files stand superseded entire (resume-over-daemonized-claim race) and were not used; neither were the earlier partial b2 walks.

Counts of record: `derivative-efts-counts-gentemplate-rev2-b2-20261204T063332Z` on the walk basis (cells_for expansion): year cells are the count of record; the counts files' `splits` section re-expresses split year cells at sub-year granularity and counts only for a (form, year) with no year cell standing. A naive recursive sum double-counts `gt2_c_aoci_bound_deriv` (290,404 against its walked 254,029; the 36,375 difference is exactly that leaf's splits total).

**Assembly verification (before any pricing):** dropped partial rows 2,300 (counted); rd4 replacement cell 3,112 rows; shard 1 = 76,665; shard 2 = 1,014,058; pair = 1,090,723; alias2 = 14,818 — the bar reproduces exactly, and every one of the 125 counts leaves reproduces cell-for-cell from the assembled rows (98 with hits, 27 zero). The futures rows under `gt2_alias_cp_the_contracts` are 4,206, all in rd2's file; the resume added none.

Frame: register current heads from `register/knowns.csv` (sha256 83e44932…, 45,054 rows — the snapshot this pricing ran on; full hash in the companion JSON), latest event per (cik, fiscal_year, risk_class) by file order (reg.py supersession semantics), decided states only, accession filing-year 2001–2025: **29,380 gold (accession, class) pairs** — ir 5,876 specimens / 1,552 usage; fx 5,878 / 1,291; cp 5,886 / 702; eq 5,887 / 900; cr 5,853 / 345. 95 (accession, class) pairs carry heads of two register keys; the later-registered head's state is taken. Join: accession-exact with dash normalization on **both** sides (knowns accessions are mixed-format; hit adsh values are dashed). Dedupe on (leaf, accession:document) hit identity: 1,105,541 assembled rows → 1,105,101 distinct identities (440 pagination-overlap duplicates removed) → 1,071,614 distinct (leaf, accession) specimens.

Anchor pairs recomputed on this frame (chain-a/b anchor sets): ir P .721 / R .650; fx .915 / .084; cp .576 / .108; eq .487 / .064; cr .625 / .623 — movement against shard A's recomputation is frame growth only.

Price definitions and adopt bars are shard A's, unchanged (alone-stage on-frame n ≥ 20, class price ≥ .80, ACTIVE share of usage ≥ .75, chain stage non-contradicting where it has mass). A singly-priced leaf is a leg price, not a derivation (SPEC §7); stacks are priced as stacks where the derivation is a stack (entry-form unions, leaf ∧ beacon links). B/C leaves carry the placement call from shard A — intersection/corroboration links under the class beacon, never standalone realizations; an adopt on a B/C leaf reads adopt-as-link. Lock leaves verdict as form gates. Era bands E1 2001–2008 / E2 2009–2015 / E3 2016–2025 by accession filing year; the pooled price stays primary and era rides as a feature, per the A6 settlement (one pooled model with era features).

## Verdict census — 126 leaves

| | count |
|---|---|
| adopt | **16** |
| reject | **27** |
| hold | **61** |
| hold-by-gap | **22** |

By axis — usage: adopt 7 / reject 27 / hold 27 / hold-by-gap 20. Lock: hold 8 / hold-by-gap 2. B: adopt-as-link 2 / hold 14. C: adopt-as-link 2 / hold 8. Alias: adopt 5 / hold 4. All 27 rejects are screen-zero (zero counts on the full screen), as in shard A: no priced leaf in shard B is a reject — every leaf with mass either carries, holds on price/mass, or waits on the frame.

## Adopted (16)

| leaf | class | universe | n | A/E/I | P alone | P chained |
|---|---|---:|---:|---|---:|---:|
| gt2_ir_entered_into_an_interest_rate_swap | ir | 26,584 | 211 | 171/18/22 | .896 | .941 |
| gt2_ir_entered_into_an_interest_rate_swap_agreement | ir | 15,553 | 120 | 95/11/14 | .883 | .936 |
| gt2_ir_entered_into_interest_rate_swap_agreements | ir | 12,932 | 136 | 118/7/11 | .919 | .935 |
| gt2_ir_entered_into_interest_rate_swap_contracts | ir | 2,370 | 27 | 20/2/5 | .815 | .857 |
| gt2_ir_entered_into_an_interest_rate_cap_agreement | ir | 2,303 | 27 | 22/4/1 | .963 | 1.000 |
| gt2_ir_enters_into_interest_rate_swap_agreements | ir | 4,194 | 55 | 45/4/6 | .891 | .915 |
| gt2_fx_enters_into_foreign_currency_forward_contracts | fx | 3,984 | 45 | 40/1/4 | .911 | 1.000 |
| gt2_b_ir_reclassified_NEAR12_swap (link) | ir | 9,131 | 91 | 71/12/8 | .912 | .926 |
| gt2_b_ir_settlements_NEAR6_swap (link) | ir | 5,156 | 38 | 29/5/4 | .895 | .931 |
| gt2_c_ir_swap_NEAR15_reclassified (link) | ir | 11,766 | 113 | 84/15/14 | .876 | .925 |
| gt2_c_ir_swap_NEAR20_comprehensive (link) | ir | 43,903 | 362 | 262/36/64 | .823 | .920 |
| gt2_alias_ir_interest_rate_swaps__the_swaps | ir | 31,056 | 327 | 272/19/36 | .890 | .890 |
| gt2_alias_ir_interest_rate_swap_agreements__the_agreements | ir | 37,138 | 479 | 355/30/94 | .804 | .876 |
| gt2_alias_fx_foreign_currency_forward_contracts__the_contracts | fx | 18,744 | 296 | 230/11/55 | .814 | .938 |
| gt2_alias_fx_currency_swaps__the_swaps | fx | 4,217 | 92 | 84/0/8 | .913 | .932 |
| gt2_alias_cp_commodity_contracts__the_contracts (unqualified) | cp | 14,818 | 213 | 170/7/36 | .831 | .783 |

(The entry leaves' class stacks are priced in the entry-form section below. The ir alias leaves are self-chaining forms — the alias intersection already contains the class phrase, so alone and chained coincide or nearly.)

## The cured entry forms — ADOPT as a family form (ir entire; fx, cr, eq at stack level)

Pooled per class over each class's entry leaves (specimen unions):

| class | entered_into P (n) | enters_into P (n) | stack union P / R (n) | stack ∧ beacon P (n) |
|---|---|---|---|---|
| ir | .892 (362) | .873 (79) | **.884 / .240** (421) | .919 (309) |
| fx | .788 (52) | .902 (51) | **.851 / .067** (101) | 1.000 (10) |
| cp | 1.000 (2) | 1.000 (4) | 1.000 / .009 (6) | — |
| eq | .833 (18) | — (0) | .833 / .017 (18) | — |
| cr | .909 (11) | 1.000 (8) | **.947 / .052** (19) | .933 (15) |

Findings:

1. **The cured forms carry.** Every ir entered_into leaf adopts individually (five of five, bare and suffixed forms alike), plus enters_into swap_agreements; the ir stack — the §7 priced unit — prices P .884 / R .240 alone and .919 at the beacon link, the strongest recall leg in either shard (shard A's best single leaf reached R .208). No defective-form discount appears anywhere in the crossing population: this population was the bare-plural defect's test population (shard A carried the point), and the cured crossings price at or above the family's attested verb forms.
2. **Provenance parity.** Pooled over shard-B usage, attested forms price P .884 (n 535) against generated forms' .867 (n 180) — the generated entry crossings carry at the attested level; no provenance discount applies to the cured forms.
3. **fx is the one class where enters_into beats entered_into** (.902 vs .788 pooled); fx entered_into's weakness is one leaf — `gt2_fx_entered_into_a_foreign_exchange_contract` is hold-by-gap (55 banked hits, zero on-frame specimens: the "foreign exchange contract" phrase's specimens fall outside the decided frame), not a price failure.
4. **Thin classes hold on mass, not price:** cp's stack is P 1.000 on n 6; eq entered_into prices .833 on n 18, two specimens short of the n ≥ 20 bar; cr's stack prices .947 on n 19, one short. These are leg prices awaiting frame growth, recorded as holds.

## The lock axis — the NEAR lock does NOT settle a locked form; all 10 leaves are population leaves

The lock leaves as fired are NEAR-window forms (anchor word NEAR verb NEAR "derivative"). Priced as class-shared leaves (pooled over the five class frames, specimen-class pairs):

| form | alone P (n) | ∧ beacon P (n) |
|---|---|---|
| all lock leaves pooled | .235 (2,025) | .755 (253) |
| currently × … | .237 (1,960) | .754 (248) |
| presently × … | .160 (75) | .833 (6) |
| … × use | .227 (1,575) | .742 (186) |
| … × uses | .326 (270) | .824 (51) |
| … × hold | .224 (210) | .677 (31) |
| … × maintain | .123 (65) | 1.000 (3) |

The settlement the axis was fired to test: a phrase locks only on a present-usage anchor **in the assertion's own position** — the filing's own year in the date position, or a present-usage word bound to the assertion. The NEAR-window leaves do not enforce that binding: the anchor word floats anywhere in the window, and the leaves price exactly like unlocked population forms (pooled .235 against class base rates of the same order), lifting only at the beacon intersection (.755), where the carrying work is the beacon's, not the lock's. **Verdict: no lock leaf adopts as a locked form or as a gate; 8 hold as population leaves, 2 hold-by-gap** (`gt2_lock_presently_holds`, universe 10; `gt2_lock_presently_maintain`, universe 2 — banked hits, zero on-frame specimens). A locked-form leaf, if the family wants one, must be fired in contiguous exact form with the anchor in position — that form is not in this register. Era: the lock population decays E1 .270 → E2 .268 → E3 .178.

## Axis B — corroboration links, priced as links (2 adopt-as-link, 14 hold)

The shared captions behave exactly as the placement call predicts: weak alone, strong at the beacon link, never standalone realizations. Pooled over classes: alone P .346 (n 5,519) → ∧ beacon **.838** (n 1,010). The classed ir NEAR forms clear the adopt bars on their own mass and adopt **as links**: `gt2_b_ir_reclassified_NEAR12_swap` (.912 → .926) and `gt2_b_ir_settlements_NEAR6_swap` (.895 → .931). The fx classed forms are the axis's purest link specimens: alone .277 (n 1,327) → chained .926 (n 27). The shared caption mass sits in `gt2_b_change_in_fair_value_of_derivative` and the unrealized gain/loss captions — all hold as links with their chained prices carried in the companion JSON (lifts of +.44 to +.59 at the link). Era: B's alone price decays E1 .531 → E3 .332; the link price is the stable one.

## Axis C — reclassification links; ACTIVE-dominant, not an EXITED detector (2 adopt-as-link, 8 hold)

Pooled shared bound forms: alone P .240 (n 13,584) → ∧ beacon **.769** (n 1,687). The axis's mass leaf is `gt2_c_aoci_bound_deriv` (universe 254,029 — the largest leaf in the pair): alone .240 on n 12,679 pooled specimens, lifting to .769 at the beacon link (n 1,583) — a corroboration link at family scale, held as a link. The classed ir forms adopt as links: `gt2_c_ir_swap_NEAR15_reclassified` (.876 → .925) and `gt2_c_ir_swap_NEAR20_comprehensive` (.823 → .920, R .192 — real recall mass). On the state split the axis was watched for: C specimens are ACTIVE-dominant (pooled ACTIVE share of usage .916; classed ir EXITED share .095) — reclassification captions corroborate use, they do not detect exit; no C leaf prices as an EXITED instrument. Era: C decays E1 .405 → E3 .266 alone.

## The alias axis — 5 adopt, 4 hold; the unqualified cp form is the cp alias instrument

The alias leaves are themselves intersections (class phrase ∧ anaphoric noun) and price as stacks. Adopted: both ir forms (.890 and .804, the agreements form at R .248), both fx forms (.814 and .913), and the unqualified cp form. Held: cr's swaps form (.632, n 95 — price, not mass), both eq forms (.600 / .610 — the eq alias population is genuinely mixed), and the futures-qualified cp form.

**The cp pair, decided:** unqualified `"commodity contracts" AND "the contracts"` (universe 14,818, its own alias2 set) prices **P .831 / R .252** (n 213) against the futures-qualified `"commodity futures contracts" AND "the contracts"` (universe 4,206) at **P .661 / R .058** (n 62). The qualifier loses on both legs — it surrenders three-quarters of the recall and precision falls with it, because the futures-qualified phrase's on-frame specimens are the mixed ones. The unqualified form is the cp alias instrument; the futures-qualified leaf holds as a leg. (The 4,206 count belongs to the futures-qualified leaf only, per the register correction on shard A's face; the two forms are never merged.)

## Combinations and inversions

- **Zero chain inversions in shard B** at the standing threshold (chained P below alone P by ≥ .05 with chained n ≥ 20) — against the grammar-chain family's two recorded inversions, the gentemplate stacks do not dilute: 18 leaves lift by ≥ +.10 at the beacon link, all of them B/C/lock links whose alone price is a leg price by construction.
- The priced stacks: entry-form unions per class (above); alias intersections (above); leaf ∧ beacon links throughout B and C. Per-leaf legs for every stack are carried in the companion JSON.

## Dimension report (shard B)

- **Verb (eq, the shard's new class):** eq's usage mass is nearly all in the entry forms — use P .700 (n 10), uses .875 (n 8), purchase 1.000 (n 1), and hold/holds/maintain have **zero on-frame specimens** pooled (their leaves are screen-zero or hold-by-gap: eq filers do not write "hold equity derivatives" in frame filings). entered_into .833 (n 18) is eq's only mass verb. Against shard A's classes, eq is an entry-form class.
- **Phrase (eq):** a_total_return_swap .824 (n 17) carries the class; equity_derivatives .714 (n 7), equity_options .800 (n 5), total_return_swaps .800 (n 5); equity_warrants and equity_swap_agreements have no on-frame mass at any verb.
- **Era:** the usage axis is era-flat (.884 / .884 / .894 across E1/E2/E3) — the entry forms carry across eras. The mechanics and lock axes decay toward E3 (B .531 → .332; C .405 → .266; lock .270 → .178) and the alias axis decays mildly (.881 → .732): era is a live feature on exactly the axes where the form is boilerplate-adjacent, which is the A6 settlement's pooled-with-era-features form confirmed on this shard.
- **Provenance:** attested .884 vs generated .867 pooled — parity (entry-form section, point 2).

## Rejected — 27, all screen-zero

The zero-count leaves (companion JSON, `zero_leaves_screen`): 20 eq usage leaves (the hold/holds/purchase/maintain crossings of equity phrases that never fire), 4 cr usage, 2 fx usage, 1 cp usage — the generated grid's unattested tail, rejected by construction of the screen exactly as shard A's 34.

## Hold-by-gap — 22 (banked hits, zero on-frame specimens)

The gap is the frame's, not the leaves': their specimens sit in filings the register has not decided. Largest: `gt2_cp_enters_into_commodity_futures_contracts` (209 banked hits), `gt2_fx_entered_into_a_foreign_exchange_contract` (55), `gt2_eq_entered_into_equity_swap_agreements` (34), `gt2_eq_holds_equity_derivatives` (33), `gt2_eq_hold_equity_warrants` (31), `gt2_eq_use_equity_swaps` (29), `gt2_eq_hold_equity_derivatives` (24), `gt2_eq_holds_equity_options` (21), `gt2_cp_entered_into_a_commodity_forward_contract` (21); the rest under 15, including the 2 lock leaves named above. Full list with universes in the companion JSON. These re-price mechanically when the frame's decided set grows over their specimens.

## Method and gap census

Method is shard A's, unchanged: register current heads as the frame; accession-exact join with dash normalization on both sides; dedupe on hit identity before any intersection; alone stage then beacon-chain stage per leaf; shared leaves priced per class and pooled. Prices state ACTIVE_YE only in the state price; the class price counts ACTIVE_YE + EXITED_YE as usage. Companion JSON: `pricing/gentemplate-rev2-shardb-scoring-20261204.json` (frame snapshot hash, delivery check, anchor recomputation, dimension rollups, and the full per-leaf alone/chained/per-class/era table).

What remains open in the family after this fragment: the 61 holds are leg prices — they re-price as stacks when a partner form or a grown frame gives the combination mass (the standing §7 conversion), and the 22 hold-by-gap leaves re-price on frame growth alone. The lock axis's open item is a form question, not a pricing one: a contiguous locked form with the anchor in position would need a new firing; nothing in this register prices it. With shard A, the rev2 gentemplate family's 253 leaves are now priced entire: across both shards, adopt 21 / reject 61 / hold 114 / hold-by-gap 57 (shard A 5 / 34 / 53 / 35; shard B 16 / 27 / 61 / 22).
