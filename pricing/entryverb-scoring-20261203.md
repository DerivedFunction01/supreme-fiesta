# Entryverb scoring — shard B priced fragment (lane 14, 2026-12-03)

Register scored: `pricing/family-entryverb-queue.json` (lane 11
phrase-decomposition family 1, entry-verb construction; 16
variants). This fragment prices the **shard B partition only** —
the 8 leaves standing in the landed re-drive's counts. Data
companion: `pricing/entryverb-scoring-20261203.json`.

**Delivery as it stands:** shard B re-drive
(`derivative-efts-counts-entryverb-b-rd2-20261203T195521Z`,
azure, COMPLETE + collected) banks counts for 8 leaves and
accession-level hit sets for the same 8: 126 hit rows total,
every one of them on a single leaf (`ev_fence_force`). Two of
the 8 leaves carry a leaf-level `query_error` (HTTP 500) in
counts — their recorded zero totals are **not zeros** and the
leaves are not priced (error-gap below). Shard A
(`entryverb-a-rd2`, still walking) carries the family's other
8 leaves — the exact legs, the anchors, the pairwise legs and
`ev_slot_ir` — and is this fragment's main gap, listed leaf by
leaf below. The family's operative chains (anchor ∧ slot;
anchor ∧ ¬fence) compose across the shards and price when
shard A lands; within shard B alone no chain prices — the one
leaf with a hit set intersected with any other shard-B leaf is
empty by construction (successive-intersection sizes: fence
leaf 125 accessions; every composed second link 0).

**Specimen frame:** register current heads, decided states
only (ACTIVE_YE / EXITED_YE / INACTIVE), accession filing-year
2001–2025 — the menu chain frame. **Join: accession-exact,
with dash normalization on both sides** (hit adsh and register
accession alike stripped of dashes). **Dedupe:** hit rows
deduped on (leaf, accession) before any intersection — 126
rows, **1 duplicate removed**, 125 distinct (leaf, accession)
pairs. Frame per class: ir 4,830 (usage 1,334; EXITED 127),
fx 4,829 (1,117; 103), cp 4,830 (581; 35), eq 4,833 (751; 92),
cr 4,833 (300; 17). Nine accessions registered under two keys
with divergent states (ir 3, fx 4, cp 2) cannot take an
accession-exact join and are dropped from the frame, as in
the beacon fragment. Lane 11's evidence-basis prices stand on
their own basis and are not restated as verdicts here; where a
body price contradicts one, the body number is what is
reported.

## Verdicts

- **`ev_fence_force` ("entered into force", NOT fence) —
  REJECT as a NOT leg on the body basis.** The fence's owed
  body price: 126 hit rows over 75 cells (counts total 126,
  exact), 125 distinct accessions. Only 4 of the 125 stand on
  the gold frame — and **3 of those 4 are usage-bearing**
  (ACTIVE_YE in at least one class: ir 1, cp 1, eq 1; the
  per-class splits are 1/0/3 ir, 0/0/4 fx, 1/0/3 cp, 1/0/3 eq,
  0/0/4 cr, ACTIVE/EXITED/INACTIVE); the fourth is INACTIVE in
  all five classes. A NOT leg is priced by what it would cut:
  where "entered into force" lands on a gold filing, it lands
  on a filer with a real position three times out of four —
  document-level co-occurrence in the same filing is the
  join's own fact, so the fence in chain form would cut usage
  specimens, not non-usage prose. The on-frame n is thin (4)
  and is stated as such; the direction is uniform, and no
  on-frame mass supports the fence's purpose beyond the single
  all-INACTIVE specimen. Its evidence-basis price was 0/0/0 —
  adjudicators never quote the phrase — and the body price
  that replaces it is adverse, not neutral.
- **`ev_slot_cr` (entered NEAR(6) "credit default swap" /
  "credit derivative") — REJECT: zero body yield.** 75 cells
  fired (10-K / 10-Q / EX-13 × 2001–2025), counts total 0 in
  every cell, no query error, no hit rows. Recall against the
  frame's cr usage is 0/300. The evidence-basis price (ACT
  total 36, cr 31 — near-pure) does not reproduce on bodies at
  all: the fired form returns no documents. What is rejected
  is the hit-set realization as fired; the construction's
  evidence-basis purity is lane 11's to re-form if the family
  wants a body form of it.
- **`ev_slot_eq` (entered NEAR(6) warrant / "total return
  swap") — REJECT: zero body yield.** 75 cells, counts total
  0 in every cell, no query error. Recall against eq usage
  0/751. The family account calls the eq slot weak by
  construction (eq instruments are issued, not entered into);
  the body number is stronger than weak — it is zero.
- **`ev_fence_merger` ("entered into" NEAR(10) "merger
  agreement", NOT fence) — REJECT, inert on bodies.** The owed
  body price is zero occurrences: 75 cells, counts total 0, no
  hit rows. The evidence-basis price (2/2/6, EXITED-heavy) does
  not reproduce — the construction does not occur near the
  anchor on bodies in the fired frame, so the fence has no
  body function to adopt.
- **`ev_fence_credit_facility` ("entered into" NEAR(10)
  "credit agreement", NOT fence) — REJECT, inert on bodies.**
  Zero occurrences over 75 cells, as above; evidence-basis
  price 1/1/0 not reproduced.
- **`ev_fence_slot_negative` (slot-negative NOT form) —
  HOLD, priced-by-absence.** Counts 75/75 cells, no query
  error, 0 hits — a true zero on its frame, cleared at lane
  02's seat. This leaf is not an occurrence fence but the
  anchor's designated NOT form (agreement with no instrument
  token in the window; the bare-agreement cut was rejected at
  the family account because it fires the seed form itself).
  Its standalone zero certifies the fenced construction absent
  from bodies; its operative price is the chain form
  (anchor ∧ ¬slot-negative), which completes when shard A
  lands. Recorded as priced, not as a gap.
- **`ev_slot_fx` and `ev_slot_cp_futures` — HOLD-BY-ERROR-GAP,
  not priced.** Both carry a leaf-level `query_error: HTTP
  500` in the rd2 counts (65 and 52 cells respectively); the
  recorded totals under an errored counts phase are not zeros
  and no hit set stands behind them. They are named here as an
  error-gap, distinct from the shard-A gap: the leaves are in
  this shard's partition and their absence is a fire defect,
  not a pending walk. They price on a clean re-fire of the two
  leaves.

## Gaps

**Shard A (8 leaves, re-drive still walking):**
`ev_exact_seed_ir` (ir, exact), `ev_exact_seedshape` (shared,
exact), `ev_anchor_past` (shared, anchor), `ev_anchor_present`
(shared, anchor), `ev_anchor_infinitive_potential` (shared,
anchor-potential-surface), `ev_pair_interest` (ir,
pairwise-class), `ev_pair_swap` (shared, pairwise-class),
`ev_slot_ir` (ir, slot). The family's precision leg (the exact
forms), its usage anchors and its largest slot all stand in
this gap; the shard-B verdicts above do not prejudge them.

**Error-gap (2 leaves, this shard):** `ev_slot_fx` (fx, slot),
`ev_slot_cp_futures` (cp, slot) — HTTP 500 in counts, named
above.

## What this fragment settles

The family's fence programme prices on bodies as: one adverse
fence (force), two inert fences (merger, credit facility), and
the slot-negative form priced-by-absence and held for its
chain. Two of the five slot variants return exactly zero on
bodies — including cr, the evidence basis's near-pure slot —
so the slot leg's body realization, not only its class split,
is an open question the shard-A fragment inherits for
`ev_slot_ir`, the one slot whose evidence mass is largest.
