# IR pass 3 — subset year-anchor, zero keep, per-doc sets, AOCI and R-B1 pricing (lane 04)

Findings first.

**Per-doc fired sets are deposited, and the anchor gates' cost is now
named.** Pass 2's unnamed lost ACTIVE is **Caterpillar (18230) FY2002**
— its Financial Products swap position is stated as a year-end
sensitivity estimate, and its swap mentions come within neither 20 nor
35 tokens of any anchor; it is lost by every gate at both widths. On
this pass's enlarged register basis the any-anchor gate loses 3 ACTIVE
(named below), the ≥2 gates lose 6 (w20) and 5 (w35).

**The carrier's register recall gap is one family, and its leaf is
priced (pass 3b).** The carrier fires 45 of 47 adjudicated ACTIVE_YE
on the enlarged basis; both misses — 357294 FY2010 and 1098151 FY2017
— are mortgage-pipeline books (interest rate lock commitments and
forward sale commitments) whose evidence prose has no swap token.
The IRLC leaf family ("interest rate" NEAR6 lock, "interest rate
lock(s)", "interest rate lock commitment(s)") added over the carrier
captures **both**, at +14 documents, +1 register INACTIVE, panel
tp +1 / fp +2: under C ∪ tail the register reads **ACTIVE 47/47**,
panel precision .876 / recall .907 against the carrier's .895 / .895.
The tail union is a build candidate beside the forward-starting NEAR:
a zero-ish-fp niche family whose recall is disjoint from the swap
carrier's by construction.

**Year-anchor elimination is not earned in the owner's scoped form
either.** The subsets where anchoring was to bind are nearly empty of
the population they were meant to separate: sparse-prose carrier
units number 3 documents (≤3 windows) and 3 (≤5 carrier sentences),
historical-only units number 2 at window scale and **0 at sentence
scale**, and none of them is a register-adjudicated INACTIVE. At
sentence scale every elimination variant on every subset eliminates
**0 INACTIVE and 0 ACTIVE** — it is inert, because every carrier
filing, including the terminated-book INACTIVE filings, carries
current-class sentences (comparative columns with a current year,
unanchored programme language). At window scale the strict variant is
worse than inert: it eliminates 1 ACTIVE — **Annaly (1628280) FY2020**,
whose $34.3B swap book sits in a dateless linearized table — and
still 0 INACTIVE. No year-anchor elimination is adopted at any scale
or subset. The 14 carrier-fired register INACTIVE filings are dense,
current-language-carrying documents; their separation is the typed
decision stage's work, and this pass's per-doc profiles are its
baseline.

**The current-year-zero keep is a routed signal, not an elimination.**
Zero-lexicon sentences anchored to the filing's year flip 22 carrier
documents; on the register that trade is **1 correct INACTIVE flip
against 1 false ACTIVE flip**, and the pair names the mechanism
exactly: Whirlpool FY2017's zero covers *all* swap agreements, plain
and cross-currency (correct flip), while 23194 FY2001's zero is
scoped to a subset of its book beside a stated $25M swap outstanding
(false flip). The zero family's scope failure modes, all named on
this basis: **segment-scoped** (Caterpillar FY2002 — Machinery holds
no swaps, Financial Products holds them), **subset/designation-
scoped** (23194 FY2001), and **prior-year comparative** (910606
FY2012, unanchored variant — five forward-starting swaps beside a
prior-year zero). Coverage is the other half of the verdict: the
lexicon reaches only 3 of 91 adjudicated INACTIVE filings at all.
A zero counts as affirmative INACTIVE evidence only where its scope
covers the whole class position, and scope is not visible to the
sentence form — zeros route to the decision stage with the scope
question attached; they do not eliminate in the tree.

**AOCI corroborates and never decides — priced on both bases.**
Register census (current rows, last-in-file): 28 IR rows carry AOCI
content — 16 ACTIVE_YE (live hedges, AOCI corroborating a position
stated elsewhere), 11 INACTIVE and 1 EXITED, whose AOCI shapes are
the residue family by form: **discontinued-hedge reclassification
tail** (916540 FY2012 EXITED — swaps settled Dec 2010, $260K still
reclassifying in 2012; Whirlpool FY2017 — $1M reclassified in each of
2017/2016, zero current-period OCI; 355811 FY2019 — AOCI component
zero at the prior year-end, reclassifications in 2017/2018 only;
1138118 FY2021 — legacy AOCI labels and termination fees beside an
express no-swaps-outstanding statement), **frozen AOCI line** (851205
FY2017 — "losses on currency swaps … $1,271,000 in each year",
unchanged), and **non-derivative AOCI** (98720 FY1998/FY1999, 817720
FY2002, 94344 FY2004, 1130144 FY2006, 276720 FY2006, 828944 FY2010 —
available-for-sale securities and pension AOCI, never derivative
evidence under R-D2 v2). Tree-side, the AOCI forms agree: `aoci_swap`
windows fire in 25/47 ACTIVE, 6/91 INACTIVE and 3/3 EXITED register
docs, and in combination with the carrier the panel false-positive
count is **0** — AOCI is a strong corroborator. But the residue
signature proxy (reclassification present, no position words in
window) fires in 8 ACTIVE filings, so the signature does not isolate
the residue at window scale, and the carrier + residue-signature +
no-anchor set is 2 documents with no register member — the residue
is separable only where the *filing-level* facts are read together
(live position table present/absent, current-period OCI zero), which
is R-D2 v2 as the decision stage carries it, not a tree form.
Whirlpool FY2017 is the standing specimen on both bases at once: it
fires the carrier and passes the any-anchor and ≥2-anchor35 gates
(genuinely live fx/cp swap vocabulary bleeding into the class forms),
and its correct separation in this pass comes only from its anchored
zero — the routed signal above.

**R-B1 priced: an express no-interest-rate-swaps statement defeats
double-grounding for swaps not named cross-currency interest rate
swaps; named CCIRS double-grounds regardless.** Census over the
current register (223 IR filings): 29 filings carry the `ccirs` flag
— 24 read ir ACTIVE_YE (21 with fx also ACTIVE, 3 ir-only), and the
5 that do not are four both-class INACTIVE filings where the CCIRS
mention is historical or absent at the anchor, plus 851205 FY2017
(frozen AOCI line only). No named-CCIRS filing carries an express
no-rate-swaps statement, so the double-grounding of named CCIRS is
uncontradicted on the register. Plain "currency swap" filings with
no CCIRS naming number 17; exactly one has currency swaps
outstanding at year-end with fx ACTIVE and ir INACTIVE — **Heinz
(46640), Note 12: ~$350M "currency swap contracts" inside the
Foreign Currency Contracts note, beside the express statement
"there are no interest rate swap agreements outstanding"** (the
rows are keyed FY1997; the read's anchor is April 29, 1998 — the
period caveat is lane 13's re-keying item, and this price attaches
to the anchored read, not the key). The proposed register
amendment, for the coordinator seat's adoption: *R-B1 v2 — double-
grounding applies to swaps the filing names cross-currency interest
rate swaps (or describes as exchanging interest streams in two
currencies). A swap named only a currency swap, in a filing that
expressly states no interest rate swap agreements are outstanding,
grounds fx alone; the express statement is recorded on the ir row
as the defeating evidence.* The mechanical alternative — grounding
Heinz ir ACTIVE against its own express statement — would make the
rule manufacture a false present-use, the same error class as the
panel's ir=1 on Whirlpool.

**Era × band: the dense band carries the class.** On the panel join,
nearly all positives sit in the dense band (>15 carrier sentences);
the ≥2-anchor gate reads precision 1.000 in every dense cell at
w20, and at w35 in all but FAS 133 dense (one fp, P .800), with
dense-cell recall .77–.91 (w20) and .80–.94 (w35). Sparse and mid bands are
INACTIVE-heavy on the register (mid band: 23 register INACTIVE
filings across eras, carrier firing in a handful) — the bands where
Tier-1 keeps are cheapest to carry and most expensive to trust. The
pre-2001 era has **no panel-joined cells in this population** (the
fixture store holds one pre-133 body and it is not panel-joined), so
no era price is stated for it from this pass; its register
composition on the current basis is 27 ACTIVE / 41 INACTIVE /
2 EXITED / 1 UNRESOLVED of 71, priced by readers, not by this tree.

**Caps/floors: the equity-style NOT names the residue's largest
class, and adoption still fails the marginal test.** With the EQCAP
class (small/mid/large-cap, capitalization, cap-rate and limit
senses) given priority, pass 2's 73% OTHER cap residue decomposes:
EQCAP 591 of 1,928 occurrences (31%), OTHER 881 (46%), IR_CONTEXT
379, DEBT_FEATURE 61, MKTCAP 16. The NOT stack with EQCAP cuts cap
documents 413 → 317 and panel fp 42 → 29, at tp 52 → 41 and register
ACTIVE fired 30 → 26 — it removes true and false fire together.
Separated cap/floor added over the carrier remains +351 documents
for panel tp +3 / fp +50 and register +31 INACTIVE against +2
ACTIVE — and both of those ACTIVE captures are the mortgage-
pipeline specimens of pass 3b, whose cap/floor fires are incidental
to their IRLC evidence, not cap/floor derivatives. No separated
cap/floor form is adopted; the leaves stay in the tree and their
separation record now includes the EQCAP class.

**The EXITED ratio rule is not earned at sentence scale.**
Termination sentences are too sparse to outweigh: at hist/cur > 0.5
the flag catches 1 of the 3 carrier-fired register EXITED filings
(30697 FY2008) with 1 false ACTIVE (1104659 FY2005) among 7 flagged
documents; at > 1.0 it flags 1 document and catches none. EXITED_YE
on this class remains a reader/decision-stage state.

## Run of record

- Venue fire on **local-main (MSI)**: pass 3 run
  `deriv-ir-pass3-20261129T124403Z`, caller `derivative-user:lane-04`,
  exit 0, 230 s wall over all 1,000 fixture bodies, 0 failures;
  pass 3b run `deriv-ir-pass3b-20261129T125718Z`, exit 0, 153 s.
  Scripts `pricing/ir_pass3.py`, `pricing/ir_pass3b.py`; data
  `pricing/ir-pass3-data.json` (288,507 bytes, sha256
  `2cd381d3…603f467e`) and `pricing/ir-pass3b-data.json` (4,050
  bytes, sha256 `c4604eec…802439bd`), both collected by chunked
  readback and hash-verified on reassembly.
- **Fixture route changed by necessity, recorded:** the venue-side
  fixture copy every earlier pass linked was trimmed with the EQ
  lane's run dir; a venue probe found every `fixture.sqlite` on
  local-main was a dangling symlink to it. The store was re-staged
  from this VM's held copy (sha256 `e0e9bbf0…f532f`, identical to
  passes 1–2) in seven small fires (`deriv-ir-stage-p0..p6`, three
  8 MB parts each — the channel cut every larger fire, at parts 15,
  5 and 7 respectively, and one fire's dispatch died in a service
  restart and was re-fired fresh). Pass 3's run dir holds the
  assembled store as a real file; it is the venue-side copy later
  passes should link, until it too is trimmed. One earlier pass-3
  fire (`…T121132Z`) failed at the absent-copy check and one
  (`…T121731Z`) at upload; neither priced anything.
- **Basis change against pass 2, explicit:** the register snapshot
  is the current register (1,217 rows), not pass 2's. The fixture
  population's adjudicated IR join is now **150 documents (47
  ACTIVE_YE, 91 INACTIVE, 3 EXITED_YE, 9 UNRESOLVED)** against pass
  2's 40, because lane 13's adjudication since pass 2 drew heavily
  on this store. Register deduplication is last-in-file per
  cik/year/class, the register's supersession convention (Crown
  FY2008's current row is the R-B1 superseding ACTIVE_YE row).
  Result preservation is therefore checked where it can be: on the
  panel basis every pass-2 headline number reproduces **exactly**
  (carrier 77/9/9; any-anchor .973/.849; ≥2-anchor fp 0), and every
  register difference from pass 2's report is the enlarged basis,
  not a form change — form definitions are pass 1's, unchanged.

## The w35 frontier (pass 2's named pass-3 pricing)

| combination | docs | panel P / R | panel tp/fp/fn | reg A fired | reg I fired |
|---|---|---|---|---|---|
| C & any-anchor w20 | 254 | .973 / .849 | 73/2/13 | 42/47 | 9/91 |
| C & ≥2 anchors w20 | 220 | 1.000 / .779 | 67/0/19 | 39/47 | 6/91 |
| C & any-anchor w35 | 261 | .961 / .861 | 74/3/12 | 43/47 | 10/91 |
| C & ≥2 anchors w35 | 231 | .986 / .814 | 70/1/16 | 40/47 | 7/91 |
| C & all anchors w35 | 109 | 1.000 / .326 | 28/0/58 | 18/47 | 1/91 |

No w35 point dominates its w20 counterpart: each buys panel recall
(+1 tp any, +3 tp ≥2) and one register ACTIVE at the cost of one
panel fp and one register INACTIVE. Best single w35 gate is fair
value (P .971 / R .791, A 41, I 8); designated w35 remains the
deepest INACTIVE cut among singles (I 4) at the steepest ACTIVE cost
(A 33). The frontier is reported as points, not a pick: the pick
between w20-≥2 (fp 0, I 6) and w35-≥2 (tp +3, I 7) is a Tier-2
adoption decision for the coordinator on the programme's error
prices, and the per-doc sets deposit both memberships.

## Headline pricing on the enlarged basis

| combination | docs | panel P / R | reg A | reg I | reg E |
|---|---|---|---|---|---|
| C (carrier union) | 297 | .895 / .895 | 45/47 | 14/91 | 3/3 |
| C ∪ IRLC tail (pass 3b) | 311 | .876 / .907 | **47/47** | 15/91 | 3/3 |
| C & any-anchor w20 | 254 | .973 / .849 | 42/47 | 9/91 | 3/3 |
| C & ≥2 anchors w20 | 220 | 1.000 / .779 | 39/47 | 6/91 | 3/3 |
| C & ≥2 anchors w35 | 231 | .986 / .814 | 40/47 | 7/91 | 3/3 |
| HEAD (C ∪ F ∪ N) | 310 | .885 / .895 | 45/47 | 16/91 | 3/3 |

Missed vs false present-use, kept separate as commissioned: the
missed side is the 2 IRLC specimens (now captured by the tail) plus
the gates' named ACTIVE losses (any-anchor w20: 18230 FY2002, 1286043
FY2017, 1628280 FY2018; ≥2 w20 adds 99780 FY2020, 720005 FY2017,
950116 FY2004; ≥2 w35 loses the same set minus 720005). The false
side is the 14 carrier-fired INACTIVE, of which the gates leave 6–10
standing depending on the point — dense, current-language filings
whose separation no tree pass priced here has earned.

## What this pass could not price

- The pre-2001 era on the tree (no panel-joined population; the
  era's bodies are the pre-2001 store, a separate population whose
  pricing belongs with lane 07's prose-era sample).
- The AOCI residue as a tree elimination (the signature proxy does
  not isolate it; the carrier + residue + no-anchor set has no
  register member to price against).
- Heinz on the tree (its body is not in this fixture population;
  the R-B1 price above is register-side, over adjudicated rows).
- EX-13 document-set effects (primaries only, as passes 1–2).
- NEAR occurrence counts (doc-level only, as before).
