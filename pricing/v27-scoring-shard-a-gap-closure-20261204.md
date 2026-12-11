# v2.7 delta candidate pricing — shard A gap closure (lane 14, 2026-12-04)

Closes the last two hold-by-gap leaves of shard A,
`sh_dr_7a_no_enter_v27` and `sh_lc_no_longer_prob_v27`, priced on the
gap walk that landed after
`pricing/v27-scoring-shard-a-pull-closure-20261204.md` (b7fabf94).
Data companion:
`pricing/v27-scoring-shard-a-gap-closure-20261204.json`.

**Findings first.** (1) The gap walk verifies complete, cell for cell
against its counts, for both leaves — no divergence to name. (2)
**sh_lc_no_longer_prob's EXITED price is .046 / .008 / .004 / .046 /
.008 by class (pooled .022)** — the delta's lifecycle form does not
detect exits on this register: the phrase is the FAS 133
discontinuation boilerplate live hedge programmes recite in their
policy notes, and its ir population is ACTIVE-dominated (.688).
REJECT as EXITED detector. (3) sh_dr_7a_no_enter prices as a nonuse
stratum of the sh_gl_had_no_deriv band — P(INACTIVE) .557 ir / .583
fx / .765 cp / .896 eq / 1.000 cr — HOLD as stratum, REJECT as
lock/guard: in ir/fx/cp its population is more usage-bearing than the
class base. (4) Shard A closes at **31 priced / 0 hold-by-gap / 4
hold-by-error-gap**; the register-wide v27 census restates to
**adopt 17 / reject 19 / hold 30 / hold-by-gap 0 /
hold-by-error-gap 4**, correcting the pull closure's register-wide
line (below).

**The walk, as it stands.** Run
`derivative-efts-hits-v27-a-gap-20261204T131547Z` (exit 0, result ok)
stands banked at the venue results root. Verified first-hand at this
seat: its counts.json carries exactly the two leaves; banked rows
equal the counts totals **on every cell** — 75 of 75 cells per leaf
(50 nonzero 10-K/10-Q year cells and 25 zero EX-13 cells), all
relations eq, no splits, no gte cells; harvested cells 50/50 per
leaf; rows 10,546 (sh_dr_7a_no_enter) + 14,300
(sh_lc_no_longer_prob) = **24,846 = the progress face's hits_stored
exact**, tranche_complete true. Dedupe on (leaf, accession) removes
919 rows → 23,927 distinct pairs (10,316 / 13,611).

**Specimen frame:** register heads on a stable `register/knowns.csv`
snapshot (sha256 f244ee02…; 40,437,168 B; 42,544 data rows; taken
2026-12-04 ~14:13Z, copy hash equal to the live file at copy time —
the live register advanced during pricing, live hash 5b5d2ad8… at
close, and every price herein is on the snapshot). Heads are the
last row per (cik, fiscal_year, risk_class), cross-checked against
the store's `current_state` view read minutes later: per-key states
agree on **all 35,486 decided key-cells** (0 disagreements; 5 keys
decided in the view only). Decided states only, fiscal_year
2001–2025. **Join: accession-exact, with dash normalization on both
sides.** Frame per class (decided keys; accession-keyed gold A / E /
I; divergent head accessions dropped): ir 5,454 (1,298 / 137 /
3,877; 125), fx 5,454 (1,103 / 108 / 4,099; 127), cp 5,453 (578 /
42 / 4,692; 124), eq 5,455 (726 / 112 / 4,476; 106), cr 5,450 (320
/ 19 / 4,970; 109); decided keys in any class 5,458. The divergent
counts are register motion, not frame error: an accession heading
two decided keys of one class with divergent states is dropped for
that class under the standing rule, and such shared documents of
record (comparative and re-issued filings heading two keys)
concentrated in the recent entry waves — 0–3 per class on the pull
closure's snapshot, 106–127 on this one — while the per-key states
themselves verify exact against the view. **Case (query scope
only):** leaf case variants are one leaf for retrieval and hit
counting; no text was folded in this pass. Census: the gap bank
carries exactly the two leaf ids, each once in canonical lowercase —
no variants to pool.

## The two leaves

- **sh_dr_7a_no_enter_v27 — HOLD as stratum; REJECT as lock/guard.**
  (`"market risk" AND "do not enter into derivative"`, role
  nonuse_nu1.) Walk complete (50/50 cells, rows equal counts
  entire). On-frame n = 115 per class (the same 115 accessions land
  on every class frame): P(INACTIVE) ir **.557** (44 / 7 / 64) / fx
  .583 (46 / 2 / 67) / cp .765 (26 / 1 / 88) / eq .896 (10 / 2 /
  103) / cr 1.000 (0 / 0 / 115); pooled P(INACTIVE) .760 on 575
  (126 / 12 / 437). The direction is nonuse in eq/cr, but read
  against the class INACTIVE base rates (.730 ir / .772 fx / .883
  cp / .842 eq / .936 cr) the leaf's population is **more
  usage-bearing than base in ir, fx and cp**: the Item 7A "do not
  enter into derivative" sentence is carried disproportionately by
  filers who discuss derivatives in Item 7A at all — users stating a
  policy for one risk surface among several. R(INACTIVE)
  .016–.023 — it captures ~2% of non-users. This is the
  sh_gl_had_no_deriv HOLD band (stratum yes; lock/guard no), weaker
  than sh_gl in fx, stronger in eq/cr, and materially weaker than
  the shard-B sibling sh_gl_not_curr_have_or (adopted as a stratum
  at P(INACTIVE) .898–.976).
- **sh_lc_no_longer_prob_v27 — REJECT as EXITED detector.**
  (`"no longer probable" AND "hedge"`, role lifecycle.) Walk
  complete (50/50 cells, rows equal counts entire). **The EXITED
  price, expressly:** ir **.046** (11 EXITED of 240 on-frame) / fx
  .008 (2 of 241) / cp .004 (1 of 239) / eq .046 (11 of 240) / cr
  .008 (2 of 240); **pooled P(EXITED) .022 (27 of 1,200)**. Against
  the class EXITED base rates (.026 / .020 / .008 / .021 / .004)
  the enrichment is ~2× in ir/eq and ~1× in fx/cp/cr — and the
  population the form actually collects is not exits: ir splits
  165 ACTIVE / 11 EXITED / 64 INACTIVE (P(ACTIVE) .688; the leaf
  captures 12.7% of all ACTIVE ir specimens against 8.0% of EXITED
  ir, R(EXITED) .080), and the pooled population is 58% INACTIVE.
  "No longer probable" is the FAS 133 forecasted-transaction
  discontinuation sentence, carried as policy boilerplate by live
  hedge programmes describing what they *would* do — programme
  presence, not exit, the beacon family's absence-form finding in
  lifecycle dress. It fails in its only commissioned use on the
  full frame at n ≈ 240 per class (not a thinness failure), and it
  is not held as a stratum: its non-EXITED mass is the boilerplate
  population priced above, of record on this line. The delta's
  EXITED-enrichment pair (cr_gl_cds_term, ir_gl_zero_swap) was
  rejected at P(EXITED) .091 / .153; this form prices below both.

## Updated shard-A census (35 leaves)

- **Priced: 31** — the 29 through b7fabf94, plus the two priced
  here (sh_dr_7a_no_enter hold; sh_lc_no_longer_prob reject).
  Shard A by census form: adopt 9 / reject 6 / hold 16 /
  hold-by-gap 0 / hold-by-error-gap 4.
- **Hold-by-gap: 0** — closed entire. Both predicate forms are
  discharged: the pull (b7fabf94) and this walk.
- **Hold-by-error-gap: 4** — unchanged (ir_dr_bps_7a_swap,
  sh_dr_curr_no_deriv, sh_dr_fwd_opt_not, sh_dr_opt_grant_stk).

Register-wide v27 totals (70 leaves), recomputed from the two
shard censuses of record (shard B as closed by 7a27a79a: adopt 8 /
reject 13 / hold 14 / hold-by-error-gap 0): **adopt 17 / reject 19
/ hold 30 / hold-by-gap 0 / hold-by-error-gap 4**. Correction to
b7fabf94's register-wide line (adopt 15 / reject 16 / hold 26 /
hold-by-gap 2 / hold-by-error-gap 11): that line was stated as
movement against 8470ccaa and never carried the rd4 closure's
shard-B movement (adopt +2 / reject +2 / hold +3 /
hold-by-error-gap −7). The pull closure's shard-A census stands
untouched; only its register-wide arithmetic is superseded here.

**Closing acts named:** shard A's gap programme is complete — no
hold-by-gap leaf remains in either shard. What remains open in the
v27 family is the four shard-A error-gap leaves, whose re-pricing
is a leaf-form decision as recorded in 725e5412, and
sh_boil_cap_ftt's residual 10-Q walk (2007Q4–2025), owed inside its
priced verdict per b7fabf94.

## Checklist lines for lane 13

- **V27-PC-8** — sh_dr_7a_no_enter_v27 — HOLD-BY-GAP → HOLD as
  stratum; REJECT as lock/guard. Completed-walk price on the
  current register (snapshot basis f244ee02…, decided keys 5,458):
  P(INACTIVE) ir .557 / fx .583 / cp .765 / eq .896 / cr 1.000,
  n = 115 per class, pooled .760 on 575; population more
  usage-bearing than the class INACTIVE base in ir/fx/cp.
  [This fragment; closes V27-AC-6, via V27-PC-6.]
- **V27-PC-9** — sh_lc_no_longer_prob_v27 — HOLD-BY-GAP → REJECT
  as EXITED detector. Completed-walk EXITED price: ir .046
  (11/240) / fx .008 (2/241) / cp .004 (1/239) / eq .046 (11/240)
  / cr .008 (2/240); pooled P(EXITED) .022 (27/1,200) against base
  rates .026/.020/.008/.021/.004; ir population ACTIVE-dominated
  (.688). The form is FAS 133 discontinuation boilerplate —
  programme-presence, not exit. [This fragment; closes V27-AC-7,
  via V27-PC-6.]
- **V27-PC-10** — shard-A census FINAL: 31 priced / 0 hold-by-gap
  / 4 hold-by-error-gap (adopt 9 / reject 6 / hold 16 by census
  form). Register-wide v27 restated: adopt 17 / reject 19 / hold
  30 / hold-by-gap 0 / hold-by-error-gap 4 (70 leaves) — this line
  corrects V27-PC-7's register-wide figures, which omitted the
  rd4 closure's shard-B movement; V27-PC-7's shard-A census
  stands. Remaining v27 open items: the 4 error-gap leaves
  (leaf-form decision) and sh_boil_cap_ftt's residual 10-Q walk.
  [This fragment.]
