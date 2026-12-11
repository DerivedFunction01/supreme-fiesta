# Step-4 equivalence gate — compiled-side run against the step-2 store

Lane 14, 2026-12-05. Specimens: pricing/hitcache-equivalence-specimens-20261204.json
(29, filed at 7d280f013). Store: hitcache.duckdb from run
derivative-hitcache-load-step2-20261205T211327Z, snapshot 91a826d83fc79d1e,
evaluated with the finalized compiler (finalized branch tip ecf015376,
families/hitcache.py) against a copy of the loaded store. Machine form:
the companion JSON.

## Findings first

- **The gate cannot pass on this store, and the blocker is the load's
  population, not the compiler.** The step-2 load banked the battery
  population (489 leaves, 65 loaded, 3,649,360 documents). The specimen
  families — the entryverb leaves (ev_anchor_*, ev_pair_*), the s01
  CR-pass regex leaves (cds_phrase, cds_acronym, credit_protection,
  credit_default_bare, protection_role) and eq_warr_liab(s)_v22 — are
  absent from that population entire: zero of the specimens' leaves
  stand registered in the store. Every leaf-dependent outcome is
  therefore the compiler's named cache miss, and no exact-set specimen
  can be verdicted. The unblocking act is a step-2-class load over the
  Item 2 and s01 populations; the gate re-runs against that load when
  it lands.
- **Verdicts: PASS 5, DIVERGES 5, CANNOT RUN 18, UNFILLED 1.**
- **What the run proves against the populated store:** the
  registration-independent refusals fire exactly as pinned —
  EQ-15 (ParseError on the chained NEAR form), EQ-16 and EQ-17
  (NearRefusedError on the stated-efts path, EQ-17 again proving the
  refusal precedes the miss computation) — and the two single-leaf
  miss forms name exactly their pinned leaf: EQ-22
  (cr.near_credit_swap, a counts-only leaf standing unregistered by
  the load's own design) and EQ-24 (cds_phrase under an efts source
  argument: a named miss, no provenance error — registration-based
  provenance behaving as pinned).
- **The five divergences carry one named cause, and it is not a
  compiler defect.** EQ-18, EQ-19 and EQ-21 expect registration-based
  refusals (MIX NEAR refusal, ProvenanceError, AmbiguityError); those
  checks read the leaves' registrations, and on a store where the
  leaves are registered under no source there is nothing for them to
  fire on — the outcomes are named misses instead. EQ-23 and EQ-23b
  expect the miss to name cr.near_credit_swap alone; the compiled
  miss names ev_anchor_past as well, because that leaf is likewise
  unloaded. Each specimen's pinned behaviour stands proven on the
  in-memory form at specimen filing (EQ-23b on the cured form at
  bc27c3ff); the divergences measure the population gap, and each is
  recorded DIVERGES with that cause rather than passed or smoothed.
- **The NOT specimens (EQ-06, EQ-07, EQ-10, EQ-11) name the universe
  leg as their first blocker.** The snapshot universe (the NOT
  domain) stands unloaded at step 2 by the load record's own
  statement, with the successor leg commissioned at lane 02; the leaf
  leg is also unloaded on this store. No NOT verdict issues until
  both legs land.
- **EQ-13 is UNFILLED.** Its boundary cell needs a populated adjacent
  gap pair (w*, w*+1) over the cds leaves in the held corpus; neither
  cds leaf is populated in this store, so no such pair exists to fill
  it. It is reported unfilled, not passed.
- **Item 1 augment pricing is not served by this store.** Coverage is
  0 of the 127 fire leaves (133 listed in the s01 population): every
  one stands outside the load population, so every compiled read
  names its leaf a miss. The augment forms name their misses entire
  until the Item 1 population is loaded; no augment price in this
  account rests on the cache.
- **Supplementary mechanical probes (not specimen passes),** run over
  a leaf this store does carry (gen.derivative, 94,956 documents):
  filter push-down executes and restricts — form_doc 10-K returns
  85,128 documents, a true subset of the unfiltered set; the 10-Q
  2012-Q1 date cell and the htm file-type restriction return empty on
  this banked population, which are population facts about the banked
  sets, stated as such. project_keys drop accounting is exact on the
  probe: 85,078 dropped equals the set size less the mapped documents,
  the returned key set deduplicated by key value.

## Per-specimen outcomes

PASS: EQ-15 (ParseError), EQ-16 (NearRefusedError), EQ-17
(NearRefusedError, refusal before miss), EQ-22 (miss naming
cr.near_credit_swap), EQ-24 (miss naming cds_phrase, source efts).

DIVERGES, cause population absence in every case: EQ-18 (expected
NearRefusedError; got miss naming ev_anchor_past and cds_phrase,
source mix), EQ-19 (expected ProvenanceError; got miss naming both
leaves), EQ-21 (expected AmbiguityError; got miss naming both
leaves), EQ-23 (miss names ev_anchor_past additionally), EQ-23b
(same, source mix as pinned).

CANNOT RUN (compiled outcome a named miss; the specimen's leaves are
not in the store): EQ-01, EQ-02, EQ-03, EQ-04, EQ-05, EQ-08, EQ-09,
EQ-12, EQ-14, EQ-20, EQ-25, EQ-26, EQ-27, EQ-28, and the NOT
specimens EQ-06, EQ-07, EQ-10, EQ-11 (universe leg named as first
blocker on those four).

UNFILLED: EQ-13 (no populated adjacent gap pair in this store).

## Basis and limits

Compiled side only: the reference (live) side of each exact-set
specimen is lane 02's commissioned fire/scan, and no set-equality
verdict could issue in any case on a store missing the leaves. The
store copy was evaluated read-only in effect (a scratch copy of
hitcache.duckdb); the load artifact itself was not mutated. The
compiler modules were taken from the finalized branch of record, the
same code the load's payload manifest seals.
