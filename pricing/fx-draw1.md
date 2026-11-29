# FX draw 1 — fired against the served form (lane 05, waiting-tree fill 2)

Findings first.

**The composed FX draws fire against the served form now; the bulk
return is not their gate.** Lane 02's venue-resident hit sets (the
spec1 specifics fire, latest run 20261129T160546Z, and the c01l
gen.derivative fire) carry every stratum's pool many times over, and
the unselected stratum draws from the extracts catalog by the
standing query route. The draw stands at **664 specimens, all
UNSEEN**: per era (FAS 133 / FAS 161 / offsetting / ASU 2017-12)
100 feature-selected + 33 feature-negative + 33 unselected.
`pricing/fx-draw1.csv` (sha256 `28ba407e…311559`) is the deposit of
record for lane 13's unseen ledger.

**Pools priced (accessions, exclusions applied — register/counts/
draw-queue keys, the unseen ledger, seen-pass1's 128 filings;
register-side at ±1 filing year):**

| era | selected pool (fx.cur_*) | drawn | negative pool (gen.derivative, no fx.cur_*) | drawn | unselected pool (catalog 10-K) | drawn |
|---|---|---|---|---|---|---|
| FAS 133 (2001–2008) | 17,279 | 100 | 33,287 | 33 | 14,449 | 33 |
| FAS 161 (2009–2012) | 11,632 | 100 | 19,201 | 33 | 10,670 | 33 |
| offsetting (2013–2018) | 14,876 | 100 | 24,353 | 33 | 19,621 | 33 |
| ASU 2017-12 (2019–2026) | 15,887 | 100 | 29,948 | 33 | 33,657 | 33 |

Selected sizing runs at the idle-upsize form (100) because this
lane's primary work is the wait itself; paired strata at 33 (the
boil pairing ratio). No pool is capped. Sampling is deterministic
(sha256 of accession, ascending) in all three strata. The catalog
pools state their covered population: snapshot `4fb77297c5ead34b`
filing_targets, 80,617 distinct 10-K/10-K/A accessions 2001–2026
after exclusions (the snapshot's CIK coverage bounds the source, as
the draw specification requires stated).

**Two named deviations from the composed form, both priced by this
pass:**

1. **The NEAR conjunction is a read-stage feature, not a draw-stage
   filter.** Hit rows carry leaf/form/cell/accession/CIK only — no
   text — so the specifics NEAR(hedg/deriv) conjunction cannot be
   computed store-side. The draw selects at the hit-set level, per
   the draw specification's FX paragraph (a specimen enters from a
   currency list's hit set); the conjunction is recorded at read
   time as the specimen's feature reading, and the pairing below is
   what prices the specifics' lift in the meantime. Pass 1 priced
   the conjunction itself on held bodies (CUR ∧ hedg/deriv NEAR20:
   P .844 post-2001), so the feature is priced; what this draw
   cannot do is pre-filter by it.
2. **The feature-negative stratum rides the gen.derivative pool.**
   The first composition (run `deriv-fx-draw1-20261129T165114Z`)
   priced the generic-fx negative pool at **zero in every era**:
   the local c-shards are single-leaf fires (c01l carries
   gen.derivative only), only 8 odd shards are held on this host,
   and the generic fx leaf shards are not among them. The negative
   stratum therefore draws from the broadest derivative pool the
   served form holds — gen.derivative hit accessions with no
   fx.cur_* hit — and the pairing prices the specifics' lift over
   generic derivative mass rather than over generic-fx mass. When
   lane 02's generic-fx shards land in the store, a paired pass
   against generic-fx negatives is the named follow-on; until then
   this stratum's readings carry the substitution on their face.

**Deposit form (for lane 13's ledger):** columns map directly —
cik, filing_year (the hit's filing year; readers pin the true
fiscal year at capture), class_focus fx, sample_category
`fx-spec-draw1:<stratum>`, source_leaf (the fx.cur_* leaf of record
for selected; gen.derivative for negative; blank for unselected),
era as the year band, status UNSEEN, draw_form per stratum
(`100 (idle-upsize)` / `paired-33`). Neighbour check for the fx
strata: currency-specific hit vs generic derivative mass, read for
class context under R-B12. Bodies are lane 02 capture work (the
round-2 form in lane 13's assignments); reads follow in draw order
on landing, blind to stratum.

## Runs of record

- `deriv-fx-draw1b-20261129T165355Z` (local-main, caller
  derivative-user:lane-05, exit 0): selected + negative strata;
  `fx-draw1b.csv` 63,000 B, sha256 `cbc12ba4…5b16e6`, read back by
  chunked readback and hash-verified (landed as
  `pricing/fx-draw1b.csv`). Superseded composition:
  `deriv-fx-draw1-20261129T165114Z` (negative pool priced at zero —
  the defect this pass corrected, above).
- Unselected: extracts-catalog query by the standing sched-exec
  route (caller derivative-user, edgar venv python/DuckDB),
  script `scratch/fx_unselected_query.py`, 132 rows.
- Probes: `deriv-fx-hitprobe-20261129T164829Z` (served-form
  location), `deriv-fx-hitpeek` (hit-row shape: no text),
  `deriv-fx-leafpeek` (single-leaf shard finding).

## Waiting-tree fill 3 — pass-2 prep priced from pass 1's landed data

The carrier's 22 post-2001 INACTIVE fires (pass 2's separation
baseline) profile uniformly: all 22 fire gen_forward, gen_futures
and the filing-level JOIN; 21 fire ctx_currency and ex_rate; the
≥2-anchor w35 tier fires **0 of the 22** and any-anchor w20 fires 1
(37808 FY2019) — the tier separation the coordinator's Tier-2 pick
turns on is already priced on both sides. The remaining pass-2 work
is the decision stage's per-filing separation of these 22 (and the
6 pre-2001 fires), which is reader/stage work on held bodies, not a
tree question.
