# Lane 11 — NEAR smoke test: candidate sets vs the filled templates and the known negatives

Findings first. The smoke ran all 45 candidate leaves (tranches
1–3 + the P5/P7 candidates from the filled-template patterns) over
the filled-template grid and the known should-not-match cases
(script `pricing/nonuse_near_smoke.py`, matrix
`pricing/nonuse-near-smoke-data.json`; NEAR(n) = at most n
intervening tokens; a first harness run's trailing-period
tokenization artifact was found, fixed, and re-run — the matrix
of record is the corrected run). **The headline is a negative
result the optimization needed: at the widths as fired, the slot
widths do not separate short lists.** In 2-year lists the
zero-first and zero-last fills fire identical leaf sets on every
anchor — every zero in a two-value list is within every width of
every anchor. In 3-year lists separation is partial (zero-last
drops the first-width leaves; zero-first drops the
respectively-last width). The slot is therefore read at the stage
/ read leg from the hit spans; the leaves' EFTS function is
population-gathering, which they do correctly. The tight widths'
real separation is between populations — the single-value tight
statements (A1/A2 fire the tight leaves) vs the list forms — not
within a list.

## What the matrix establishes

- **Gathering is correct.** Every positive fill fires its
  population's leaves; the all-slots fills (B3/D4) additionally
  fire `gen.nu_nil_nil`; the verbal-zero fill (G1) fires the P7
  candidate `zero NEAR(4) previous` exactly; the structural fill
  (F) fires nothing — see the gap below. The nonzero comparative
  control fires only `gen.nu_respectively_notional`, which is
  that leaf's job (the comparative population anchor), not a
  failure.
- **Hard negatives: one contamination, named.** `zero-cost`
  fires the zero-word slot leaves (hyphen split puts "zero"
  within 4 tokens of "notional") — a genuine should-not-match
  that bare NEAR cannot exclude; it is priced as the zero-word
  leaves' known contamination (an ACTIVE-side population; pass
  2's probe excluded compound-modifier zeros explicitly, and the
  read leg does the same). The **nil leaves are clean on every
  negative** — no "nil-cost" form exists. Zero-coupon, non-zero,
  rate-level zero, hypothetical/future zeros, and the
  zero-dividend form all fire nothing.
- **The P5 middle candidate is withdrawn.** `nil/zero NEAR(9)
  respectively` neither isolates the 3-year middle slot (the
  middle zero's respectively-distance measures ~11, inside the
  first-slot width-20 leaf and outside 9) nor adds reach over
  the width-10 leaf — it fires indiscriminately on 2-year fills.
  Middle-slot separation is a read-leg function, like the rest
  of the short-list geometry.
- **The $0 amount form is blind to the slot leaves.** The
  amount-format fill fires only the population anchor: "$0"
  matches no `0` / `zero` / `nil` operand under exact-token
  semantics. Whether EFTS indexes "$0" as "0" is a tokenization
  question lane 02's counts price; until then the amount form's
  slot coverage stands as a named limit (its tight form rides
  tranche 2's `0`-operand leaves if the indexing resolves so).
- **The instrument phrasing slot does not shift the widths**
  (the owner's consideration, priced). Fills with "interest rate
  swaps" (3 tokens), bare "swaps" (1), "foreign exchange
  forwards", and "commodity futures contracts" fire the
  descriptor- and respectively-anchored leaves identically —
  every anchor stands after the instrument phrase or after the
  years, and instrument-anchored distances measure from the
  phrase's final token, so phrase length cancels. What the
  phrasing changes is which class leaves fire: "credit default
  swaps" fires the ir leaves on the shared final token "swaps" —
  R-B12 at leaf level (generic instrument terms need class
  context); class attribution is the stage's, as the rule
  already holds.
- **Population negatives behave as priced.** Margin-settled zero
  fires no slot leaf (a fair-value zero, gathered by the standing
  `gen.zero_*` forms instead); the sub-position zero fires
  `zero_notional_last` (correct gathering; priced out at read,
  as pass 2 did); the net-investment denial fires the invest and
  denial leaves (the gap populations, scoped at read as priced);
  the purpose-scoped denial fires nothing (its object is the
  singular "derivative" against the plural operand — an
  operand-coverage note for the counts, not a defect).

## The one gathering gap, and tranche 4

Fill F — the structural zero, "held **no** outstanding interest
rate swaps" — is gathered by no fired leaf: tranche 1's NU-2
leaves take the `none` operand, and the structural form's token
is `no`. Two leaves close the smoke's findings, fired as
**tranche 4** on the standing two-condition form:

```python
# ---- NU NEAR tranche 4 (lane 11; source "lane11-near-t4")
("gen.nu_no_outstanding", "gen", "near", "no NEAR(6) outstanding", "lane11-near-t4", "evidence"),
("gen.nu_zero_previous", "gen", "near", "zero NEAR(4) previous", "lane11-near-t4", "evidence"),
```

The `no` operand's expressibility is priced by the count pass
(the standing open question for stopword-class operands, now
with a specimen behind it). The P7 verbal-zero pair graduates
from candidate on its exact smoke fire.

**Tranche 4 yield — counts condition (lane 02 return,
2026-11-30).** Counts merged into the master (617 leaves, lane
02 commit effe84a); the hits phase died in the EFTS HTTP 500
window (~12:29Z) and was re-fired (…T131131Z). **Hits condition
discharged (lane 02 return, 2026-11-30):** the per-leaf hit
sets stand in `store/efts/derivative-efts-counts-nu11t4/` with
sha256 manifest — 591,073 hits verified line-exact
(gen.nu_no_outstanding 590,777, riding gzipped;
gen.nu_zero_previous 296). Tranche 4 is discharged in both
conditions, with the correction's labelling entire:
gen.nu_zero_previous's set is a corpus measure only (withdrawn
as standalone nonuse evidence), and gen.nu_no_outstanding's set
is a composition leg only — NU-2's standalone population rides
the class pairs and tranches 6/7's phrases, never this set.
Counts (10-K /
10-Q / EX-13): `gen.nu_zero_previous` 117 / 179 / 0 — thin, as a
verbal-form population should be; the pair stands graduated
with a real population behind it. And the expressibility
reading the tranche was fired to take: `gen.nu_no_outstanding`
169,451 / 250,000 / 0 — **the `no` operand is expressible as an
EFTS NEAR operand**, decisively (the 10-Q cell at the battery's
cap reads as a floor). The population is massive — every
"no … outstanding" construction at width 6, the separation work
entirely the read leg's, exactly as framed at acceptance; the
structural-zero form is gathered, which was the gap.

## The EFTS form, as smoke-tested

This is the form the leaves go to EFTS in: bare-token NEAR pairs
at template-derived widths, gathering slot populations whose
internal geometry (slot × year order × date position) is settled
at the stage/read leg from the spans — never from the width
alone. Contaminations and blind spots are named in the leaf
set's record (zero-cost for the zero-word leaves; the $0 form's
tokenization limit; the `swaps` cross-class bleed under R-B12),
so the stage prices the populations with their defects attached.

## Addendum — the generator-inventory check and tranche 5 (2026-11-30)

The generator's phrase inventories (`defs/common_data.py`) checked
against the leaf set's text: termination verbs/nouns 28 of 30
entries absent (corrected 2026-11-30 at lane 10's inventory ask:
the three lists hold 30 entries — 12 present-tense verbs, 9 past,
9 nouns, with "close out" carried in both verb lists, 29 distinct
forms; the 2 entries the substring test finds in the leaf set are
"end" — a substring artifact, not a leafed form — and "maturity";
29 distinct forms absent in substance), comparison phrases 12 of
12 absent, non-use verbs 6 of 9 absent, immaterial synonyms 17 of
18 absent. One absence is a
priced register specimen in this lane's own family: **"not
significant"** — the R-D7 form the DLJ FY1997 cp reading turned
on — which tranche 2's immaterial family missed while leafing
"immaterial" and "not material". Corrected as tranche 5, fired
on the standing form:

```python
# ---- NU NEAR tranche 5 (lane 11; source "lane11-near-t5")
("gen.nu_not_significant", "gen", "near", "not NEAR(4) significant", "lane11-near-t5", "evidence"),
("gen.nu_significant_outstanding", "gen", "near", "significant NEAR(10) outstanding", "lane11-near-t5", "evidence"),
```

Both carry the tranche-2 immaterial expectations (R-D7: expect
ACTIVE-leaning or null; the guard is untouched). The termination
inventory is named to lane 02 as the phrase source for the
already-outstanding closure-verb leaf asks in
`pricing/nonuse-exited-draw.md` — the EXITED side's phrase gap is
that ask, now sourced. The comparison-phrase inventory
("compared to / whereas / relative to") stands as the anchor
source for the comparative family's verbal forms beside tranche
4's `zero NEAR(4) previous`.

**Tranche 5 yield — counts condition (lane 02 return,
2026-11-30).** Counts merged (master 669 leaves / 50,175 cells,
lane 02 commit db4f527c); the first run's hits phase died in the
same EFTS HTTP 500 window defect as tranches 2 and 4, counts
complete on disk, and the job stands re-fired for its hit sets.
*Hits state (lane 02, 2026-11-30): the second re-fire is LOST —
the pruning class took the live run mid-flight (evidence fresh
to 17:18Z, run dir absent at 17:38Z); a third re-fire queues
behind nu11t7 in the lost-payload order, and the hits condition
completes on its landing with this section's labelling.*
Counts (10-K / 10-Q / EX-13): `gen.nu_not_significant` 177,359 /
248,618 / 0; `gen.nu_significant_outstanding` 33,028 / 34,834 /
0 — massive on both forms, as the immaterial family's design
expected. Under the correction at ea962992 both leaves are
composition legs only: these counts stand as corpus measures,
and the R-D7 reading happens where the sets intersect
derivative-anchored hits at the stage, not on these populations
standalone.

## Correction — the unanchored leaves are withdrawn (owner, 2026-11-30)

The owner's question stands as the verdict: a NEAR pair with no
derivative or hedging operand cannot find derivative usage or
non-usage. `zero NEAR(4) zero` fires on adjacent zeros anywhere
in a filing — any table, any context — and `not NEAR(6) material`
on every negation-material construction in the corpus. Their
counts measure the corpus's zero and material language, not the
nonuse family; calling them population-gathering for this family
was the defect, and it was an authoring defect (geometry derived
from the template's value list without a derivative anchor), not
a merge or firing defect — the leaves fired exactly as written,
which is what the seat verified when the owner asked whether
they were being used properly. The right check was whether the
phrases were the right phrases.

**Withdrawn as standalone evidence leaves** (no derivative or
hedging operand; "outstanding" alone does not anchor — shares
and debt outstanding swamp it):

- t2: `gen.nu_zero_outstanding`, `gen.nu_nil_outstanding`,
  `gen.nu_material_outstanding`, `gen.nu_not_material`
- t3: `gen.nu_nil_nil`, `gen.nu_zero_zero`,
  `gen.nu_nil_respectively_last`, `gen.nu_zero_respectively_last`,
  `gen.nu_nil_respectively_first`, `gen.nu_zero_respectively_first`
- t4: `gen.nu_zero_previous`
- t5: `gen.nu_not_significant`, `gen.nu_significant_outstanding`
- t1 (the PRIOR skeleton and the unscoped deferred pair):
  `fx.nu_date_used`, `fx.nu_date_entered`, `gen.nu_deferred_gains`

Their geometry is not discarded: slot position, the respectively
binding, and the verbal-zero form survive as **stage-side
composition over derivative-anchored hit sets** — within a hit
already scoped by an instrument or derivative operand, the
span's internal geometry is read as the templates price it. What
they cannot be is EFTS leaves of this family on their own.
Counts already merged stand as corpus measures, re-labelled by
this correction wherever the yields above cite them; hit sets
already landed for withdrawn leaves do not enter the nonuse
scoring population.

**Standing, as correctly anchored**: every pair carrying an
instrument or derivative operand — swaps, forwards, futures,
contracts, derivatives, hedging, notional (the descriptor is a
derivative term of art; `gen.nu_respectively_notional` and the
notional slot pairs stand), including tranche 1 entire less the
three named above, tranche 2's instrument pairs and immaterial ×
instrument pairs, tranche 3's notional and swaps pairs, tranche
4's `gen.nu_no_outstanding` (its separation problem is the read
leg's, but its hits are at least "no … outstanding" constructions
the stage intersects with the class sets — it stands as a
composition leg only, on the same terms), and tranche 5's pair
only as composition legs over anchored sets.

## The anchor rule and the leaf-set census (owner, 2026-11-30)

The owner generalized the correction: `not NEAR(4) significant`
anchors no derivative term either, and asked how many threads
author NEAR leaves with no derivative anchor. Census over the
true leaf list (478 leaves, 226 NEAR, built by
`harvest/build_leaves.py` itself; anchor test = an operand
carrying an instrument noun, a class/underlying term,
"derivative(s)", a hedging form, or "notional"):

- **lane 11 (this seat): 19 of 45** — the 16 withdrawn above,
  `gen.nu_no_outstanding` (composition-only), and two the first
  correction left standing that the strict test also catches:
  **`gen.nu_none_outstanding` and `gen.nu_none_contracts` are
  withdrawn as standalone leaves by this entry** and survive as
  composition legs only (none × outstanding intersected with the
  class sets is NU-2's actual use; the class pairs
  none × swaps/forwards/futures carry the form standalone).
- **tag-template (the battery's genesis zero probes): 3** —
  none/nil/0 × "fair value"; "fair value" is every asset's
  descriptor and does not anchor. Same shape as the withdrawn
  set; another seat's leaves, reported here, disposition under
  the rule at the coordinator's homing.
- **Signal leaves, unanchored by design (not evidence leaves):**
  tree-pass-pnl-aoci's 15 `sig_*` pairs (recognized/recorded ×
  earnings/income/equity) and lane13-ask's reclassification ×
  AOCI pair — composition signals for the stage, never standalone
  spotters; the rule scopes to evidence leaves so these are not
  misclassified.
- **Anchored in substance by class vocabulary:** the spec7 draw
  families (108 NEAR, 0 unanchored), mined's commodity/credit
  pairs, structures' currency/equity × contract pairs, and
  lane15's warrant/bifurcated/ASR pairs — the class's own words
  are the anchor.

**The rule, as proposed for homing in the SPEC and binding at
this seat from this entry:** a NEAR leaf enters a family's leaf
set only if at least one operand is derivative-anchored — an
instrument noun, a class/underlying term, "derivative(s)", a
hedging form, or "notional". A pair with no anchored operand is
not a leaf of the family: it lives only as stage-side composition
over anchored hit sets, or as a named signal leaf that never
scores standalone. Enforcement is mechanical at merge — the leaf
list's standing marks unanchored NEAR leaves
withdrawn/composition-only with this census as the check, as
WITHDRAWN_NONUSE did for this family.
