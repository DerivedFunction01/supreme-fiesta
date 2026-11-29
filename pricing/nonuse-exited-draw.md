# Lane 11 — EXITED_YE hunt draw, first wave (for lane 13's draw specification)

Stratum of record: EXITED_YE — 15 keys register-wide, largest cell 3;
the trigger-(b) floor question is expressly unsettled until this hunt
returns. Drawn under lane 13's draw specification (30/100 sizing,
selection-symmetry pairing in the same pass, specimens unseen-unverified
until a blind read converts them, deposits through lane 13). All
specimens in the ledger are (cik × fiscal year × class) keys;
accession resolution rides lane 02's capture form at read time.

## Form (4) — the panel-disagreement band: drawn

The panel carries fx/ir/cp flags only, so this form covers those three
classes; cr/eq EXITED draws ride forms (1)–(3) below. Two sub-bands
were sized over the oracle panel against the register's corrected
heads (known keys excluded; every cell required to hold adjudicated
INACTIVE peers):

- **Band A — the exit pattern**: panel class flag 1 at t−1, 0 at t.
  This is the panel-visible signature of the EXITED shape (a YE-based
  panel sees the position the year before the exit year and not after).
  Pool: 6,910 keys across the 15 era × class cells (ir 3,899 · fx 2,003
  · cp 1,008).
- **Band B — same-year disagreement**: flag 1 at t where register peers
  read INACTIVE. Pool: 98,869 keys — two orders larger and mostly
  ordinary users the register has not reached; it is the pairing
  reservoir, not the draw.

**The draw** (`pricing/nonuse-exited-draw.csv`, unseen-ledger columns;
script `pricing/nonuse_exited_draw.py`): first cut at 30 selected, then
pushed to the 100 form under the owner direction (30 → 100 where idle;
this lane was idle) — **100 feature-selected specimens from Band A**,
systematic sample, allocated per era × class cell proportionally to
the cell's Band A pool (minimum 2 per cell, all 15 cells carried),
paired in the same pass, per the symmetry rule, with 100
feature-negative specimens (panel flag 0 at t−1 and t, same cell) and
100 unselected specimens (Band B members, same cell): 300 ledger rows,
every specimen unseen-unverified. Readers blind to stratum convert
them; the stratum's false side is accounted per stratum alongside
keepers per read, per the spec.

**Pool accounting for the 100 form:** Band A carries the up-size in
every cell — the smallest cell pool (pre-2001 cp, 130) exceeds its
allocation by an order of magnitude, and the paired reservoirs are
larger still (Band B 98,869; feature-negative pools larger than Band A
in every cell). No cell stands below its allocation for pool reasons.
The thinness the direction names is real but sits one level down: the
*register's* EXITED population is 15 keys, so even a fully converting
100-draw leaves most era × class cells below the §4 floor of 30 — the
draw's return, not its size, is what will settle trigger-(b), and the
accounting of record for that is the blind pass's per-stratum account,
not this ledger.

## Forms (1)–(3) — sized as far as the counts table reaches; leaf asks

The 210-leaf counts table (`harvest/efts-counts.csv`) carries **no
closure-verb leaf, no none-outstanding phrase leaf, and no completion
leaf** — the conjunction's legs do not exist as leaves, so forms (1)
and (2) cannot be accession-drawn from the table at all. What the
table does carry: `gen.outstanding` (total at the 500,000 ceiling —
a capped count, unusable for sizing), `ir.near_swap_outstanding`
(56,236 hits all years) and `eq.warrants_outstanding` (74,594) — NEAR
forms around one leg of the conjunction, for one class each.

Leaf asks to lane 02, named for the draw specification:

1. A none-outstanding phrase leaf per class (the NU-2 surface as a
   leaf), so form (1)'s conjunction can be built as leaf ∩ leaf over
   the hit store.
2. Closure-verb NEAR instrument leaves (settled / terminated / matured
   / expired / cancelled within the NEAR window of an instrument term),
   per class — form (1)'s second leg.
3. Equity completion leaves (completed / finalized / settled beside
   ASR and share-repurchase terms) — form (2).
4. Form (3) (debt-note causation closures) is a document-location form,
   not a leaf: its draw rides filings where the panel/register show an
   ir presence in t−1 and the t filing's derivatives note is absent —
   constructible from Band A's ir cells at capture time, no leaf ask.

Until the hit store's bulk return lands and the leaves exist, form
(4)'s ledger above is the stratum's executable draw; forms (1)–(3)
stand sized-by-absence, which is itself the finding: the EXITED hunt's
vocabulary is not yet in the leaf set, the same absence the verb look
found on the battery side, one level down.
