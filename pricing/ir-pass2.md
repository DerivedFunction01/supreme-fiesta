# IR pass 2 — combination pricing (lane 04)

Findings first. The Tier-2 frontier is now priced, and it sits at the
anchor gates: gating the carrier on **any** of the four w20 anchors
keeps 11 of 12 adjudicated ACTIVE_YE filings while cutting adjudicated
INACTIVE fire from 8 to 5 (panel precision .895 → .973 at recall .849);
requiring **≥2 anchors** keeps the same 11 ACTIVE, cuts INACTIVE fire
to 4, and takes panel false positives to **zero** (precision 1.0,
recall .779). The forward-starting NEAR adds exactly nothing over the
carrier on this population, and the niche union adds 13 documents of
which none is a panel positive and one is a register INACTIVE — both
earn their place as Tier-2 signals, not as recall forms. The
**year-anchor stage does not earn elimination at window scale**: over
±600-char windows it eliminates 0 of 8 carrier-fired INACTIVE filings
under every variant, because the fiscal-year token is ambient in a
10-K window and binds nothing — the priced mechanism from pass 1
(terminated/prior-year positions in position language) lives at
sentence scale, which is the contingent sentence stage's work, now
with a priced negative behind it. **Caps/floors**: separated as the
owner correction requires (leaves on the terms alone, separation as
cascade work), the named false friends prove to be the small part of
the problem — the cap leaf's residue is 73% unclassified OTHER
occurrences (equity-style and limit senses), and separated cap/floor
sets added over the carrier bring 349 documents carrying panel
tp +3 / fp +48 and register +9 INACTIVE / +0 ACTIVE. No separated
cap/floor form is adopted as IR evidence; the leaves stay in the tree
and the separation prices stand as their cascade record.

## Run of record

- Venue fire on **local-main (MSI)**, the primary route (Colab
  standard overflow, reopened by owner ruling 2026-11-28, was not
  needed): run `deriv-ir-pass2-20261129T025845Z`, caller
  `derivative-user:lane-04`, exit 0, 195 s wall over all 1,000 fixture
  bodies, 0 failures. The fixture store was **not** re-uploaded: the
  run links the byte-identical venue-side copy in the EQ lane's run
  dir and verifies sha256 `e0e9bbf0…f532f` before pricing (the pass-1
  cure, applied by construction).
- Script `pricing/ir_pass2.py`; data `pricing/ir-pass2-data.json`
  (45,052 bytes, sha256 `1421be8a…e03a2`, returned via readback runs
  `deriv-ir-pass2-read-20261129T030649Z` (integrity) and
  `…T031049Z` / `…T031312Z` (gz chunks, reassembled hash-verified)).
- Bases unchanged from pass 1: panel join 196 docs (86 ir=1 / 110
  ir=0, reference reading); register 40 IR-adjudicated docs
  (12 ACTIVE_YE, 25 INACTIVE, 1 EXITED_YE, 2 UNRESOLVED, ground
  truth). Form definitions are pass 1's, unchanged — the carrier
  reproduces pass 1 exactly (297 docs, panel 77/9/9, register
  12 A / 8 I / 1 E), and the flat phrase is a strict subset of the
  NEAR carrier on this population.

## The Tier-2 frontier (combination pricing)

Register columns are fired counts over adjudicated docs (A = of 12
ACTIVE_YE, I = of 25 INACTIVE; the EXITED_YE doc fires under every
combination through ≥2 anchors and goes silent only at all-anchors).

| combination | docs | panel P / R | panel tp/fp/fn | reg A | reg I |
|---|---|---|---|---|---|
| C (carrier union) | 297 | .895 / .895 | 77/9/9 | 12 | 8 |
| C & any-anchor w20 | 254 | .973 / .849 | 73/2/13 | 11 | 5 |
| C & ≥2 anchors w20 | 220 | 1.000 / .779 | 67/0/19 | 11 | 4 |
| C & all anchors w20 | 87 | 1.000 / .256 | 22/0/64 | 6 | 2 |
| HEAD (C ∪ F ∪ N) | 310 | .885 / .895 | 77/10/9 | 12 | 9 |
| HEAD & any-anchor w20 | 260 | .961 / .849 | 73/3/13 | 11 | 6 |
| HEAD & ≥2 anchors w20 | 222 | .985 / .779 | 67/1/19 | 11 | 5 |
| C ∪ any-anchor w20 (recall side) | 318 | .811 / .895 | 77/18/9 | 12 | 11 |

Reading:

- **The gate is where the anchors earn.** As a union the anchors add
  21 documents and 9 panel false positives at zero recall gain; as a
  gate they are the whole Tier-2 trade. The any-anchor and ≥2 gates
  lose the *same single* ACTIVE doc — one adjudicated user whose swap
  mentions never come within 20 tokens of any anchor — and no other.
  (The doc cannot be named from the deposited data: neither pass saved
  per-doc fired sets. Pass 3 deposits them; see below.)
- **Per-anchor in combination** (panel P/R; register A/I):
  fair value w20 — 1.000/.756, A 11, I 5 (the best single gate;
  pass 1's worst-fp anchor singly, fp 7, is fp 0 in combination);
  designated w20 — 1.000/.593, A 9, I 3 (cuts INACTIVE deepest, costs
  3 ACTIVE); notional w20 — .982/.640, A 7, I 3 (the expensive gate:
  five ACTIVE filings' swaps sit >20 tokens from "notional");
  outstanding w20 — .977/.488, A 10, I 3.
- **Width sensitivity**: w35 buys panel recall at no register cost —
  designated 51→54 tp (register unchanged), notional 55→58 tp and
  ACTIVE 7→8. The w20 frontier above is therefore slightly
  conservative; w35 variants of the ≥2 gate are a pass-3 pricing.
- **Forward-starting NEAR (F)**: its 30 documents are a strict subset
  of the carrier's on this population — marginal over C is exactly
  zero docs, zero tp, zero register change. Retained as a zero-fp
  Tier-2 signal (panel fp 0, register 2 A / 1 I), not a recall form.
- **Niche union (N)** — swap agreements, treasury locks, swaptions,
  IR futures/collars: alone it is a strong set (211 docs, panel
  P .964 / R .616, register A 11 / I 3, driven by "swap
  agreement(s)"), but its recall is a subset of the carrier's where
  both bases can see: over C it adds 13 docs = panel tp +0 / fp +1,
  register +1 INACTIVE. Entering HEAD *before* the anchor gate makes
  the gated headline strictly worse (HEAD & ≥2: fp 1, I 5 vs C & ≥2:
  fp 0, I 4). Niche forms stay out of the gated headline; they are
  Tier-2 corroboration, priced as such.
- **Era split of the gate's panel cost**: the any-anchor gate is free
  in FAS 161 (tp 9→9) and ASU 2017-12 (tp 33→33, fp 5→1); its recall
  cost concentrates in the offsetting era (tp 29→26, fn 4→7) and one
  FAS 133 doc (tp 6→5). Register cells are too small for era claims.

## The year-anchor stage — priced, and not earned at window scale

Method: for every doc firing the carrier or an anchor, windows of
±600 chars around each "interest rate" / "swap" occurrence (merged,
cap 16) were classified by pass 1's mechanism classes crossed with the
years the window cites relative to the filing's fiscal year —
CURRENT_FY (position/other language citing FY), CURRENT_UNANCHORED,
CURRENT_FUTURE, HISTORICAL (termination language, or position language
citing only earlier years), WEAK_POT / WEAK_NONUSE / WEAK_POLICY.
Three stage variants (strict FY-only; FY+unanchored; FY+unanchored+
future) were applied as elimination over five gates.

Result: **elimination is not earned anywhere.** On the carrier gate,
every variant eliminates **0 of 8** register INACTIVE filings (and 0
ACTIVE — the stage is safe only because it is inert). Across all
gates and variants the stage's total register yield is 1 INACTIVE
doc (HEAD gate, strict variant only), against 10 headline documents
removed. The register's one EXITED_YE doc (BGSF FY2023,
`0001474903-23-000031`) is eliminated by **no** variant: its window
profile is CURRENT_FY 7 / HISTORICAL 3 / CURRENT_UNANCHORED 2 /
WEAK_POT 2 — the exit is narrated inside FY-dated statements, so at
window scale the filing reads as current.

Why, mechanically: a ±600-char window in a 10-K almost always contains
the fiscal year as an ambient token (statement dates, "for the year
ended December 31, FY", cover references) whether or not the year
binds the position the window was taken around; and position language
with no year in the window defaults to current. Every carrier-fired
INACTIVE register doc carries CURRENT_FY or CURRENT_UNANCHORED
windows — Graco FY2002 has 3 CURRENT_FY windows around policy-only
swap mentions; Greene County FY2013, whose filing states non-use
three times, still profiles CURRENT_UNANCHORED 9 / CURRENT_FY 3
against a single WEAK_NONUSE window. The composition signal exists
but is sub-gate strength: current-class window share is 63% over
ACTIVE docs' windows vs 56% over INACTIVE docs'. Population profile
over gated docs (4,700 windows): CURRENT_FY 1,740,
CURRENT_UNANCHORED 1,083, HISTORICAL 636, WEAK_POT 493, WEAK_POLICY
412, WEAK_NONUSE 171, CURRENT_FUTURE 165.

Disposition: no year-anchor elimination is adopted. The stage's
priced negative is the evidence that year binding must happen at
sentence scale — the year token syntactically bound to the position
sentence — which is the contingent sentence-level stage; this pass
names it as that stage's first priced candidate, with the window
profiles above as its baseline. The ratio form (termination evidence
outweighing current-position evidence, per the plan's EXITED_YE ratio
rule) remains unpriced at sentence scale and is **not** closed.

## Caps and floors — leaves separated, priced, not adopted as evidence

Per the owner correction (lanes/04-ir-cascade.md), cap and floor
entered as leaves on the instrument terms alone — 413 cap docs /
1,928 occurrences, 406 floor docs / 2,566 occurrences — and the
separation was done here as cascade work: every occurrence's ±350-char
window classified MKTCAP / FLOORSPACE / DEBT_FEATURE (FLR_CAP:
debt-agreement context + rate context in window) / IR_CONTEXT /
OTHER, then the separators priced on both bases.

Occurrence classification:

| leaf | occ | MKTCAP | FLOORSPACE | DEBT_FEATURE | IR_CONTEXT | OTHER |
|---|---|---|---|---|---|---|
| cap | 1,928 | 36 | — | 66 | 418 | 1,408 (73%) |
| floor | 2,566 | — | 444 | 139 | 456 | 871 (34%) |

Separator outcomes (kept / eliminated / carried at doc level; panel
tp/fp; register fired among leaf docs):

| separator | cap docs | floor docs | reading |
|---|---|---|---|
| leaf alone | 413 (52/42; A 7, I 13) | 406 (38/36; A 7, I 8) | pass-1 counts reproduced |
| filing-level context (∩ "interest rate" anywhere) | 390 (52/40; A 7, I 13) | 368 (38/32; A 7, I 8) | nearly inert — the phrase is ambient at filing scale |
| window context (≥1 IR_CONTEXT occurrence) | 110 (18/8; A 1, I 3) | 97 (17/4; A 0, I 3) | the sharp separator — and it fires in almost no ACTIVE register docs |
| NOT stack (survives ¬MKTCAP/¬FLOORSPACE/¬DEBT) | 400 (51/39; A 6, I 13) | 335 (33/24; A 5, I 7) | eliminates 13 cap docs, 71 floor docs |
| NOT stack without the debt NOT | 403 (51/39) | 362 (35/28) | the debt-feature NOT earns 27 floor docs / fp −4; ~0 on cap |

What the separation prices:

- **Floor-space is the one NOT that earns at scale** (444
  occurrences; 71 floor docs fully eliminated; panel fp 36→24 at
  tp 38→33). The debt-feature (FLR_CAP) NOT earns modestly on floor
  and is occurrence-real on both leaves (66 cap / 139 floor
  occurrences). Market-cap is occurrence-small (36) — not because
  market-cap text is rare, but because "capitalization" never enters
  the `\bcaps?\b` leaf at all; the leaf's market-adjacent mass
  arrives hyphenated (small-/mid-/large-cap) and lands in OTHER.
- **The cap problem is the OTHER residue, not the named false
  friends.** 73% of cap occurrences classify as none of the priced
  classes (equity-style senses, "cap on" limits, cap rates, and
  unexamined senses). The NOT stack therefore removes only 13 of 413
  cap docs, and **zero** of the 13 register INACTIVE cap docs — every
  one keeps a surviving OTHER/IR_CONTEXT occurrence. The next
  separator for cap is an equity-style context NOT (small/mid/
  large-cap + capitalization contexts); it is surfaced here as a
  named, unpriced form — pass 3 prices it or the residue stands as
  measured.
- **The marginal test settles adoption.** Separated cap/floor
  (window-context ∪ NOT-stack survivors, 561 docs) added over the
  carrier: +349 docs, panel tp +3 / fp +48, register +9 INACTIVE /
  **+0 ACTIVE**. Whatever true IR caps/floors exist in this
  population, they are already inside the carrier's set or below
  this separation's resolution. No separated cap/floor form is
  adopted as IR evidence or as a headline addition. The leaves stay
  in the tree (the instruments exist; the correction stands), the
  separation prices above are their cascade record, and cap/floor
  recall against the register's ACTIVE docs remains carried, not
  closed: the register holds no cap/floor-only ACTIVE specimen to
  price it against (the 7 ACTIVE leaf docs per leaf are all
  carrier-fired already).

## Other-class specimens (deposited; no other set built)

28 screen hits, as pass 1 (same screens, same population). Genuine
specimens, with mechanism:

- **Weather derivatives** — `0001193125-06-043961`: reinsurer's
  product line ("weather and credit protection… weather
  derivatives"), third independent confirmation.
- **Freight derivatives as own positions** (CP/other boundary):
  `0000823277-16-000065` (CHS — "Commodity and freight derivatives"
  in the offsetting table) and `0001193125-12-304472` ("foreign
  currency, commodity, and freight derivatives" position language).
  Both sit in the CP lane's FFA accession list — convergence, not
  duplication. The remaining 9 freight hits are freight-*forwarder*
  logistics prose (false screens), plus the weak IMAREX venue stake
  `0001193125-11-050252`.
- **Inflation swaps** (weak): `0000029644-26-000085` (fund-complex
  holdings list: "interest rate and inflation swaps") and
  `0001628280-23-005839` (broker product table — the accession the
  CP lane logged under emission/carbon and CR under inflation;
  three lanes, three reads of one broker-dealer table).
- **Variance swaps** (weak): `0001376986-25-000056`,
  valuation-policy mention.
- Total-return swaps: 11 hits, an EQ-adjacent known form, not
  other-class. The single carbon screen hit is ESG prose ("low
  carbon future"), a false screen, not a specimen.

## What this pass could not price

- **The identity of the one ACTIVE doc the anchor gates lose** —
  neither pass deposited per-doc fired sets, so it cannot be named
  from the record. Pass 3 deposits per-doc fired sets for at least
  the register docs; a gate whose cost cannot be named to a specimen
  is not fully priced.
- Sentence-scale year binding and the EXITED_YE ratio rule (above) —
  the contingent sentence stage's first candidates, with this pass's
  window profiles as their baseline.
- The equity-style cap NOT and w35 ≥2-anchor gate (named above).
- NEAR occurrence counts (doc-level only, as pass 1); era × mechanism
  cells (register n=40); EX-13 document-set effects (primaries only).
