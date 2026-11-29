# Boilerplate pass 1 — the FASB/FAS/EITF/ASU boilerplate set for derivatives (lane 09)

Findings first. Boilerplate is not a phrase problem, it is a **share problem**:
no single boil.* form separates noise from use — standard cites, capability
language, and hedge-mechanics prose all fire heavily inside genuinely active
filings — but the **scored-noise share does separate at filing level**. Over
219 adjudicated register filings, a filing whose derivative-stem windows are
≥90% pure boilerplate (a boil.* form fires, no position anchor in the window)
and which carries **no position-anchored stem window at all** is a non-user
in 8 of 8 cases at zero ACTIVE_YE cost; at 0.80 the same rule costs one
filing — CIK 49648 FY1997, a minimal-prose pre-133 commodity user whose
position windows carry no anchor token the pass-1 anchor set catches — so
**0.90 is the adoption-grade strip threshold and 49648 FY1997 is its priced
boundary specimen**. Three forms are near-pure strippers at window level
(CFTC/legal-regulatory text, legal-sense "derivative action" text, ISDA-free
netting prose in non-users), and three named residues **do not separate by
any phrase form in this set**: AOCI reclassification residue vs live-hedge
AOCI mechanics (Darling FY2012), SFAS 133 transition language riding on a
live book (Comstock FY2001), and Bonanza Goldfields' manufactured cp flag,
whose mass is commodity vocabulary outside the derivative-stem window frame.

## Run of record

- Venue fire on **local-main (MSI)**: run `deriv-boil-pass1-20261129T125127Z`,
  caller `derivative-user:lane-09`, exit 0, 341 s wall. Script
  `pricing/boil_pass1.py`; data `pricing/boil-pass1-data.json` (collected by
  readback job `deriv-boil-readback`, gzip+base64, byte count verified).
- Populations: the 1,000 fixture bodies (fix-renderer-10k-htm store,
  sha256 `e0e9bbf0…f532f` verified venue-side after reassembly from 8 MB
  parts) **and** the 487-body pre-2001 capture store (sha256 `306e5868…aec`
  verified likewise) — 1,487 bodies, 0 read failures. Register join by
  accession: 150 filings (main) + 69 (pre-2001) = **219 unique adjudicated
  filings** (124 with at least one ACTIVE_YE class). Third surface: the
  typed-decision fixed panel's 106 decoded spans joined to gold decision
  types (92 false_friend, 12 present_use, 1 potential_only, 1 historical_only
  among labelled spans).
- Venue failure history, all one class (the local channel, not the work):
  two fires died mid-upload on connection resets (`…T121158Z` at a 12 KB
  labels file, `…T121326Z` at the panel CSV); the third (`…T121557Z`) found
  the EQ lane's on-venue fixture copy **deleted** — every other lane's
  `fixture.sqlite` on MSI is now a 77-byte dangling symlink to it — so the
  job was re-formed to upload the main store in 19 × 8 MB parts; a further
  fire (`…T123051Z`) wedged mid-upload when its dispatch client was killed
  (record reads running, nothing launched venue-side; closed by supersession
  — the run of record is its successor). The resume form misroutes to the
  Colab manifest for local jobs; a fresh daemonized-form fire under nohup
  is what carried. Routed as a runner-seat observation with this hand-back.

## The set — 25 forms, 10 families

Seeded from acct-cik's loose material (battery/gen.json `DERIVATIVE_STDS`,
`defs/acct_std.py`, `defs/exclusion_regex.py`, the `NoiseReason` taxonomy in
`defs/prefiltered_lib.py` — DEF / DOC / REG / CONTRACT / AOCI reasons) and
the register's priced specimens; every form enters loose and is priced here
for the first time. Families: **std** (standard cites + issuer names),
**policy** (hedge-accounting mechanics, R-D3's ground), **fv** (hierarchy /
methodology / valuation models), **def** (definitions-section forms),
**transition** (SFAS 133 transition + ASU adoption + pending-adoption),
**aoci** (reclassification phrase + NEAR forms), **capability** (may-use /
from-time-to-time, the R-D3/R-D4 seam), **doc** (ISDA / master netting),
**reg** (CFTC + legal-sense derivative), **purpose** (not-for-trading
denials).

## Per-form pricing (1,487 bodies; register = 219 adjudicated filings)

Register columns: filings fired with any class ACTIVE_YE (A) vs none (N);
windows = ±350-char windows around the form's hits in register filings,
PURE (no position anchor) / MIXED (anchor present). Span columns: gold
false_friend (FF) / present_use (PU) spans fired, of 92 / 12.

| form | docs | occ | A / N | win pure / mixed | span FF / PU |
|---|---|---|---|---|---|
| boil_cap_may_near | 1403 | 23286 | 135 / 93 | 2930 / 678 | 41 / 7 |
| boil_std_issuer | 1245 | 12011 | 123 / 71 | 1398 / 647 | 6 / 1 |
| boil_std_near | 1084 | 12358 | 131 / 59 | 1815 / 418 | 85 / 11 |
| boil_fv_models | 978 | 3054 | 107 / 66 | 58 / 368 | 20 / 1 |
| boil_std_cite_other | 831 | 9767 | 72 / 43 | 859 / 484 | 5 / 0 |
| boil_adopt_asu | 783 | 3406 | 74 / 44 | 350 / 162 | – |
| boil_fv_hierarchy | 619 | 3885 | 55 / 39 | 289 / 386 | 16 / 2 |
| boil_std_815 | 469 | 2467 | 53 / 21 | 167 / 246 | – |
| boil_cap_fromtimetotime | 464 | 821 | 75 / 21 | 123 / 63 | 1 / 3 |
| boil_adopt_pending | 356 | 802 | 37 / 21 | 70 / 33 | – |
| boil_aoci_reclass_near | 274 | 1318 | 50 / 12 | 132 / 187 | 3 / 4 |
| boil_fv_methodology | 199 | 272 | 21 / 13 | 16 / 26 | 1 / 0 |
| boil_legal_deriv | 191 | 580 | 16 / 12 | 130 / 33 | – |
| boil_pol_effectiveness | 173 | 398 | 26 / 2 | 32 / 29 | 1 / 1 |
| boil_aoci_reclass_phrase | 153 | 406 | 29 / 5 | 32 / 67 | 2 / 1 |
| boil_pol_ineffectiveness | 141 | 298 | 34 / 3 | 14 / 71 | 7 / 2 |
| boil_trans_133 | 128 | 263 | 22 / 2 | 22 / 40 | – |
| boil_reg_cftc | 118 | 1175 | 10 / 3 | 86 / 6 | – |
| boil_doc_netting | 110 | 297 | 24 / 0 | 25 / 75 | – |
| boil_def_glossary | 61 | 72 | 10 / 2 | 4 / 9 | – |
| boil_doc_isda | 37 | 109 | 10 / 0 | 31 / 10 | – |
| boil_purpose_notrading | 37 | 42 | 7 / 0 | 2 / 5 | – |
| boil_def_scope | 36 | 50 | 3 / 1 | 1 / 5 | – |
| boil_pol_designation | 33 | 59 | 4 / 0 | 4 / 0 | – |
| boil_pol_recognition | 9 | 9 | 3 / 0 | 0 / 3 | 3 / 1 |

Readings:

- **The mass forms are context, not noise.** `boil_std_near` fires on 85/92
  false_friend spans *and* 11/12 present_use spans — a standard cite stands
  beside nearly every derivative span of either kind. `boil_cap_may_near`
  (94% of bodies) and `boil_std_issuer` (84%) are filing wallpaper. None of
  these strips anything alone; their job in the set is to mark windows as
  boilerplate-*bearing* for the share computation.
- **Near-pure window strippers.** `boil_reg_cftc` windows in register
  filings run 86 pure / 6 mixed; `boil_legal_deriv` 130 / 33;
  `boil_pol_effectiveness` fires in only 2 non-active register filings
  (effectiveness prose is a real-hedger's dialect — a *positive* context
  marker priced the other way). `boil_doc_isda` and `boil_doc_netting` fire
  in **zero** non-active register filings: ISDA/master-netting mentions are
  documentation context *of users*, exactly as the commission named them —
  context words for the cascades, never strippers.
- **Era shape.** `boil_std_815` fires in 219 of 487 pre-2001 bodies — the
  era's filings discuss the coming SFAS 133 in derivative vocabulary (lane
  13's named standards-update shape, now counted); `boil_adopt_pending`
  concentrates in the offsetting/ASU eras (96 / 152 docs) as expected.

## Priced input received — ISDA on the table side (coordinator routing, 2026-11-29)

The classifier side has now priced ISDA-mention on its own surface (fire
`edgar-dtag-riskprice-20261129T080227Z`, exit 0): **0/0/0/0** across its
content / substance / member / NONE-control universes — no table window in
that population carries the string, so on the tag side ISDA is a named zero
and earns no context class. That absence is now measured, not assumed.
It changes nothing in this set, and it closes the cross-side question the
pass-1 reading left open: on this programme's side ISDA remains **prose-side
documentation context only**, priced here as `boil_doc_isda` (37 bodies,
109 occurrences; register filings 10 active / 0 non-active; windows 31 pure
/ 10 mixed) — documentation context of users, never a stripper, and now
known to have no table-side counterpart to price against it.

## Candidate NOT-context received — SFAS 133 transition (lane 06 routing, 2026-11-29): declined, priced

Lane 06's enlarged CP pass (`pricing/cp-enlarged-pass1.md`, 411ab19)
rejected the SFAS 133 transition leaves as CP keeps — `sfas NEAR20
deriv/commod*` at P .333 (15 tp / 30 fp; FAS133-era fp 18 under U+V vs 4
under U) — and routed `sfas NEAR` here as a candidate NOT-context. Lane
09's own pricing of the transition-adjustment form decides it, and the
decision is **declined**: the fire is not noise to strip and the form is
not adoptable as a NOT gate. It is a kept context form (era/adoption
marker), exactly where pass 1 already carries it.

- **The filing-level distribution is inverted for a NOT-context.**
  `boil_trans_133` fires in 22 ACTIVE_YE vs 2 non-active register
  filings. A NOT gate subtracts where it fires; this one would subtract
  users eleven times as often as non-users. Lane 06's own leaf price
  says the same on its surface: 15 of its 45 fires are true positives.
- **Its windows are mixed-dominant.** 40 of 62 register windows carry a
  position anchor in-window, against 22 pure — the opposite profile
  from this set's genuine strippers (`boil_reg_cftc` 86 pure / 6 mixed).
  Transition language characteristically rides in on live books.
- **The standing specimens are users surfacing through the form.**
  Comstock FY2001: the rejected `sfas` form is its only CP-side fire,
  and the filing is ir+cp ACTIVE_YE — `boil_trans_133` ×2 inside the
  note carrying the live $25M swap and gas floors/collars (49 position
  windows, boil share 0.018). Newmont FY2000 (lane 06's own specimen):
  the transition mention itself carries the position — a $2.8M adoption
  liability for the commodity book; there the book is independently
  kept by anchored forms, but the mention is position-bearing, not
  boilerplate. Lane 13's rules-queue sibling is the third leg: pre-YE
  positions surfacing *only* as July 1, 2000 cumulative-effect
  adjustments are a population for which the transition form is the
  sole surfacing of a real position — a NOT gate would erase precisely
  the filings that item exists to recognize.
- **What handles lane 06's false-positive mass instead:** the mass is
  real on the CP side, but its cure in this set is the filing-level
  share rule, not a form gate — an INACTIVE filing whose whole
  derivative surface is standards-update boilerplate strips at the 0.90
  threshold because of its share, never because a transition form
  fired. This is pass-1 residue #2, now priced from both sides: the two
  lanes' readings converge — rejected as a keep on the CP side,
  declined as a NOT-context here, kept as context in both.

## Scored-noise thresholds — the strip rule, priced

Per register filing: stem windows (deriv-/hedg-/swap- stems, first 200),
each pure (boil form fires, no position anchor), mixed, or position-bearing.
Strip rule: pure share ≥ t **and** zero position-anchored stem windows.
Deduplicated by accession (219 filings):

| threshold t | ACTIVE_YE stripped (cost) | non-active stripped (value) |
|---|---|---|
| 0.50 | 1 | 9 |
| 0.80 | 1 | 8 |
| **0.90** | **0** | **8** |
| 1.00 | 0 | 7 |

The cost filing at t ≤ 0.80 is **CIK 49648 FY1997 (cp ACTIVE_YE, share
0.85, 0 anchor windows)** — a minimal-prose pre-133 user; its position is
stated without any token the pass-1 anchor set (outstanding / notional /
fair value / aggregate / carrying / balance sheet / $amount) catches. The
threshold therefore adopts at **0.90**, and any pass-2 anchor widening must
re-price against this specimen first. The 8 filings stripped at 0.90 are
all-INACTIVE adjudicated non-users whose entire derivative surface is
boilerplate — the stripper layer's proven yield on gold.

## Named specimens

- **Bonanza Goldfields 1439264 FY2012** — verified against the priced body:
  `boil_reg_cftc` ×3; the sample window is the Part III disciplinary
  enumeration ("Acting as a futures commission merchant, introducing broker,
  commodity trading advisor, commodity pool operator … regulated by the
  Commodity Futures Trading Commission") — regulatory boilerplate, no
  position. The register's verdict stands (all classes INACTIVE, panel cp=1
  manufactured). **But the strip rule does not strip Bonanza**: its stem
  share reads 0/4 because the manufactured mass (4,062 cp battery hits) is
  mining/commodity vocabulary, not derivative stems. The set *flags* the
  filing (CFTC form + express non-use in the register read); separating its
  mass needs a cp-stem window frame — pass-2 work, named below.
- **Darling Ingredients 916540 FY2012 (the R-D2 v2 specimen; the
  commission's "Whirlpool AOCI residue")** — the register holds no Whirlpool
  AOCI-residue specimen: Whirlpool's rows (FY1996–1999 pre-133, FY2017) are
  ACTIVE_YE, and its single `boil_aoci_reclass_near` fire (FY2017 body)
  sits beside live positions. The residue specimen of record is Darling's
  irA1. Priced here: the aoci phrase form's first window in Darling is the
  *live* BBP programme's estimated $0.3M reclassification — the phrase forms
  fire on live-hedge AOCI mechanics in the very filing that carries the
  residue, and on the span panel the NEAR form fires 4 present_use /
  3 false_friend / 1 historical_only (the residue span itself). **Phrase
  forms cannot separate residue from live AOCI.** The separating signature
  is R-D2 v2's mechanical one — nonzero reclassification, zero
  current-period OCI recognition, no current fair-value table row — a
  table-shape, owned by the R-D2 rule, adjacent to this set exactly as the
  commission framed it.
- **SFAS 133 transition-adjustment form — Comstock 23194 FY2001.**
  `boil_trans_133` ×2; verified window: "On January 1, 2001, Comstock
  adopted Statement of Financial Accounting Standards No. 133 …" — inside
  the same note that carries the live $25M swap and the gas
  floors/collars book (ir + cp ACTIVE_YE, 49 position windows, boil share
  0.018). Across the register the form fires in 22 active vs 2 non-active
  filings with mixed-dominant windows (22 pure / 40 mixed): adoption-era
  transition language **rode in on live books** and does not strip.
- **R-D3 specimens 737468 FY2009 / 1624794 FY2018** — both ACTIVE_YE
  filings whose Note 1 boilerplate spans are the stage's priced errors;
  filing-level shares 0.20 / 0.32 with 144 / 53 position windows. The set
  confirms the stage's read: their boilerplate is a minority stratum over
  real positions, separable at span level only by the R-D3 rule, not by
  filing-level stripping.

## Detector account — per-class spotting (SPEC §7, owner direction 2026-11-29)

"Detectors spot; nothing chains": this set is an independent detector —
it chains nothing, refines no other set's detection, and its deposits are
features, never states. Its account, restated per class from the pass-1
data of record (deduplicated 219 filings; strip = share ≥ t and zero
position-anchored windows):

| class | register INACTIVE rows | spotted at t = 0.90 | ACTIVE_YE cost at 0.90 | cost at 0.80 |
|---|---|---|---|---|
| ir | 131 | 8 | 0 | 0 |
| fx | 146 | 8 | 0 | 0 |
| cp | 150 | 8 | 0 | **1** |
| cr | 197 | 8 | 0 | 0 |
| eq | 180 | 8 | 0 | 0 |

Read plainly, with the limitation the pooled account concealed: the 8
spotted filings are the *same* 8 filings in every class — each is
INACTIVE in all five classes — so the set's spotting is filing-level,
and the per-class account is uniform by construction, not five
independent spottings. The one cost the pooled table carried also
resolves per class: at t = 0.80 the entire cost is cp's (CIK 49648
FY1997, cp ACTIVE_YE; its other four classes are INACTIVE and would
have spotted correctly). And the boundary of the set's spotting is
exact: **119 of the 219 filings are mixed** (ACTIVE_YE in at least one
class, INACTIVE in at least one other), and inside those filings the
set spots nothing — a genuine position anywhere in the filing blocks
the strip everywhere, so a class whose surface in that filing is pure
boilerplate goes unspotted. The set spots non-use only in the
all-INACTIVE stratum (82 filings; 8 spotted at 0.90). That is the
honest per-class account, and it names pass 2's conformance work:
per-class stem frames — the cp-stem frame already queued, joined now
by cr and eq stem families and an ir/fx rate-vs-currency split — so
each class's share is computed on its own stems and the set spots per
class inside mixed filings, as the direction requires.

## Extracted candidates — admission terms (SPEC §7 ML direction, 2026-11-29)

Boilerplate is a feature family like any other: when ML / n-gram
derivation from the gold produces NOT-context candidates, they price
against this set **on the same terms as every hand-seeded form** — no
extracted feature enters the set unpriced, and derivation provenance
confers nothing. The terms, as pass 1 applied them: population docs /
occurrences over both body stores; register active-vs-non-active filing
split; window pure/mixed profile against the position-anchor set; span
false_friend / present_use fires where the panel carries the form. A
candidate adopted as NOT-context must additionally show the stripper
profile the SFAS 133 candidate failed (above): non-active skew,
pure-dominant windows, and no standing ACTIVE specimen surfacing
through the form. Support below the cell floor is a specimen, not a
feature (SPEC §7), however clean its mined price looks.

First candidates received under this rule, from lane 11's pass-4 mining
(`pricing/nonuse-pass4.md` §B, priced there as extraction noise in the
eq window): **"component of stockholders' equity"** (6 INACTIVE /
0 ACTIVE filings) and **"cash flow hedges are"** (5 / 0) — AOCI /
equity-statement language co-occurring with eq-INACTIVE rows. On lane
09's terms they are **specimens, not features**: support of 6 and 5
filings is below any floor, and lane 11's own caveat applies with full
force — window scope is not class scope unless the n-gram's subject is
the class. They are queued for the pass-2 venue pricing run, where they
price on this set's surfaces like any other candidate; nothing about
them is adopted here.

## Reconciliation line — convergence look, pass-1 cycle (SPEC §7 standing form)

Inventory checked: `battery/gen.json` (acct-cik `defs/gen_regex.py`
extract; lane 02's dated inventory artefact has not landed under its
own name yet, so the battery extract stands as the checked version —
the look re-runs against the dated artefact when it lands), read
against the boil set's vocabulary in `pricing/boil_pass1.py`. Gaps
found, both directions:

- **Inventory → lane:** four `DERIVATIVE_STDS` cites the set does not
  carry — **ASC 480**, **SFAS/FAS 150**, and the IFRS family
  (**IFRS 9 / IAS 39 / IAS 32**, foreign-private-issuer filings) — plus
  two `VALUATION_MODELS` members (`BSM` acronym, generic
  option-pricing-model phrase). All enter the pass-2 pricing queue as
  loose candidates on the admission terms above; none is adopted
  unpriced. Covered and confirmed: ASC 815 (incl. 815-40), SFAS
  133/161, ASC 820 / SFAS 157, EITF generic (incl. 00-19), Black-Scholes
  / Monte Carlo / binomial / lattice.
- **Lane → inventory:** the battery carries no extract of the modules
  this set's core families seeded from — `defs/acct_std.py`,
  `defs/exclusion_regex.py`, `defs/prefiltered_lib.py` (the NoiseReason
  taxonomy), `defs/regul.py` are present in the scout clone and absent
  from `battery/` (its modules are the per-class regexes, gen, and
  core). **Answered by lane 02 (2026-11-29):** the absence is in the
  battery's extraction, not the inventory — all four modules are
  carried in the dated inventory's first edition
  (`harvest/acct-cik-inventory-2026-11-29.md`, afcb27b) at module
  granularity with list inventories (acct_std 18 lists / 262 entries;
  exclusion_regex 7 / 98; prefiltered_lib 5 / 32; regul 2 / 62), inside
  lane 02's named relevant set, so the hourly scripted diff extracts
  them every pass. The set's policy / def / transition / aoci / reg
  families therefore reconcile against the dated inventory (2026-11-29
  edition) for these four, not the scout clone directly; the battery
  extraction gap stands as a battery-side fact only. One bound carried
  from the artefact: function-level compositions count as zero in the
  mechanical extraction — lane 09 needs no entry-level deepening this
  cycle (pass-2 pricing reads patterns from source, as pass 1 did);
  `acct_std.py` is named first in line if that changes.

## Principle of record — derivation is by combination (owner, 2026-11-29)

As in the old tagging system, it takes a combination of features to
derive the correct answer. This set already works in that form, and the
principle is recorded here so no later pass un-forms it: the strip rule
is a combination — the scored-noise share (itself an aggregate over the
form set × window purity) **×** zero position-anchored windows — and
**no single form in this set strips anything**. The per-form prices in
pass 1 stand as inputs to combinations, not as strippers: where the
report above calls `boil_reg_cftc` and `boil_legal_deriv` "near-pure
window strippers," that phrase is read under this principle as
near-pure *window markers* — their force exists only inside the share
computation. Pass 2's combination pricing (share × anchor widenings ×
era × per-class stem frames) is the principle's own work, already
queued in that form.

## Candidates received — lane 03 KMeans pass 1 (2026-11-29): held for pass-2 pricing

Lane 03's KMeans extraction pass (`mining/kmeans-pass1.md`, 320b7d9)
emitted context-family phrases addressed to this set, received here
under the admission terms above — **nothing adopted; all price on the
pass-2 surfaces** (docs/occ, register A/N, window pure/mixed, span
FF/PU), and lane 03's shared held-out pricing over its 25 candidates
(its pass-2 harness) is an input to, never a substitute for, this
set's own pricing:

- **PSLRA safe-harbor family** (a small pure cluster in the ir/fx/cr/eq
  INACTIVE bases): `private securities litigation`, `litigation reform
  act`, `securities litigation reform`, `private securities`,
  `consolidated results`, `future events`. Forward-looking-statements
  boilerplate — a candidate new context family (safe-harbor), not
  derivative vocabulary.
- **Incorporation-by-reference family**: `reference to exhibit`,
  `filed as exhibit`, `incorporated herein`, `herein by reference`,
  `fiscal year ended`. Document-structure text, candidate context
  family; two members (`fiscal year ended`, and `future events` /
  `consolidated results` above) are generic fragments whose mined
  purity may not survive this set's surfaces — the pricing decides.
- **Regulatory-assets set** (utility context, shared with lane 11 —
  lanes 09/11 to price or drop): `regulatory assets`. Industry
  vocabulary from the pre-2001 draw's composition; prices here as a
  context candidate, with lane 11's disposition its own.

**Harness price received (lane 03 bake-off pass 2, 0831c38) — the
number pass 2 must meet.** Under the shared harness (survival =
pricing-half precision ≥ .80 at ≥ 3 support, held-out): the **PSLRA
set prices .625 on B-fx (support 8) and does not hold held-out** — the
family stands as **unpriced context only**, downgraded from candidate;
its pass-1 cluster purity was an artefact of clustering INACTIVE
bases, and safe-harbor language is filing-universal, not
class-INACTIVE-specific. Two of this set's candidates **survive** as
priced INACTIVE-side separation support on the harness:
`regulatory assets` (1.0, support 6, B-cr) and `reference to exhibit`
(.80, support 5, A-fx — at the boundary). Survival there is not
adoption here: both still price on this set's own surfaces in pass 2
before either enters the share computation, per the diversification
rule. The remaining incorporation phrases and the PSLRA singles carry
no held-out survival and stay loose candidates for pass 2 to price
or drop.

**Span-construction note riding with them, accepted for pass 2:**
lane 03's windows captured exhibit-index text when the subject token
was an exhibit reference. This set's window construction inherits the
hazard — a ±350-char window centred on an exhibit reference is
document-structure text, not prose — so pass 2 prices exhibit-index
windows as a named window class in the share computation rather than
letting them read as boilerplate or position context.

## Deposits (gold set, this lane's own hand)

- `register/FEATURES.md`: `boil.forms`, `boil.share`, `boil.residue`
  registered under lane 09 before use.
- `register/knowns.csv`: the `boil` payload deposited on **1,202 rows /
  219 filings** — every register filing the pass priced, all five classes
  per filing (CORE whole-document form): forms present (with occurrence
  counts on the 20 specimen filings), the scored-noise share with its run
  of record, and `boil.residue` on the five named residue rows (Darling ir,
  Comstock ir + cp, Bonanza cp, 49648 cp). Verified post-deposit: no state,
  core field, or pre-existing feature altered on any row.

## Residue the set cannot separate (named, priced)

1. **AOCI residue vs live AOCI mechanics** — phrase-inseparable (above);
   separation lives in R-D2 v2's mechanical signature, a table shape.
2. **Transition/adoption language over live positions** — `boil_trans_133`
   and `boil_adopt_asu` fire predominantly inside active filings; they mark
   era and adoption posture, never non-use.
3. **Commodity-vocabulary manufactured mass (Bonanza class)** — outside the
   derivative-stem window frame; needs the cp-stem extension before the
   strip rule reaches it.
4. **Capability language inside active filings** — `boil_cap_fromtimetotime`
   fires in 75 active register filings; it separates only inside the share
   computation (a filing that is *only* capability language strips; a
   filing that merely *contains* it does not).

## Pass-2 queue (this lane's next commission, self-named)

- cp-stem window frame (futures/forward/commodity stems) so the strip rule
  prices the Bonanza class; re-price thresholds on the widened frame.
- Combination pricing per SPEC §7 before any cascade adoption: boil share ×
  position-anchor widenings (the 49648 specimen is the test), era-split
  thresholds (pre-133 share distribution differs from the tabular eras).
- AOCI mechanical signature as a table-shape form, priced with lanes 08/10
  against R-D2's specimen set — the one residue here with a known separator.
