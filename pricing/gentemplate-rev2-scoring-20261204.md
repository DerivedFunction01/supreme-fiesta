# Gentemplate rev2, shard A — chain pricing (lane 14, 2026-12-04)

Register priced: `pricing/family-gentemplate-rev2-register.json`,
shard A only — the 127 usage-axis leaves in the shard-A screen
(ir/fx/cp 36 each, cr 19; verbs use / uses / hold / holds /
purchase / maintain). Hit sets: runs
`derivative-efts-hits-gtrev2a1-20261204T064217Z` (45,875 rows)
and `derivative-efts-hits-gtrev2a2-20261204T062056Z` (5,200
rows); screen of record
`derivative-efts-counts-gentemplate-rev2-a-20261204T033307Z`
(grand total 51,075 = the two hit sets exactly). Data
companion: `pricing/gentemplate-rev2-scoring-20261204.json`.

**Frame:** register current heads, decided states only,
accession filing-year 2001–2025, hits joined to gold by
accession — **accession-exact join with dash normalization on
both sides**. Frame per class: ir 5,289 specimens (1,473
usage), fx 5,289 (1,221), cp 5,288 (658), eq 5,290 (817),
cr 5,287 (333); 26,443 gold (accession, class) pairs.
Dedupe on (leaf, accession) before any intersection: 51,075
rows → 49,735 distinct pairs (1,340 duplicates removed).

## Verdicts — census over the 127 shard-A leaves

**adopt 5 · reject 34 (all screen-zero; no priced reject) ·
hold 53 · hold-by-gap 35.**

Adopt bars (stated once): alone-stage on-frame n ≥ 20, class
price ≥ .80, ACTIVE share of usage ≥ .75, and the chain stage
(leaf ∧ class beacon) non-contradicting where it has mass.

**Adopted** — all attested, all use/uses × the class's
anchor-family phrase:

| leaf | universe → on-frame → ∧beacon | A / E / I | class P / R | ACTIVE share |
|---|---|---|---|---|
| ir uses interest rate swaps | 12,161 → 132 → 132 | 122 / 2 / 8 | .939 / .084 | .984 |
| ir use interest rate swaps | 9,790 → 127 → 127 | 107 / 6 / 14 | .890 / .077 | .947 |
| ir uses interest rate swap agreements | 2,359 → 25 → 23 | 24 / 0 / 1 | .960 / .016 | 1.000 |
| fx use foreign currency forward contracts | 4,065 → 56 → 2 | 44 / 2 / 10 | .821 / .038 | .957 |
| fx uses foreign currency forward contracts | 3,156 → 36 → 2 | 29 / 1 / 6 | .833 / .025 | .967 |

The two ir swaps leaves are beacon-identical (the beacon is
their own core phrase, so the chain stage is the leaf). The
fx forwards leaves' chain stage collapses to n = 2: the fx
beacon is the swaps phrase, and forwards filings rarely also
state it — the intersection prices the both-phrases
sub-population (P 1.0 on n = 2: no contradiction, no
corroboration mass). Their adoption reads the leaf pair; the
chain stage's thinness is a beacon-form property, recorded
here, not a leaf defect.

**Rejected — the 34 screen-zero leaves** (named in the
companion): zero counts on the full 25-year × 3-form screen —
no body fires the form, recall 0 by construction. 29 of the
34 are hold / holds / purchase / maintain crossings; the
remaining 5 are use/uses × cp/cr phrases (cp use commodity
forwards, cr use/uses × credit derivative contracts and
credit default swap agreements). No leaf with on-frame mass
priced below the reject bar: **zero priced rejects** — the
weakest measured form, ir maintain × interest rate swaps
(n = 14, P .643), holds as middling, not rejected.

**Hold-by-gap — 35 leaves** carry banked hit sets (universes
15–157 documents) but zero on-frame gold specimens; at the
frame's ~1% on-frame rate that is the expected yield of
their universe sizes, not a join defect. They price when
the frame grows over their populations.

## Dimension report

**Verb — carries, and the rev1 prior is displaced for the
exact form.** Pooled on-frame class prices: uses **.923**
(n = 311), use **.863** (n = 315), purchase .760 (n = 25),
maintain .600 (n = 15), holds 1.000 (n = 10), hold .750
(n = 4). The rev1 dimension prices (bare use .175, hold
.126) priced verb-NEAR-window forms on register evidence;
the rev2 leaves are contiguous exact phrases, and on bodies
the bare form carries nearly at the inflected form's price
(per class: use .865/.864/.778/.909, uses .944/.863/.947/
1.000 across ir/fx/cp/cr). The inflection gradient flattens
under exact form — morphology was pricing the window, not
the verb. hold / holds / purchase / maintain neither carry
nor collapse: as contiguous phrases they are near-absent
from bodies (29 of 34 screen zeros; pooled on-frame n ≤ 25
each), so no leaf of theirs reaches adoption mass in either
direction.

**Core/phrase — the anchor-family phrases carry; the phrase
alone remains class context.** Pooled per class (across
verbs): ir interest rate swaps .899 (n = 276), swap
agreements .836 (61), caps .833 (18), futures 1.000 (15),
swap contracts 1.000 (13), contracts .818 (11); fx foreign
currency forward contracts .817 (93), foreign exchange
contracts .833 (36), foreign currency swaps 1.000 (33),
currency swaps 1.000 (18), currency forward contracts .636
(22 — the weakest fx phrase), currency options .600 (5);
cp commodity futures .812 (16), the rest thin at 1.000;
cr credit default swaps 1.000 (22), credit derivatives .950
(20). The beacon pairs, recomputed on this frame (class
price / recall): ir .729 / .667, fx .915 / .088, cp .571 /
.109, cr .635 / .643, eq .491 / .065 — the phrase node alone
is context, and the verb × phrase intersection is what
lifts it (ir .729 → .890–.939 on the adopted leaves).

**Suffix — both forms carry.** Bare phrases P .914
(n = 428); suffix-bearing (agreements / contracts) P .829
(n = 252). The suffix costs ~.08 precision and does not
collapse the form; ir use × swap agreements (.750, n = 36)
is the one suffix-bearing leaf at adoption-grade mass
(n ≥ 20) that falls below the adoption bar.

**Provenance — attested .892 (n = 604), generated-unattested
.803 (n = 76), pooled.** Generated crossings price real at
the family level, but no single generated crossing in
shard A reaches adoption mass (n ≥ 20) on its own; all five
adoptions are attested forms. The template generalizes at
the pooled level, not yet leaf by leaf.

**State price — the family prices ACTIVE_YE only.** Across
all 93 priced leaves the on-frame usage mass splits 585
ACTIVE_YE / 15 EXITED_YE; ACTIVE share of usage is .95–1.00
on every carrier. No leaf's EXITED leg reaches adoption
mass — these forms state held-at-anchor use, and no
EXITED_YE price is claimed for any of them.

**Axes not in shard A — named, not priced.** Shard A is the
usage axis only, so four of the carried points price with
shard B: (1) mechanics axes B (16) and C (10) — the standing
placement call (intersection / corroboration links under
the class beacon, never standalone realizations) is carried
into the shard-B fragment, not yet body-priced; (2) the
alias axis — all 9 forms sit in shard B's partition (screens
under the 8 pre-correction ids); the correction stands on
this fragment's face: the merged cp count 4,206 belongs to
`gt2_alias_cp_commodity_futures_contracts__the_contracts`
only, and `gt2_alias_cp_commodity_contracts__the_contracts`
was separately counted at 14,818 with hits banked in run
`derivative-efts-hits-alias2-20261204T073420Z` — it prices
with shard B on its own set, never as the merged count's
second reading; (3) the cured entry forms (entered into /
enters into crossings, all classes) are shard-B leaves —
their evidence prices (e.g. "entered into an interest rate
swap" 53 / 2 / 3) stand as priors until their hit sets
price; the bare-plural defect's test population was these
entry crossings, and shard A contains no defective crossing
to price (its usage crossings are suffix-bearing or
singular+article shapes by the register's construction);
(4) the lock axis (10 leaves) likewise sits in shard B —
the state-neutral form-gate prior stands unpriced on bodies
here. The 12 validator-convicted first-pass leaves are out
of the population entire: the register's 253 is already
post-disposition and none of the 12 stands in it.

## Method and gap census

Chain method per `pricing/instrument-menu-family.md`: each
leaf prices alone, then at leaf ∧ class beacon (the menu
chain anchors of `pricing/tuning-menu-chain.json`), set
size per link on the face of the table above; class price
and state price kept separate throughout — adoption reads
the pair, never merged. Delivery check: per-leaf hit rows
equal the counts totals in both hits runs and equal the
screen counts for all 93 leaves — **no disagreements**.
Frame note: 9 (accession, class) pairs carry two heads with
different states (one filing keyed under two fiscal years);
the later-registered head's state was taken — 9 of 26,443
pairs, immaterial at every reported precision. One citation
carried from the rev1 pricing: the rev1 leaf
`gt_ir_uses_interest_rate_caps` 10-Q 2021 cell was an HTTP
500 in the rev1 counts; its count of record is **21** from
the datesplit recount (run
`derivative-efts-hits-gentemplate-datesplit-20261204T074723Z`,
hits banked beside it). That leaf is not in the rev2
register; its rev2 counterpart `gt2_ir_uses_interest_rate_caps`
prices in this fragment on its own fresh rev2 counts (no
error cell), pooled into the ir caps phrase price above.

**Gaps:** shard B entire (126 leaves: eq usage, the entry
crossings, lock, axes B/C, alias) — named as awaiting its
hit sets, not priced and not gapped against this fragment.
Within shard A the only gap class is the 35 hold-by-gap
leaves above.
