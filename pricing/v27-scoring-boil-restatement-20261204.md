# v2.7 delta candidate pricing — sh_boil_cap_ftt_v27 restated on the complete walk (lane 14, 2026-12-04)

Restates the one partial-coverage price of
`pricing/v27-scoring-shard-a-pull-closure-20261204.md` (b7fabf94) now
that the residual 10-Q walk has landed. Data companion:
`pricing/v27-scoring-boil-restatement-20261204.json`.

**Findings first.** (1) The completed walk **confirms the partial
price almost exactly**: P(INACTIVE) moves by at most .003 in every
class (ir .672 → .675, fx .732 → .735, cp .860 → .860, eq .814 →
.816, cr .923 → .924), and P(usage) by at most .003 the other way.
The partial-coverage caveat carried in V27-PC-2 is discharged — the
banked cells were not, in the event, a biased basis for this leaf.
(2) **HOLD as boilerplate stratum stands**, now on complete
coverage: the "from time to time" caption remains near-universal —
R(INACTIVE) .638–.684 and R(ACTIVE) .814–.847 — standing in roughly
two-thirds of INACTIVE specimens and four-fifths of ACTIVE specimens
in every class, so it discriminates weakly where guard grade
matters (ir, fx). Not guard-grade. (3) The A2 conjunct form is
restated at the completed P(usage) ir **.325** / fx .265 / cp .140 /
eq .184 / cr .076 for the 16 A2 combos carrying the leaf. (4) The
v27 census does not move: this restatement changes no census form,
and the family's only remaining open items are the four shard-A
error-gap leaves.

**The completed walk, verified first-hand.** The union priced here
is the rd3 banked set plus the residual walk, run
`derivative-efts-hits-v27-a-boil-residual-20261204T142859Z` (banked
at the venue results root): its hits.jsonl is 217,401 lines =
efts-progress hits_stored exact, sha256 f40cc819…, every line the
one leaf, tranche_complete true, result ok. Its progress face
carries 125 harvested windows for the leaf — the 52 windows rd3 had
harvested, pre-seeded, plus the 73 residual 10-Q windows
(2007Q4–2025; the 2007 treatment at window level, Q1–Q3 in rd3's
set, only Q4 residual). The rd3 banked rows for the leaf, re-extracted
from `derivative-efts-counts-v27-a-rd3-20261204T011227Z`'s
hits.jsonl: 217,028 rows, 188,439 deduped (leaf, accession) pairs —
the pull closure's figures exact. **No-overlap, verified on the
sets themselves:** the two walks share zero hit ids and zero
deduped pairs; the union is 217,028 + 217,401 = **434,429 rows —
the splits-true total** — and 188,439 + 201,749 = **390,188 deduped
pairs**, the parts summing exactly.

**Why the price barely moves, stated once.** The completed walk
adds 201,749 pairs, but the leaf's on-frame mass rises only from
n ≈ 3,690 to n ≈ 3,744 per class: the register's decided keys are
annual (cik, fiscal-year) keys whose accessions of record are the
annual filings, and those accessions already carried the leaf's
on-frame mass in the banked cells. The residual 10-Q accessions
rarely head a decided key, so the added population lands
overwhelmingly off-frame. The movement that does appear has two
drivers, kept separate: coverage completion (the ≤ .003 above) and
register growth between snapshots — the frame's ACTIVE totals fell
between the pull-closure snapshot and this one (ir 1,387 → 1,305),
which lifts R(ACTIVE) (.789 → .841 in ir) with no change in the
leaf's own hits; the R movement is frame motion, not leaf motion.

**Specimen frame:** register heads on a stable `register/knowns.csv`
snapshot (sha256 fea11a6f…; 41,431,346 B; 43,249 data rows; taken
2026-12-04 ~15:59Z, copy hash equal to the live file at copy time
and still equal at the close of pricing — the register did not
advance during this pass). Heads are the last row per (cik,
fiscal_year, risk_class), cross-checked against the store's
`current_state` view: **all 27,742 decided key-cells (fiscal_year
2001–2025) agree, 0 disagreements**. Decided states only,
fiscal_year 2001–2025. **Join: accession-exact, with dash
normalization on both sides.** Frame per class: ir 5,406 (ACTIVE
1,305; EXITED 137), fx 5,405 (1,108; 108), cp 5,406 (583; 42),
eq 5,408 (730; 116), cr 5,403 (320; 19); divergent-state accessions
dropped per class: ir 2, fx 4, cp/eq/cr 1. Hit rows deduped on
(leaf, accession) before joining, as in 725e5412. **Case (query
scope only):** leaf case variants are one leaf for retrieval and
hit counting; no text was folded in this pass. The priced leaf
carries no case variants — both banks carry the one canonical id.

## The restated price

| class | n | A / E / I | P(ACTIVE) | P(usage) | P(INACTIVE) | R(ACTIVE) | R(INACTIVE) |
|---|---|---|---|---|---|---|---|
| ir | 3,744 | 1,098 / 117 / 2,529 | .293 | .325 | .675 | .841 | .638 |
| fx | 3,743 | 905 / 88 / 2,750 | .242 | .265 | .735 | .817 | .656 |
| cp | 3,744 | 494 / 29 / 3,221 | .132 | .140 | .860 | .847 | .674 |
| eq | 3,745 | 594 / 96 / 3,055 | .159 | .184 | .816 | .814 | .670 |
| cr | 3,745 | 266 / 17 / 3,462 | .071 | .076 | .924 | .831 | .684 |

Pooled specimens: n 18,721 (ACTIVE 3,357 / EXITED 347 / INACTIVE
15,017) — P(INACTIVE) .802, P(usage) .198, against the partial
price's pooled .800 / .200 on 18,465.

**Movement against the partial price (b7fabf94), per class.**
P(INACTIVE): ir .672 → .675 (+.003); fx .732 → .735 (+.003);
cp .860 → .860 (.000); eq .814 → .816 (+.002); cr .923 → .924
(+.001). P(usage): ir .328 → .325 (−.003); fx .268 → .265 (−.003);
cp .140 → .140 (.000); eq .186 → .184 (−.002); cr .077 → .076
(−.001). The 10-K-over-weighted population the pull closure warned
of does not, on completion, price differently from the leaf's true
mix at any decision-relevant precision — the warning was correct to
carry while the walk was incomplete, and it is now discharged by
measurement, not by assumption.

**Verdict: HOLD as boilerplate stratum — stands, on complete
coverage.** The direction is boilerplate-true in every class
(P(INACTIVE) .675–.924), but the caption's recall is state-blind:
it stands in .814–.847 of ACTIVE specimens and .638–.684 of
INACTIVE specimens, so as a burden/guard form it discriminates
weakly in exactly the classes where guard grade matters — the rd4
sh_boil_legal_deriv HOLD form, confirmed on the full walk. No
adoption, no lock/guard use.

## The A2 conjunct form, restated

The leaf is the A2 population's most-carried conjunct: 16 distinct
entries of the 155 in `pricing/v29-guard-fixes-20261204.json`
(a2_population) carry `sh_boil_cap_ftt_v27` as a conjunct (verified
against the file at this seat). The leaf-level local price those
combos consume is restated on the completed walk — **P(usage)
ir .325 / fx .265 / cp .140 / eq .184 / cr .076** — superseding
b7fabf94's partial-coverage figures (.328 / .268 / .140 / .186 /
.077). The reading attached to the form stands unchanged: its
FN-head recurrence in the s1 forensics is the expected behaviour of
a caption priced in both populations at these rates, not a leaf
defect — and the completed walk moves those rates by ≤ .003, so no
combo's standing is disturbed by the restatement.

## Census — unchanged, verified

This restatement moves no census form (the leaf's HOLD stands, now
on complete coverage). Verified against the fragments of record
(7b86a012's closing census): shard A **31 priced / 0 hold-by-gap /
4 hold-by-error-gap** (adopt 9 / reject 6 / hold 16); register-wide
v27 (70 leaves): **adopt 17 / reject 19 / hold 30 / hold-by-gap 0 /
hold-by-error-gap 4**. With this restatement the v27 family's only
remaining open items are the four shard-A error-gap leaves
(ir_dr_bps_7a_swap, sh_dr_curr_no_deriv, sh_dr_fwd_opt_not,
sh_dr_opt_grant_stk), whose re-pricing is a leaf-form decision as
recorded in 725e5412. The residual-walk item named open inside
sh_boil_cap_ftt's priced verdict (V27-PC-2, V27-PC-10) is closed.

## Checklist lines for lane 13

- **V27-PC-11** — sh_boil_cap_ftt_v27 — HOLD as boilerplate stratum
  RESTATED on the complete walk: union 434,429 rows / 390,188
  deduped pairs (rd3 banked 217,028 + residual walk
  derivative-efts-hits-v27-a-boil-residual-20261204T142859Z
  217,401; zero id overlap, zero pair overlap, parts summing
  exact). Completed-walk price on the current register (snapshot
  fea11a6f…, cross-checked exact against current_state on 27,742
  decided key-cells): P(INACTIVE) ir .675 / fx .735 / cp .860 /
  eq .816 / cr .924, n ≈ 3,744 per class; R(INACTIVE) .638–.684,
  R(ACTIVE) .814–.847 (near-universal caption, not guard-grade).
  Movement against the partial price ≤ .003 in every class —
  V27-PC-2's partial-coverage caveat is DISCHARGED and its price
  superseded by this one. [This fragment; amends V27-PC-2, closes
  the residual-walk item named in V27-PC-10.]
- **V27-PC-12** — A2 conjunct form for sh_boil_cap_ftt_v27
  RESTATED: P(usage) ir .325 / fx .265 / cp .140 / eq .184 /
  cr .076 on the completed walk, superseding the partial figures
  (.328 / .268 / .140 / .186 / .077) as the leaf-level local price
  for the 16 a2_population combos carrying the leaf as conjunct
  (pricing/v29-guard-fixes-20261204.json). No combo's standing is
  disturbed (movement ≤ .003). [This fragment.]
- **V27-PC-13** — v27 census UNCHANGED by this restatement,
  verified against the fragments of record: shard A 31 priced /
  0 hold-by-gap / 4 hold-by-error-gap; register-wide adopt 17 /
  reject 19 / hold 30 / hold-by-gap 0 / hold-by-error-gap 4
  (70 leaves). The family's only remaining open items are the
  four shard-A error-gap leaves (leaf-form decision per
  725e5412). [This fragment.]
