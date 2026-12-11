# EQ phrase trace — lane 11, 2026-12-05

Findings first; detail below. This trace is input to lane 14's
part 2 pricing. Nothing enters the battery from the trace alone.

## Headline findings

1. **The confusion is issuer-side, not anchor-side.** In the
   INACTIVE heavy-firing specimens, the full chain — instrument
   phrase, derivative anchor, treatment — completes in the prose.
   A filer's own warrants recharacterized to derivative
   liabilities and remeasured at fair value through earnings
   (CIK 1367083 FY2012) carry every link the chain form asks
   for; the register holds the cell INACTIVE because the
   position is the filer's own issued instrument (the
   eq.issuer carve-out), not a held equity-derivative position.
   The link that separates the classes — holder vs issuer
   direction — is not carried by any phrase, anchor, or
   treatment term. Chain completion alone will not price eq;
   lane 14's anchored forms need the issuer fence as a
   separate leg, or they will re-import this confusion at
   chain scale.
2. **The rated battery's eq verb forms are mostly dead.** 13
   of the 30 rated-224 eq leaves fire zero times on the entire
   gold frame (7,992 decided eq cells, EFTS unit) — every
   hold / holds / purchase / enters / use variant of equity
   swaps, options, warrants, and derivatives. The rated firing
   mass sits in the alias leaves ("the warrants" 29 ACTIVE /
   22 INACTIVE, "the swaps" 25/16), the non-use forms
   (none/not outstanding, may use), and menu.chain_eq_anchor
   (53 ACTIVE / 67 INACTIVE — fires more on INACTIVE than
   ACTIVE). The cleanest rated leaf is bch.l1_eq_notional
   (13 ACTIVE / 1 INACTIVE).
3. **On held bodies, the exact instrument phrases separate;
   the generic operands do not.** "equity swaps" fires on 30
   ACTIVE bodies and 0 INACTIVE, every ACTIVE firing
   anchor-near; "total return swaps" 35 ACTIVE / 9 INACTIVE
   (the 9 are glossary and credit-derivative contexts — see
   specimen CIK 1628280); "equity contracts" 21/1. Against
   that, eq.stock_options fires on 202 of 242 ACTIVE bodies
   and 1,184 of 1,460 INACTIVE bodies, and only 54 of its 202
   ACTIVE firings are anchor-near: share-based compensation
   prose is anchor-free even in ACTIVE cells, so comp language
   is not the position's carrier on either side.
4. **Real chains are wider than the mined form.** Observed
   chain spans (phrase to treatment, nearest-anchor rule) run
   at medians of roughly 70–140 tokens for the mass contexts;
   1,986 of 2,167 distinct chain contexts have a median span
   above 40 tokens. A NEAR/40 + NEAR/40 form reads only the
   left tail of the distribution. Hop stats per context are
   in the inventory JSON; lane 14 should price width from the
   observed distributions, not from the 40-token form.
5. **Citation anchors attest, and they attest as weak
   positives.** 19 of 21 citation candidates are attested in
   ACTIVE contexts in held bodies; EITF 07-5 is INACTIVE-only
   (1 body); IFRS 9 is unattested. Bare "815-40" language
   (ASC 815-40 candidate) appears in 25 ACTIVE and 23 INACTIVE
   bodies — present on both sides, consistent with the
   relayed v3.2 price (P .412) rather than with a negative
   mark. Every lexicon entry carries a sign expectation with
   its basis in the inventory JSON; no anchor or treatment
   term earns an expected-negative mark on rate-based trace
   attestation.

## Basis

- Gold frame: register/knowns.csv, deduped by accession
  (last row wins): 7,992 decided eq cells — 976 ACTIVE_YE,
  6,843 INACTIVE, 173 EXITED_YE.
- Census A unit: EFTS (adsh, leaf) hit pairs from the a7
  slim run joined to the gold frame — the full frame, rated
  leaves only.
- Census B unit: leaf expressions evaluated on held bodies.
  Held bodies: 1,728 gold eq cells with text reachable
  locally (store/post2001 fixture and processed stores,
  scratch/regbodies.sqlite, store/filings files) — 242
  ACTIVE_YE, 1,460 INACTIVE, 26 EXITED_YE. Era × state body
  counts: pre2001 41/436/3, fas133 116/396/9, fas161
  28/243/1, offsetting 17/163/6, asu 40/222/7
  (ACTIVE/INACTIVE/EXITED). Token space is the program's
  normalized space (years and non-zero amounts normalized),
  shared with lanes 03 and 14; the citation census runs on
  raw text because numerals normalize away.
- Anchor-near window: 40 intervening tokens. Chain form:
  phrase → anchor → treatment, collinear in text order under
  a nearest-anchor / nearest-treatment rule, hop gaps capped
  at 160 tokens per hop in observation (wider chains are
  recorded as absent at that cap — the span distributions
  are therefore right-censored at ~320 tokens).

## Census headline

Union battery: 108 leaves (30 rated-224 eq-relevant + 78
standing register eq leaves). Full per-leaf table:
pricing/eq-phrase-trace-census-lane11-2026-12-05.csv and
the inventory JSON's census_summary.

Standing-register mass on held bodies is compensation and
valuation vocabulary: eq.stock_options 202 A / 1,184 I,
eq.nt_stock_appreciation 113/603, eq.option_pricing_model
98/438, eq.gq_index_bare_near 95/398. The separation-bearing
standing leaves are the near-forms and price-risk forms:
eq.near_equity_forward 77/76, eq.equity_price_risk 69/48,
eq.near_equity_swap 53/40, eq.nt_equity_forward 60/51 —
real but modest separation, all far from the owner's bar on
their own.

## Specimen reads

Selection: FP face = the 8 INACTIVE held bodies firing the
most battery leaves (14–17 leaves each). FN face = ACTIVE_YE
held bodies firing at most 1 leaf — only 13 of 242 ACTIVE
bodies qualify; 5 read (era spread).

FP face — what fires, and which link is missing:

- CIK 1367083 FY2012 (16 leaves): own issued warrants with
  anti-dilution resets, recharacterized from equity to
  derivative liabilities, adjusted to fair value each period.
  Chain complete in prose; the missing link is direction
  (issuer, not holder).
- CIK 1029744 FY2017 (16): bifurcated conversion feature in
  the filer's own warrant debt, carried as a derivative
  liability, remeasured through earnings. Same diagnosis:
  chain complete, issuer-side.
- CIK 1392972 FY2021 (16): own convertible-note hedge pair
  (purchased note hedges, sold warrants), both
  equity-classified in APIC and terminated before FY2021.
  Chain vocabulary present; position is own-share and dead.
- CIK 1628280 FY2020 (17): the total-return-swap firing is
  glossary definition text; the filer's actual synthetic
  total return swaps sit in its credit derivatives
  disclosure (CMBX index). Phrase present, wrong class —
  a pairing failure, not an anchor failure.
- CIK 898174 FY2008 (16): embedded derivatives inside the
  filer's own issued annuity contracts (insurance
  liabilities). Chain present against an issued-liability
  host.
- CIK 26780 FY2017 (15) and CIK 313143 FY2022 (14):
  compensation-plan prose (options, SARs, RSUs under an
  omnibus incentive plan) plus own-share transactions
  (ASRs, capped calls). Instrument phrases present, anchor
  largely absent — the one FP subgroup where the anchor link
  is genuinely missing.
- CIK 911421 FY2007 (15): equity-method investment and
  short sales of equity securities; no derivative contract
  stated. Phrase-level firing on non-derivative equity
  exposure.

FN face — what carries derivative use when the battery
barely fires:

- CIK 70858 FY2002 (1 leaf) and CIK 72971 FY2008 (1):
  dealer books stated in tabular notional-by-class form —
  "Equity contracts — Swaps 16,830; Futures and forwards
  48,470; Written options 19,794; Purchased options 23,756"
  ($ millions). The carrying shape is the table row, not a
  verb phrase; the battery's forms do not read tables.
- CIK 1259429 FY2011 (1): held warrants carried in a
  schedule of investments (warrants received with loans to
  portfolio companies, at cost and fair value). Position
  stated as a holdings listing.
- CIK 811100 FY1997 (0) and CIK 16732 FY2000 (0): pre-2001
  prose forms — "Stock indices purchase commitments" in an
  open-contract notional table; total return swaps described
  as contracts outstanding hedging compensation liabilities,
  with no battery phrasing at all.

## Reconciliation against lane 03 part 0

Lane 03 basis: 15 pooled candidates, NEAR/40 + NEAR/40,
978 held bodies on the bakeoff frame. This trace's basis:
1,728 held bodies on the deduped gold frame. Verdict rule:
confirmed when trace ACTIVE docs ≥ 3 and trace INACTIVE ≤
trace ACTIVE.

- **Confirmed: 10 of 15.** All five warrants chains confirm
  (head warrants | derivatives | fair value: mined 31/0,
  trace 38 ACTIVE / 13 INACTIVE, span median 91 tokens) and
  five of the convertible chains confirm. Confirmation is
  leakier here than in the mined set: the wider body basis
  admits issuer-side INACTIVE bodies the fixture basis held
  fewer of.
- **Not confirmed at trace floors: 5 of 15 — all
  convertible chains.** convertible | derivative | fair
  value: mined 27/9, trace 48/57. convertible | embedded |
  fair value: mined 28/4, trace 36/37. convertible notes |
  derivative | fair value: 21/23. convertible | derivative |
  earnings: 14/20. convertible debt | derivative | fair
  value: 15/21. On this basis the convertible chain
  completes as often in INACTIVE (own-issued) cells as in
  ACTIVE cells — the specimen diagnosis at chain scale.
- **Trace-only chains: 41** at floors ACTIVE ≥ 5 and
  INACTIVE ≤ max(1, ACTIVE/10), listed in the inventory
  JSON. Heads: equity swaps | swaps | fair value (20/0,
  span median 67), warrants | futures | fair value (17/1,
  60), index futures | futures | fair value (15/0, 108),
  contract | bifurcation | fair value (12/0, 43). Chains
  closing on treatments other than "fair value" that the
  mining did not surface: closings on "changes in fair
  value" (equity | swaps, 10/1, span median 130; equity |
  derivatives, 8/0, 165) and on "classified as liabilities"
  (warrants | derivative, 6/0, 100.5), plus warrants |
  derivatives | earnings (9/0, 41).
- **Discrepancy in lane 03's account:** its text states
  every pooled chain closes on "fair value"; pooled
  candidate #14 in its JSON closes on "earnings"
  (convertible | derivative | earnings, mined 6/2). The
  trace finds earnings closings broadly (the warrants
  earnings chain above at 9/0 among them).
- **Standing limits, carried on the face:** (i) lane 03's
  single 40-token window misses wider and
  boundary-straddling chains — this trace's hop
  distributions (inventory JSON, per context) are the
  corrective; median spans for the confirmed head chains
  run 79–148 tokens. (ii) Lane 03's pre2001 zero is a
  mining-floors artifact on 14 held ACTIVE bodies, not an
  absence finding. This trace holds 41 pre2001 ACTIVE
  bodies (of 479 pre2001 gold cells) and its pre2001 FN
  specimens show real positions in era prose the battery
  does not phrase — pre2001 is under-phrased, not
  chain-free. Era claims in this trace rest on the body
  counts in the Basis section.

## Citation anchor candidates

Census on raw text over the same 1,728 held bodies; era
floors applied per candidate (a form is not credited to an
era that predates it; pre-era occurrences are listed in
the JSON, not credited). Full per-candidate detail —
standard, era forms, docs by era × state, attested
contexts, sign mark — is in the inventory JSON's
citation_anchor_candidates.

- Attested in ACTIVE contexts (19): ASC 815-40 (25 A / 23 I
  bodies), EITF 00-19 (3/10), 815-40 indexation language
  (5/2), ASC 815-15 (6/6), ASC 480 (13/22), SFAS 150
  (58/103), ASC 470-20 (31/64), ASU 2020-06 (16/68),
  ASU 2017-11 / down round (7/9), ASU 2021-04 /
  freestanding written calls (14/46), "freestanding"
  (54/68), ASC 718 (44/215), SFAS 123/123(R) (114/587),
  ASC 260 (81/396), ASC 820 (93/559), SFAS 157 (35/137),
  IAS 32 (4/4), IFRS 2 (1/0), "equity classification"
  (14/20).
- Attested INACTIVE-only (1): EITF 07-5 — a single INACTIVE
  body; reported as attested INACTIVE-only, sign
  unattested.
- Unattested in held bodies (1): IFRS 9 — no occurrence in
  any held body; reported unattested, not dropped.
- Reading: the citation forms are common on both sides
  (they are the accounting-policy vocabulary of the whole
  own-equity complex), so their pricing value at lane 14 is
  as chain members and weak positives — the sign marks say
  exactly that. The two relayed v3.2 prices (bare 815-40
  P .412; "ASC 718" AND warrant P .309, on 1,304 10-Ks) are
  the basis for those two marks; all other marks rest on
  this trace's rate-based attestation. The cp NPNS sign
  test is lane 14's, not this trace's; the NPNS prices
  relayed with the note (.8250 / .8462, strongly positive,
  NOT-fences harmful) are recorded here as the note's
  context only.

## Deliverables

- pricing/eq-anchor-inventory-lane11-2026-12-05.json —
  basis and census summary; anchor lexicon (term, class
  origin, sign expectation + basis, attested contexts);
  citation anchor candidates (21); instrument-phrase
  inventory (88 phrases: leaf ids, anchor set, 40-token
  window, ACTIVE/INACTIVE anchor-near and anchor-free
  counts, chain contexts with per-hop gap stats);
  lane 03 reconciliation (15) and trace-only chains (41).
- pricing/eq-phrase-trace-census-lane11-2026-12-05.csv —
  the 108-leaf census (EFTS unit for rated leaves, body
  unit for all).
- Working scripts and intermediate outputs:
  scratch/eq-trace/ (eq_trace_build.py, eq_trace_build2.py,
  eq_trace_reduce.py, eq_trace_citations.py,
  eq_trace_specimens.py, eq_trace_assemble.py;
  per_body_full.jsonl and derived JSONs). The first body
  pass was killed by a runtime restart at body ~1,400; the
  delivered numbers come from the resumable rerun, which
  completed all 1,728 bodies with zero read failures.
