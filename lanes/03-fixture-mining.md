# Lane 03-fixture-mining — Fixture mining

Goal: N-gram, co-occurrence and section-vocabulary evidence from held fixtures; probe vocabulary and NEAR widths.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## State (2026-11-28)

Full-store mining COMPLETE: three venue runs of record on local-main (anchors/n-grams/templates/generator/old; verbs by tense/aspect; glue/context assignment), 1,000 docs each, 0 failures. Report: `mining/full-1000.md`. Deliverable for lane 02: `mining/query-shapes.md` (per-class leaves, mined NEAR widths, per-shape source: mined / tag-template / generator / old / verb / glue). Data: `mining/full-1000.json`, `mining/verbs-1000.json`, `mining/glue-1000.json`; scripts `mining/mine_full.py`, `mine_verbs.py`, `mine_glue.py`.

Owed / unmined: EX-13 bodies beyond the 2 held exhibits (mined as a consistency check in the pass-1 report — scale waits on lane 02 capture); sentence-scale shapes (local-read stage, not EFTS).

## State (2026-11-29, pass-1 pre-2001)

Pre-2001 mining COMPLETE: venue run of record on hp-envy (shape local-hp; two MSI dispatches failed at upload on a down forwarder and the job spilled per the route order) `derivative-mining-pre2001-20261129-20261129T122440Z`, 487 docs, 0 failures, 26.4M tokens, store sha256 `306e5868…` verified venue-side. Report: `mining/pre2001-pass1.md`; data `mining/pre2001-pass1.json`, `mining/verbs-pre2001.json`, `mining/glue-pre2001.json`; script `mining/mine_pre2001.py`. Headlines: designated anchor collapses pre-133 (1.5% within 20 vs 12% post-2001) while NEAR 20 stands for notional/fair value; 126/182 leaves fire in the era, the 56 silent leaves grouped and named; era vocabulary earned (`forward contracts`, `derivative transactions`, `interest rate and currency swaps`, ISDA/master-netting as documentation context); ≥20 density discharged for the era on its own distribution; promotion candidates deposited for lane 13 (§9 of the report). Gaps named: CR/EQ pre-133 unpriced beyond the 71-filing adjudicated subset; FY1996–97 thinner than the pooled era; 8 chain-head bodies still wrong-year pending lane 02's staged captures (re-run of this pass is owed when they land).

## Extraction programme — bake-off form (commissioned 2026-11-29)

The extraction method below is executed as a **bake-off on identical bases and identical pricing**, KMeans as its first instrument, not its only one. **Lane call, recorded per the commission's either/or: merged** — one programme, one pricing harness, instruments sequenced as passes (KMeans = pass 1; gold legs — necessity ranking, combination discovery, PMI windows — = pass 2; venue-resident legs — NMF, HDBSCAN, embeddings, PU draw ordering, isolation-forest tail — = pass 3). Plan of record: `mining/extraction-bakeoff-plan.md` (shared bases, shared price with the survival cut stated, per-method reporting line: emitted / surviving / wall / cost per surviving candidate). Named dependency inherited from pass 1: post-2001 bodies and the EFTS hit sets are venue-resident (EQ copy on local-main, transport down at plan time; hit shards on both local venues, bulk return to `store/efts/` an open coordinator/venue item) — passes execute where the data sits and state their actual coverage.

## Standing next method (owner direction, 2026-11-29, SPEC §7)

**ML / n-gram feature extraction is this lane's planned successor method, gated per cell.** The manual mining passes (leaf firing distributions per class × era) are the hand form of it. When a class × era cell reaches its counted floor on lane 13's register census (§4 floor first, the 30/100 form as cells populate), that cell's gold supports an extraction pass: discriminative n-grams/features derived from the gold spans, emitted as **candidate leaves for the class lanes to price** — never adopted from the extraction alone, and no extracted feature enters a priced set unpriced. ML here produces vocabulary and features, not decisions (the decision stage's rules are untouched); the programme may keep the model or compile the extracted features into control flow and loops. A cell below its floor contributes specimens, not features. At the 2026-11-29 census exactly two cells stand at floor — **pre-2001 fx and pre-2001 cp** — so those are the only cells where an extraction pass is currently gated open. Queue order: the pre-2001 re-run on lane 02's chain-head captures stays ahead of any extraction pass in this lane.

## Owner direction (2026-11-29, SPEC §7, commit 36b6e78)

"Detectors spot; nothing chains" entered in SPEC §7 and read in its entered form. Lane-03 form: mining prices are cited **per class × era** — the pass-1 JSON's per-class, per-fiscal-year splits (`leaf_fy`, `cand_fy`, per-class panel agreement/recall, per-class adjudicated splits) are the citable prices. Pooled figures in this lane's reports (the era-pooled 126/182 leaf-fire count, the ≥20 subject-density distribution, token shares) are descriptive context about the corpus, never a discharge of any class claim, and no downstream pass refines them into class verdicts. A mined form that cannot target its risk class has not done its job however well it prices pooled.

## Reconciliation (2026-11-29, commit 946e482)

Lane reconciles in full; state sections current through the pre-2001 pass and the ISDA cross-price. Two SPEC §7 rules entered by the reconciliation bind this lane's next work, in their lane-03 form:

- **Thin cells**: the register census (RECONCILIATION.md §2) puts only pre-2001 fx (30) and cp (43) ACTIVE_YE cells at the §4 floor of 30. Every other era price from this lane's mining — the pre-2001 panel-agreement figures on the 71-filing adjudicated subset included, and every non-pre-2001 era price — stands as a **specimen reading** where its cell is sub-floor, and is named as such when a class lane cites it; no calibration (thresholds, bars, frontier or exhaustion claims) rests on a sub-floor cell.
- **Conflicts**: a mining result that contradicts a register reading (counts or vocabulary against a deposited verdict) is a specimen order under the §7 conflict rule — named (accession, class, both readings, source) to lane 13's conflict queue, never resolved inside a mining report.

Named next step stands: the re-run of the pre-2001 pass over the corrected store when lane 02's chain-head captures land. Per the reconciliation's lane-02 verdict those captures sit in lane 02's live owed set (fold-in of the owed document set into its goal file still pending lane-side), so the re-run is not yet fireable; it fires in the same movement the captures land.

## Priced input (2026-11-29, coordinator routing)

Classifier side priced ISDA-mention as a table-geometry question (fire `edgar-dtag-riskprice-20261129T080227Z`, exit 0 — run record verified lane-side): `isda master agreement` and bare `isda` read 0/0/0/0 across content/substance/member/NONE-control universes; the string occurs in no table window anywhere, including the 24,068-row control side. Verdict on that side: named zero, no context class built. Lane 03 treatment unchanged and now cross-priced: the ISDA/master-agreement family is documentation-context vocabulary for the prose/hit side (acct-cik mining) only, with no table-side carrier to price — consistent with the pass-1 counts (`isda` 13 docs / 11 panel-user, `master netting agreement` 21 / 19, `netting agreement` 26 / 23; context, never evidence). Noted in `mining/pre2001-pass1.md` §9 beside the context family.
