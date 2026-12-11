# CP cascade — second pricing pass (lane 06): combination pricing

Pass of record: venue run `derivative-cp-pass2-20261128-20261129T025734Z`
on local-main (msi-hx18), caller `derivative-user`, exit 0, wall 102 s,
all 1,000 fixture bodies read, 0 failures. Script: `pricing/cp_pass2.py`
(the venue-executed form); data: `pricing/cp-pass2-results.json`
(sha256 374ea511…ff, returned via readbacks
`derivative-cp-pass2-readback-20261128-20261129T030019Z`,
`…T030352Z`, `…T030442Z`, `…T030549Z`). No local execution at any point.
Fixture route: the store was **not** re-uploaded — the run links the
byte-identical copy already on local-main in the EQ lane's run dir and
verifies sha256 `e0e9bbf0…f532f` in-run before pricing (the route CR
pass 1b and IR pass 1 used; concurrent full uploads through the local
forwarder are what killed the pass-1 fires). Colab overflow was not
needed; the local route never saturated.

Population and references (neither is truth), as pass 1:

- 1,000 10-K fixture bodies, prose read (HTML stripped, tables
  linearised). Oracle panel cp flag joined CIK × fiscal year: **196
  docs joined, 24 panel cp=1** — unchanged from pass 1.
- Gold register CP rows joined by accession: **40 rows** (register now
  200 rows / 40 filings); **38 priced — 11 ACTIVE_YE positives, 27
  INACTIVE** — plus 2 UNRESOLVED rows (ADM EX-13, LSB amendment) that
  carry no state to price against. One more INACTIVE doc than pass 1's
  37-doc base. **Every pass-1 single-form count replicates exactly**
  on the overlapping base (designated 53 fired / panel P .889 / reg
  6-of-11, 0 INACTIVE; notional 36 / .818 / 6 / 0; fair value 84 /
  .654 / 7 / 0; recall pair 142+114 fired, 8 / 2 each) — pass 2's
  machinery is a verified superset of pass 1's before any combination
  is priced.

Method addition over pass 1: occurrences are **qualifying**
occurrences (for a NEAR form, an A-side occurrence counts only when a
B-side token sits within the width), and each qualifying occurrence is
flagged when its ±30-token context matches pass 1's explicit non-use
pattern set. A form's **negation-filtered** fire = ≥1 qualifying
occurrence outside a non-use context. The negation stage is priced as
a cascade stage over every combination, per the brief: what it removes
from INACTIVE against what it costs in ACTIVE.

## Combination pricing (raw → negation-filtered)

Register columns are fires on the 11 positives / 27 INACTIVE;
panel P/R on the 196 joined docs.

| combination | fired raw→filt | panel P raw→filt | panel R raw→filt | reg pos raw→filt | reg INACT raw→filt | reg missed |
|---|---|---|---|---|---|---|
| A — anchors ∪ (designated, notional, fair value) | 101→99 | .655→.655 | .792→.792 | 8→8 | 0→0 | 3 |
| P — exact phrases ∪ (5 kept phrases) | 75→71 | .731→.783 | .792→.750 | 8→8 | 1→0 | 3 |
| R — recall pair ∪ | 167→149 | .500→.538 | .917→.875 | 9→9 | 2→1 | 2 |
| A + P | 123→118 | .568→.588 | .875→.833 | 9→9 | 1→0 | 2 |
| A + R | 180→164 | .458→.477 | .917→.875 | 9→9 | 2→1 | 2 |
| P + R | 167→149 | .500→.538 | .917→.875 | 9→9 | 2→1 | 2 |
| A + P + R | 180→164 | .458→.477 | .917→.875 | 9→9 | 2→1 | 2 |
| A ∩ R (both tiers fire) | 88→84 | .760→.792 | .792→.792 | 8→8 | 0→0 | 3 |
| U — full kept union (A+P+R+collar-NEAR+price risk) | 202→190 | .400→.412 | .917→.875 | 10→10 | 2→1 | 1 |
| U + collar-anchor variant | 202→191 | .400→.412 | .917→.875 | 10→10 | 2→1 | 1 |

**Dominance inside the kept set (measured, both bases).** The phrase
union adds no document the recall pair does not already fire: P + R ≡
R and A + P + R ≡ A + R, identical on every count, raw and filtered.
P's value is compositional, not recall: A + P keeps the same 9 register
positives as A + R with fewer INACTIVE fires (1→0 after the filter,
vs 2→1) at better panel precision (.588 vs .477 filtered), trading one
panel recall point (.833 vs .875). Any cascade that carries R for
recall gets nothing further from P except inside the precision tier.

**Cascade reading — kept / eliminated / carried (register base).**

- **Stage A (anchors):** kept 8 positives, 0 INACTIVE. Carried:
  Comstock, Cheniere, LSB (3 positives). The anchor tier is
  register-clean in every era (below) — it is the precision tier's
  core, and its misses are vocabulary misses, not noise.
- **+ P:** kept 9 (Cheniere enters via the natural-gas phrases — the
  only forms that catch its table-only position), 1 INACTIVE kept
  (Titan, removed by the filter → 0). Carried: Comstock, LSB.
- **+ R (instead of P):** kept 9, 2 INACTIVE (Titan, A.O. Smith);
  filter removes Titan only → 1. Carried: Comstock, LSB.
- **U (adds `commodity price risk` and the collar conjunction):**
  kept 10 — LSB enters via price risk — 2 INACTIVE raw, 1 filtered.
  **Carried out of the entire kept union: Comstock alone**
  (0000023194-02-000012), fired on by no kept form raw or filtered;
  only the pass-1 instr-NEAR recall net (a harvest net, not a priced
  form) catches it. Its tabled undesignated gas swaps/floors/collars
  use none of the kept anchors or phrases at qualifying widths.
- **Precision tier candidate: A ∩ R, filtered** — 8 positives, 0
  INACTIVE, panel P .792 at R .792: the best panel precision of any
  combination at that recall, register-clean. It carries Cheniere
  with the other two anchor misses.

## The negation stage, priced

Occurrence level (qualifying occurrences in explicit non-use
contexts): `derivative NEAR15 commod*` 52/1,173 (4.4%);
`commod* NEAR10 contract` 14/1,379 (1.0%); anchors ≤1.3% (designated
3/226, fair value 3/350, notional 0/129); kept phrases ≤2.9%
(`commodity contracts` 4/264, `commodity derivatives` 4/136, the
rest 0). The pass-1-rejected
`derivative commodity instruments` replicates at 7/21 (33%).

Document level, per combination (filter effects): **the stage costs
zero register positives in every combination** — no ACTIVE_YE doc's
kept-set evidence is wholly non-use-context. Its register gain is
exactly Titan (0000899751-12-000018), removed from every combination
containing P or R; A never fired Titan, so the anchor tier is
unchanged (its 2 filtered-out docs are on neither base). On the panel
base the stage removes 2–4 cp=0 docs per P/R-bearing combination and
**costs exactly 1 panel cp=1 doc** in each (P: tp 19→18; R: tp
22→21 with 4 fp also removed; U: tp 22→21). That doc's only kept-set evidence
sits inside an explicit non-use sentence — either a Titan-kind panel
false positive or a genuine user whose disclosure is negation-shaped;
the two readings cannot be separated without adjudication, and this
pass did not store per-doc fire sets, so the accession is **not
identified** (named under unpriced, below).

**What the stage cannot do, priced:** A.O. Smith (standing programme,
none outstanding at year-end) survives the filter in R, A + R, and U —
its surviving contract-NEAR occurrences are programme description,
not explicit non-use statements, so an explicit-non-use stage does
not reach it. The mechanism that separates A.O. Smith is the anchor
gate: it fires no anchor form, so A and A ∩ R never keep it. The
priced cascade order is therefore: negation stage for the
Titan mechanism, anchor tier for the standing-programme mechanism —
two different eliminations for two different residues, neither
substituting for the other.

## De minimis (Rayonier) under combination

Rayonier's 38K-barrel position fires designated-tier anchors
(notional, fair value), `commodity contracts`, and the contract NEAR
— it is **kept by A alone, by P, by R, and by A ∩ R**, and every one
of those fires **survives the negation filter** (its filtered fire set
is its raw set minus only the recall net). No combination in the kept
set loses the de minimis specimen at either stage. De minimis recall
remains an anchor property, now priced in combination.

## Zero-cost collars in combination

- `zero-cost collar(s) NEAR20 commod-token`: fires **1 doc in the
  whole population — Cummins** (register ACTIVE_YE), 0 INACTIVE,
  raw and filtered identical.
- `zero-cost collar(s)` doc-AND anchor-union: 3 docs, register
  Cummins only, 0 INACTIVE, raw and filtered identical.
- The standalone singular's Hasbro false fire is **not** cured by
  the negation stage (Hasbro's collar occurrence is not in a non-use
  context; it survives filtered) — it is cured by the conjunction:
  Hasbro fires neither conjunction. Two different false-fire
  mechanisms, two different cures, both now priced.
- Inside U the collar forms add **no register recall** (Cummins is
  already kept by the anchors) and no panel movement (Cummins is
  panel cp=0 — the forms' one fired doc is a panel disagreement, not
  a panel error). Their priced role: the only forms that *name*
  Cummins's instrument, at zero measured cost on either base — kept
  as a conjoined leaf, never standalone (pass 1's verdict, now
  priced in combination). The collar-anchor variant of U changes no
  count on either base (one extra filtered doc fired, on neither
  base; its doc-level AND reads anchor presence before the filter
  stage — a definitional wrinkle with nil priced effect here).

## Era splits (where the register n supports them)

Register positives by era: FAS 133 era 3, FAS 161 era 4, offsetting
era 4, **ASU 2017-12 era 0** (9 of the 27 INACTIVE are ASU-era).
Pre-FAS 133: no register CP rows and no panel-joined docs in this
population — the era is absent from both bases, not priced at zero.

Register, anchor union A (raw = filtered in every cell): FAS 133
1/3 positives fired, 0/7 INACTIVE; FAS 161 3/4, 0/5; offsetting 4/4,
0/6; ASU-era 0/9 INACTIVE fired. **Anchor precision is era-uniform
(0 INACTIVE fires in all four eras); anchor recall is era-graded** —
the FAS 133 misses are Comstock (FY2001) and LSB (FY2004), the
FAS 161 miss is Cheniere.

Register, full union U: FAS 133 2/3 (LSB enters via price risk;
Comstock still carried), FAS 161 4/4 with 1 INACTIVE fired raw
(Titan — the filter removes it, 0 filtered), offsetting 4/4, 0
INACTIVE; ASU-era 1/9 INACTIVE fired (A.O. Smith, survives the
filter — the standing-programme residue is the ASU-era register
residue). **ASU-era register recall is unpriced: the register holds
no ASU-era CP positive.** Panel ASU-era recall for U is 1.0 (n=84,
10 cp=1), recorded as a panel reading, not a substitute.

Panel, anchor union A by era: FAS 133 n=20, P 1.0 / R 1.0 (1 cp=1 —
thin cell, named as such); FAS 161 n=22, P .750 / R .600; offsetting
n=70, P .545 / R .750; ASU n=84, P .692 / R .900. The filter changes
no panel era cell for A.

## Other-class specimens

The specimen scan over the same 1,000-body store returns **exactly
pass 1's sets — no new accessions**: forward freight agreements
(12): 0000746838-25-000008, 0000950123-09-003185,
0001083220-19-000007, 0001144204-05-007953, 0001193125-11-050252,
0001193125-12-304472, 0001213900-22-010057, 0001596961-24-000021,
0001628280-17-001423, 0001628280-17-001869, 0001628280-23-005236,
0000823277-16-000065 (CHS, also a CP user); weather derivatives:
0001193125-06-043961; emission/carbon derivatives:
0001628280-23-005839. Recorded as a replication over an unchanged
population, not a new deposit.

## What this pass could not price

- **Pre-2001 and EX-13-routed evidence** — unchanged from pass 1:
  the population is post-2001 primary documents; both stay unpriced
  until lane 02's capture lands.
- **The one panel cp=1 doc the negation stage costs** — counted in
  every P/R-bearing combination, not identified: this pass stored
  aggregates and trap detail, not per-doc fire sets. Depositing
  per-doc fire sets is the pass-3 data change that names it (and it
  is a lane-13 adjudication candidate either way).
- **ASU 2017-12-era register recall** — no register CP positive
  exists in the era yet; the gold set's build, not this pass, is
  what prices it.
- **The fair-value NEAR's EFTS expressibility** (two-word phrase as
  a NEAR operand) — still unverified against the live grammar,
  carried from pass 1 unchanged.
- **Character-level digit-density table context** — pass 1 named
  this as pass-2 work; it was not in this pass's commissioned scope
  and remains unpriced, carried explicitly rather than dropped.
- **Combination pricing beyond the kept set** — forms pass 1
  rejected singly (instr-NEARs as priced forms, `commodity
  futures` standalone, `commod* NEAR20 outstanding` in combination)
  stay provisional rejections under SPEC §7; outstanding was
  re-priced singly here (44 fired, 5/11 positives, 2 INACTIVE raw;
  40 / 5 / 1 filtered) and remains dominated by the anchor union,
  but no exhaustion claim is made over the rejected set.
