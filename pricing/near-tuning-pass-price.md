# NEAR tuning pass — priced (lane 14, 2026-12-02)

Priced from `pricing/near-width-specificity-audit.md` at the
coordinator's commission, in the audit's scope order. Nothing
fires until this price returns to the coordinator. Estimate
discipline per the spec's supervision-rules Estimates passage
(cited, not restated): leaf and cell counts below are exact
arithmetic from the leaf sets; venue wall-time is the uncertain
term and is stated as tranche counts against the master's scale,
not as hours.

**Units.** One leaf-count = 50 cells (10-K + 10-Q × 2001–2025) in
the standing counts form at lane 02, returning counts + scoreable
hit sets in tranche form. The existing master stands at 669
leaves / 50,175 cells; this pass's recommended form totals
**≈554 leaf-counts ≈ 27,700 cells** — about 55% of the master's
accumulated volume — in 6–8 lane-02 tranches, queue order inside
the EFTS cap. Scoring per family is one scripted gold-overlap run
at this seat over the returned hit sets (precision / recall per
leaf-width against the register's gold heads for the class), plus
the spotting draws named per family, issued through lane 13 from
the symmetric differences of adjacent widths' hit sets.

## Step 0 — the quoted-operand nd-pairs: re-expression priced

The pairs, by family (from harvest/leaves.json):

- ir: `"callable swap"` / `"callable swaps"` / `"constant
  maturity swap"` / `"constant maturity swaps"` × {20, 35} ×
  {notional, designated, "fair value", outstanding} — 32 leaves
- gen: `"derivative activities"` / `"futures activities"` /
  `"swap activities"` × {8, 20} × {notional, "fair value"} —
  12 leaves
- fx: `"participating forward"` / `"participating forwards"` ×
  {8, 20} × {notional, "fair value"} — 8 leaves

52 leaves, all counting 0 at both widths under the mechanism.
**Priced form:** flat re-expression of all 52 under the
re-expression spec (phrase becomes an AND leg; the NEAR runs
over bare tokens), both widths retained — authoring at this seat
(one artifact + register update) plus **52 leaf-counts = 2,600
cells**, one tranche, first in the pass. The bare
`swap NEAR(35)` set (4 leaves) already counts and needs nothing.
**Exclusion alternative:** the 52 stand excluded by the family
patterns above; the pass then prices no stepped width for any
quoted-phrase instrument form, and the gen family's step count
below rises by 6 (its nd near8 leaves stay unstepped).

## Family 1 — the NEAR(15) cp complex (first)

The question is the generator's composition width, so the test
set is the rule's own specimen: the intake matrix, 17 names × 5
types = **85 leaves**, already counted at 15.

- Stepped counts: widths {8, 20, 30} × 85 = **255 leaf-counts =
  12,750 cells**, one tranche.
- Multiword subset priced separately (its form differs — AND +
  head-token NEAR): the matrix's multiword names (crude oil,
  natural gas, heating oil) × 5 types = 15 leaves × {8, 20, 30}
  = **45 leaf-counts = 2,250 cells**, one tranche.
- Specificity beside width: the type axis is already the matrix's
  columns, so the price surface is width × type; the
  generic-vs-specific name axis is settled (bare oil/gas/power
  excluded at composition) and is not re-priced.
- Scoring: gold-overlap per leaf-width on cp gold; spotting draw
  of 20 documents per stepped width from the delta mass.
- Adoption: one width for the composition rule, or per type
  column if the prices split by type; the generator's 1,910
  run1 leaves inherit the adopted width by rule change — no
  per-leaf counts for them.

Subtotal: **300 leaf-counts = 15,000 cells**, 2 tranches.

## Family 2 — fx currency forms

`currency NEAR(15) swap/forward/contract` — 3 leaves.

- Stepped counts: {8, 20, 30} × 3 = **9 leaf-counts = 450 cells**.
- Specificity beside width: the class-named phrase forms
  (currency swap, foreign exchange swap, …) are already counted
  as the FX carrier's members, so the comparison NEAR-width vs
  phrase prices from counts in hand once the 9 land.
- Scoring: gold-overlap on fx gold; spotting 10 documents.

Subtotal: **9 leaf-counts**, rides family 1's second tranche or
standalone.

## Family 3 — eq NEAR(10) forms

Eq tranche 1's 11 NEAR leaves at NEAR(10) (warrant/warrants
NEAR liability, put NEAR written, written NEAR put, warrant
NEAR held, warrants NEAR received, accelerated NEAR repurchase,
capped NEAR call, call NEAR spread, equity NEAR swap, conversion
NEAR liability), plus the NEAR(20) control (index NEAR
derivative).

- Stepped counts: {8, 15, 20} × 11 = 33, plus the control's
  {8, 10} = 2 — **35 leaf-counts = 1,750 cells**, one tranche.
- Scoring: gold-overlap on eq gold; named caveat — several of
  these forms' gold bases are specimen-depth (R-B2 / R-D6
  cells), so their per-width prices read as specimen prices.
- Spotting: 10 documents per stepped width.

Subtotal: **35 leaf-counts**.

## Family 4 — gen NEAR(8) significance family

21 leaves at NEAR(8) (the significance verb × object forms plus
the nd near8 members).

- Local steps named: **{15, 20}**. NEAR(30) is excluded by name:
  a two-token significance construction at width 30 prices the
  surrounding paragraph, not the construction — the audit's
  phrase-first logic applied to width.
- Stepped counts: 21 × 2 = **42 leaf-counts = 2,100 cells**,
  one tranche. With step 0 taken, 6 of the 21 are re-expressed
  and counted at {8, 20} there; this family's new counts drop
  to 36 (the 15-step for all 21, plus 20 for the 15 non-nd
  leaves).
- Scoring: gold-overlap on the gen calibration base (the
  genread deposits) and the register's gen rows; spotting 10.

Subtotal: **42 leaf-counts** (36 with step 0).

## Family 5 — cr anchors

Two pockets:

- **ndxv verb pairs:** counts already stand at {20, 30} for 24
  stems (48 leaves). Missing steps {8, 15}: **48 leaf-counts =
  2,400 cells**. Era add-on (cr only, on the CDS-acronym era
  lesson): pre-2001 10-K cells at +25 cells/leaf = +1,200
  cells, priced as an option on this pocket.
- **Anchor-set forms:** `cds_phrase ∧ {notional, fair value}`
  at NEAR(20) → steps {8, 15, 30} = 6 leaf-counts;
  `participation ∧ {credit protection, swap}` at NEAR(30) →
  steps {8, 15, 20} = 6 leaf-counts. **12 leaf-counts = 600
  cells** (+300 cells with the era add-on).
- Scoring: gold-overlap on cr gold (the FAS 133 draw base and
  the pass 2/3 held sets); spotting 10 per stepped width. The
  participation family also prices its specificity axis from
  counts in hand (P_general is phrase-form; the NEAR forms are
  its width variants).

Subtotal: **60 leaf-counts = 3,000 cells** (+1,500 era cells
optional).

## Family 6 — crgen1 and designation widths, stepped before firing

These leaves have never fired; stepping them now makes the
first counts land stepped and costs no second fire. **Sequencing
constraint:** the companions must be authored before crgen1 /
desig14 fire; if the base fire goes first, this family becomes
a second fire at the same leaf price.

- crgen1: 18 NEAR leaves (9 @15, 9 @20). Recommended steps —
  @15 → {8, 20}, @20 → {15, 30}: **36 leaf-counts = 1,800
  cells**. Full grid complement ({8,15,20,30} per leaf):
  54 leaf-counts.
- designation family: 14 NEAR leaves (6 @10, 6 @15, 2 @20).
  Recommended steps — @10 → {15}, @15 → {10, 20}, @20 → {15}:
  **20 leaf-counts = 1,000 cells**. Full grid complement:
  42 leaf-counts.
- The stepped companions ride the same first fire: crgen1
  grows 26 → 62 leaves, desig14 22 → 42 leaves (recommended
  form). Scoring on return is the tranches' own yield account
  (populations per leaf-width), with gold-overlap where the
  register carries the class.

Subtotal (recommended): **56 leaf-counts = 2,800 cells**,
authored at this seat, no separate tranche.

## Totals and order

| Step | Leaf-counts | Cells | Tranches |
|---|---|---|---|
| 0 — nd re-expression | 52 | 2,600 | 1 |
| 1 — cp complex | 300 | 15,000 | 2 |
| 2 — fx currency | 9 | 450 | (rides 1) |
| 3 — eq NEAR(10) | 35 | 1,750 | 1 |
| 4 — gen NEAR(8) | 42 (36 w/ step 0) | 2,100 | 1 |
| 5 — cr anchors | 60 (+1,500 era opt.) | 3,000 | 1 |
| 6 — pre-fire stepping | 56 | 2,800 | (rides base fire) |
| **Total** | **≈554** | **≈27,700** | **6–8** |

Order as commissioned: step 0 first (it unblocks drawable
stepped prices for every quoted-phrase form and discounts
family 4), then families 1–5 in the audit's order, family 6
authored in parallel at this seat against the base fire's
schedule. Adoption per family is recorded in the family's home
file on its price (width per leaf or per family, and the
specificity variant where it earns it — fx phrases, cr
participation); the cp adoption lands as a generator rule
change. No fire until the coordinator takes this price.
