# CR priced positive-use anchor set — for lane 02's NEAR-draw build (lane 14)

Anchor supply under the NEAR-draw form (SPEC §7, commit
2c43015), requested by lane 13: the forms that already carry
ACTIVE-side prices on the CR side, in the shape lane 02 builds
NEAR leaves from — form text as priced (the pass regexes,
`pricing/cr_pass2.py`), the width each NEAR was priced at, and
the gold price on the pass-2 basis (gold specimens / INACTIVE
fires, 222-accession register basis, 13 ACTIVE_YE / 200
INACTIVE; the run of record
`derivative-cr-pass2-20261129-20261129T121928Z`). An anchor is
a form with at least one gold specimen; forms priced and
rejected, and tokens that carry no price, are named at the
foot so nothing is built on them.

## Phrase anchors

| form text (as priced) | gold / INACTIVE | era account |
|---|---|---|
| credit[- ]derivatives? | 9 / 0 | the workhorse — pre-133 5, FAS 161 2, offsetting 1, ASU 1 |
| credit[- ]protection | 6 / 0 | post-2008 only on this basis (FAS 161 2, offsetting 2, ASU 2) |
| risk participation agreements? | 3 / 0 | offsetting 1, ASU 2 |
| credit[- ]default swaps? (`cds_phrase`) | 3 / 2 | the FAS 133 draw's needed side (below) |
| credit[- ]default (bare) | 3 / 3 | |
| credit[- ]linked + noun set (notes?/bonds?/debentures?/securities/debt/loans?/borrowings?/senior notes?) | 3 / 0 | pre-133 2, offsetting 1 |
| protection (buyer/seller/sold/bought) | 2 / 0 | |
| credit events? | 2 / 1 | |
| swap participations? | 1 / 0 | FAS 161 |
| swap guarantees? | 1 / 0 | WSFS FY2010 — the guarantee recourse sits outside every NEAR window; the form carries as a phrase anchor, not a conjunction |
| first[- ]to[- ]default | 1 / 0 | FAS 161 — thinnest live basket form |
| CDX (case-sensitive token) | 1 / 1 | |
| iTraxx | 1 / 0 | |
| CMBX (case-sensitive token) | 1 / 1 | ASU specimen (Annaly FY2020); the INACTIVE fire is the offsetting-era stated-practice specimen |
| reference (entity/entities/obligation/obligations) | 1 / 0 | FAS 161 |
| total[- ]return swaps? | 1 / 2 | ASU |
| CDS (acronym, case-sensitive) | 1 / 3 | era-split: pre-133 it is 0 gold / 3 INACTIVE — a stripper candidate in that era, never a carrier; do not anchor a pre-133 draw on it |

## NEAR anchors (priced widths, in words)

| NEAR form | width | gold / INACTIVE |
|---|---|---|
| `cds_phrase` NEAR notional | 20 | 2 / 0 |
| `cds_phrase` NEAR fair value | 20 | 2 / 0 |
| participation NEAR credit protection | 30 | 4 / 0 — the participation family's cleanest conjunction |
| participation NEAR swap | 30 | 4 / 0 |
| RPA-phrase NEAR family (credit protection / credit risk / swap / notional) | 30 | priced as disjuncts of the family form `P_general` (5 / 0 family-level; the phrase and the two participation conjunctions above are its counted disjuncts) |

The participation family form `P_general` (5 / 0, FAS 161 2 /
offsetting 1 / ASU 2, no pre-133 or FAS 133 specimen) is the
disjunction of: the RPA phrase, participation NEAR30 credit
protection, participation NEAR30 swap, swap participations,
swap guarantees. It is the family's priced whole; the
disjuncts above are its buildable parts.

## First use — CR × FAS 133, the cds-phrase needed side

The FAS 133 ACTIVE cell's only adjudicated form is the CDS
agreements form (Allstate 899051 FY2003, entered since the
form supply: "credit default swap agreements" tabled, $48M
notional written protection) — a `cds_phrase` specimen in
agreement dress. For the draw, the needed side is
`cds_phrase` (3 / 2 overall, era vocabulary live on the
era's INACTIVE side); the anchor sides priced against it
are **notional and fair value at width 20** (2 / 0 each).
Designation language on this class in this era is the
FAS 133 designation of the agreements themselves; no
separate designation anchor carries a CR price.

## Priced and rejected — do not build on these

- guarantee NEAR20 recourse: 2 / 9 — priced and rejected as a
  carrier in pass 2.
- `cds_phrase` NEAR20 outstanding: 0 / 0 — the outstanding
  anchor never fires in either direction on this basis.
- CMBX NEAR20 protection / protection-role: 0 / 0 — the
  priced forms are order-fixed (protection before the
  index) while filings write sold/selling protection; the
  reversed-order shapes are pass 3's named forms, unpriced
  until then.
- basket[- ]default (swap): 0 / 0 — a true zero; generated ≠
  firing.
- credit (index/indices), generic phrase: 0 gold / 1
  INACTIVE — the named indices carry the family instead.

## Context tokens — no price, not anchors

Bare participation (13 gold / 171 INACTIVE), guarantee
(13 / 161), recourse (6 / 69), credit risk phrase, swap
token: token reach is not form coverage; they enter only as
the NEAR sides priced above.

## Prefixed usage-verb family (owner amendment, SPEC §7 commit 0425471)

Every anchor phrase in this set anchors only with its
prefix attached: a first-person usage verb over a
self-reference subject, in its positive form — *we use*,
*we enter into*, *we hold* and kin. The prefix is part of
the phrase, not an optional variant: a negated statement
(*we do not use*, *does not enter into*) cannot match the
prefixed form, so a non-use statement never fires the
anchor. The requirement binds every family in this set —
the phrase anchors, the participation disjuncts, the
specimen tail — and the destination phrases (the
protection-direction forms: purchase/sell protection,
protection buyer/seller anchor only in their prefixed
positive forms). The FAS 133 cell's position-amount
anchors (notional, fair value at width 20) stand as priced
above; they are amount anchors, not phrases.

CR's attested prefix family, censused from this lane's own
passes — the clause contexts of the anchor phrases across
the 13 gold ACTIVE bodies on the pass-2 basis (383 anchor
hits scanned; prefixes counted where the subject + verb
introduces the anchor phrase in its clause):

| prefix (subject + verb) | hits | anchors it introduces on gold |
|---|---|---|
| the Company enters into | 6 | credit default swaps |
| the Company purchases | 4 | credit protection |
| we purchase | 2 | credit protection ("we purchase and sell credit protection") |
| the Company uses | 2 | credit derivatives |
| the Company entered into (incl. has entered into) | 2 | credit default swaps |
| the Company holds | 1 | credit derivative |
| the Company purchased (incl. has purchased) | 1 | credit protection |
| the Company sells | 1 | credit protection |
| the Company sold (incl. has sold) | 1 | credit protection |

So CR's priced prefix family is: subjects **we** and
**the Company**; verbs **enter into** (enters / entered /
has entered), **purchase** (purchases / purchased / has
purchased), **use** (uses), **hold** (holds), **sell**
(sells / sold / has sold) — each in positive form, the
prefix attached to the anchor phrase it introduces. The
tracked list's remaining subjects (the registrant / the
partnership / the Bank / the Fund / the Trust) are
unattested on CR gold to date: they are carried as the
list's kin, not as priced CR prefixes, and enter this
set on specimens, per the tracked-list rule.
