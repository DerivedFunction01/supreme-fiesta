# v2.7 delta candidate pricing — shard A pull closure (lane 14, 2026-12-04)

Closes the five pull-gap leaves of
`pricing/v27-scoring-shard-a-completion-20261204.md` (8470ccaa), whose
closing act was a hits pull of the rd3 session store. The pull landed
entire; this fragment prices the five leaves on it. Data companion:
`pricing/v27-scoring-shard-a-pull-closure-20261204.json`.

**Findings first.** (1) Four of the five walks verify complete on the
banked set, cell for cell against the completed counts — their prices
stand as completed-walk prices. (2) **sh_boil_cap_ftt's walk does not
verify complete**: its banked rows end at the 10-Q quarter splits of
2007Q3, and roughly half its counted population (the 10-Q cells
2007Q4–2025) stands unwalked in the banked set. It is priced on the
banked cells with the coverage named on its line — this corrects the
completion fragment's "walk complete (52 cells)" reading, which took
the leaf's harvested-cell count for its grid. (3) sh_gl_had_no_deriv
takes its completed price: P(INACTIVE) ir **.498** / fx .648 / cp .780
/ eq .754 / cr .790 on n ≈ 910 per class — the delta's 89% / 85%
INACTIVE claim fails on the full frame harder than on the slice, and
the leaf is a coin flip in ir. (4) The delta's S1_LOCK claim for the
notional-NEAR caps/floors pair is **tested and rejected**: in ir the
caps form's population is 69 ACTIVE of 74. (5) cp_jet_diesel adopts as
a cp stratum on thin support (11 of 11 ACTIVE on-frame). (6) Census:
shard A stands **29 priced / 2 hold-by-gap / 4 hold-by-error-gap** —
and the two hold-by-gap leaves' predicate has moved: their hits walk
has landed (below), so they price in the immediate follow-on pass.

**The pull, as it stands.** The rd3 session store's hits.jsonl stands
banked at the run's results dir
(`derivative-efts-counts-v27-a-rd3-20261204T011227Z`): 374,181,255 B,
sha256 8bb2f7fb…, **1,109,998 lines = the progress face's hits_stored
exact**, verified first-hand at this seat (size, hash and line count
recomputed on the landed file). The priced set is that file entire —
the resume's session file, carrying rd2's harvested cells in its
progress and the 250-cell / 305,662-row increment walked in rd3.
Composition, established from the run's files: against the completed
counts.json, the banked rows equal the counts totals **on every cell**
for cp_jet_diesel (876), sh_gl_had_no_deriv (83,989),
sh_not_caps_near10 (7,160) and sh_not_floors_near10 (1,637); for
sh_gl_had_no_deriv, rd2's banked slice pairs (6,098) are contained in
the rd3 set save exactly 2 accessions, which cannot move any price at
n ≈ 910 per class. The one exception is sh_boil_cap_ftt, next.

**The sh_boil exception, stated once.** Its counts cells are
gte-capped at 10,000 per 10-Q year cell, with quarter splits beneath
(splits-true population ≈ 434,429 against the capped year-sum
399,776). Banked rows: 217,028, agreeing with counts on 56 of 75
cells — all 10-K year cells and the 10-Q quarter-split cells through
2007Q3 (2007 stored 7,019 = its splits Q1+Q2+Q3 exact). The 10-Q
cells 2007Q4–2025 carry zero banked rows (≈ 217,401 splits-counted
rows), and rd3's own harvested_cells list for the leaf ends at
`10-Q|2007-07-01|2007-09-30`. The leaf therefore prices on the banked
cells — 10-K 2001–2025 entire plus 10-Q 2001–2007Q3, a population
that over-weights 10-K specimens against the leaf's true mix — with a
residual 10-Q walk owed and the price subject to restatement on its
landing. No completed-walk claim stands for this leaf.

**Specimen frame:** register heads on a stable `register/knowns.csv`
snapshot (sha256 189efc53…; 40,344,874 B; 42,494 data rows; taken
2026-12-04 ~13:52Z, copy hash equal to the live file at copy time —
the live register advanced during pricing and every price herein is
on the snapshot). Heads are the last row per (cik, fiscal_year,
risk_class), cross-checked against the store's `current_state` view
read minutes later: ACTIVE/EXITED counts identical for ir/fx/cr,
within 1 for cp/eq, INACTIVE within 8 per class (the view ahead on a
moving register). Decided states only, fiscal_year 2001–2025. **Join:
accession-exact, with dash normalization on both sides.** Frame per
class: ir 5,444 (ACTIVE 1,387; EXITED 143), fx 5,444 (1,158; 111),
cp 5,443 (632; 43), eq 5,445 (749; 112), cr 5,440 (331; 19);
divergent-state accessions dropped per class: ir 1, fx 3, cp/eq/cr 0.
Hit rows deduped on (leaf, accession) before joining, as in 725e5412.
**Case (query scope only):** leaf case variants are one leaf for
retrieval and hit counting; no text was folded in this pass. Census:
the rd3 bank carries 29 distinct leaf ids, each once in canonical
lowercase — the five priced leaves carry no variants to pool.

## The five leaves

- **cp_jet_diesel_v27 — ADOPT as cp stratum/feature (thin).** Walk
  complete (50/50 cells, rows equal counts entire). On its own class:
  **11 ACTIVE / 0 EXITED / 0 INACTIVE of 11 on-frame — P(ACTIVE)
  1.000, R(ACTIVE) .017** — the rd4 cr_part_guar adopt-thin form
  (P 1.000, n = 9). The same 11 specimens stand INACTIVE in the eq
  and cr frames: the jet/diesel swap phrase is class-pure. Named
  thinness: only 11 of its 856 deduped pairs land on the decided
  frame — the leaf's population lives mostly in keys the register has
  not decided — so this is a stratum price on thin decided support,
  not a recall instrument.
- **sh_boil_cap_ftt_v27 — HOLD as boilerplate stratum, priced on the
  banked cells; residual 10-Q walk owed.** Per class (n ≈ 3,690):
  P(INACTIVE) ir .672 / fx .732 / cp .860 / eq .814 / cr .923
  (A/E/I per class in the companion; pooled specimens P(INACTIVE)
  .800, P(usage) .200). The direction is boilerplate-true, but the
  leaf is near-universal — R(INACTIVE) .634–.670 and R(ACTIVE)
  .774–.807 in every class: the "from time to time" caption stands in
  roughly two-thirds of all decided specimens whatever their state,
  so as a burden/guard form it discriminates weakly where guard grade
  matters (ir, fx) — the rd4 sh_boil_legal_deriv HOLD form. **A2
  form, as the A2 population consumes it:** the leaf-level local
  price now stands for the 16 A2 combos carrying this leaf as a
  conjunct (`pricing/v29-guard-fixes-20261204.json`, a2_population) —
  P(usage) ir .328 / fx .268 / cp .140 / eq .186 / cr .077 — and its
  FN-head recurrence in the s1 forensics is the expected behaviour of
  a caption priced in both populations at these rates, not a leaf
  defect. The price is subject to restatement when the residual walk
  lands.
- **sh_not_caps_near10_v27 — REJECT as the delta's S1_LOCK leg; HOLD
  as stratum.** Walk complete (50/50 cells, rows equal counts
  entire). The lock claim (1 Gold FP on the delta's N = 2,692-era
  corpus) does not reproduce locally: in ir its on-frame population
  is **69 ACTIVE / 3 EXITED / 2 INACTIVE of 74 — P(ACTIVE) .932,
  P(usage) .973**; a lock on this form false-locks the rate class's
  live cap books. Cross-class the form is two populations wearing one
  label (cp P(INACTIVE) .878 against ir .027; fx split 37/37), so no
  stratum adoption stands either. Held as a stratum, per-class prices
  of record in the companion.
- **sh_not_floors_near10_v27 — REJECT as the delta's S1_LOCK leg;
  HOLD as stratum (thin).** Walk complete (50/50 cells). The same
  form at thinner support (n = 25 per class): ir P(ACTIVE) .880 /
  P(usage) .920, fx P(usage) .720, cp P(INACTIVE) .760 — the floors
  form also lands on live books in the rate and currency classes, so
  the pair's lock leg fails together. Held as a stratum.
- **sh_gl_had_no_deriv_v27 — HOLD as stratum; REJECT as lock/guard.**
  Walk complete (50/50 cells, rows equal counts entire); completed
  price in its own section below. The nonuse direction prices in
  cp/eq/cr but at chance in ir and short of guard grade in fx — the
  sh_dr_no_open_deriv / sh_dr_not_hold_derivs HOLD band, and
  materially weaker than its shard-B sibling sh_gl_not_curr_have_or
  (adopted as a stratum at P(INACTIVE) .898–.976). As an EXITED
  stratum the leaf is empty (EXITED share .011–.044 per class).

## sh_gl_had_no_deriv_v27 — the completed price

The completed walk (83,989 rows; 81,323 deduped pairs) supersedes
both slice prices — 725e5412's (P(INACTIVE) ir .584 / fx .722 /
cp .789 / eq .907 / cr .932 on n ≈ 161 per class) and the completion
fragment's re-statement (.507 / .653 / .733 / .853 / .880 on n = 75):

| class | n | A / E / I | P(INACTIVE) | P(usage) |
|---|---|---|---|---|
| ir | 911 | 417 / 40 / 454 | .498 | .502 |
| fx | 910 | 298 / 22 / 590 | .648 | .352 |
| cp | 910 | 185 / 15 / 710 | .780 | .220 |
| eq | 911 | 202 / 22 / 687 | .754 | .246 |
| cr | 911 | 181 / 10 / 720 | .790 | .210 |

The delta's claim (89% INACTIVE ir, 85% fx) **fails on the full
frame harder than on the slice**: the "had no derivative instruments"
NEAR chain lands on this programme's active filers at .502 in ir —
in the rate class the form is as much a live book's transition
sentence as a non-user's statement.

**The non-reproduction note, closed in two parts.** (i) The slice's
own re-price movement — the identical 6,098 banked pairs yielding
n ≈ 161 on-frame in 725e5412 and n = 75 under the completion
fragment's head join — is a register-side accession-of-record drift
in the early-era heads, and it **stands** as a join-side fact: the
completed population does not explain it away, and no price in this
fragment depends on the slice's rows. (ii) As a price basis the slice
is superseded, and the completed population shows why it was never
representative: the leaf's on-frame mass by fiscal year peaks at
2008 (117 of 911), then 2007 (77), 2003 (74) and 2009 (71), against
the slice's 2001–2003 10-K habitat — the full-frame price sits below
both slice prices in ir/fx/eq/cr because the leaf's mass lives in
later, more usage-bearing eras. The drift note stands; the slice
prices do not.

## Updated shard-A census (35 leaves)

- **Priced: 29** — the 24 through 8470ccaa, plus the five priced
  here (cp_jet_diesel adopt; sh_boil_cap_ftt, sh_not_caps_near10,
  sh_not_floors_near10, sh_gl_had_no_deriv hold — sh_boil carrying its
  residual-walk caveat inside a priced verdict, not as a census gap).
- **Hold-by-gap: 2** — sh_dr_7a_no_enter, sh_lc_no_longer_prob, in
  census form unchanged, but their predicate has moved: the hits walk
  commissioned for them **landed entire after the completion
  fragment** — run `derivative-efts-hits-v27-a-gap-20261204T131547Z`
  (24,846 rows, exit 0; its counts carry exactly the two leaves)
  stands banked at the venue results root as of this seat's read.
  They price in the immediate follow-on pass, not in this fragment.
- **Hold-by-error-gap: 4** — unchanged (ir_dr_bps_7a_swap,
  sh_dr_curr_no_deriv, sh_dr_fwd_opt_not, sh_dr_opt_grant_stk).

Register-wide v27 totals (70 leaves): **adopt 15 / reject 16 /
hold 26 / hold-by-gap 2 / hold-by-error-gap 11** — movement against
8470ccaa: the five pull-gap leaves leave hold-by-gap (7 → 2);
cp_jet_diesel carries adopt to 15; the other four carry hold to 26
(the notional-NEAR pair's census form is hold: their standing
disposition is the stratum hold, the delta's lock use rejected on
their lines).

**Closing acts named:** the two walk-gap leaves price on the landed
gap run in the follow-on pass; sh_boil_cap_ftt's residual 10-Q walk
(2007Q4–2025, ≈ 217,401 splits-counted rows) is owed to the runner
seat, and its price restates on that landing. With those two acts,
shard A's only remaining gap is the four error-gap leaves, whose
re-pricing is a leaf-form decision as recorded in 725e5412.

## Checklist lines for lane 13

- **V27-PC-1** — cp_jet_diesel_v27 — HOLD-BY-GAP → ADOPT as cp
  stratum/feature (thin). Completed-walk price on the current
  register (snapshot basis, decided keys 7,080 at catch-up 1536):
  cp 11 / 0 / 0 of 11, P(ACTIVE) 1.000, R(ACTIVE) .017; class-pure
  (the 11 stand INACTIVE in eq/cr). Thin support named: 11 of 856
  pairs on-frame. [This fragment; closes V27-AC-1.]
- **V27-PC-2** — sh_boil_cap_ftt_v27 — HOLD-BY-GAP → HOLD as
  boilerplate stratum, PRICED ON PARTIAL COVERAGE: banked cells are
  10-K 2001–2025 + 10-Q splits through 2007Q3 (217,028 rows,
  188,439 pairs); the 10-Q cells 2007Q4–2025 (≈ 217,401
  splits-counted rows) stand unwalked in the banked set — the
  completion fragment's "walk complete (52 cells)" does not stand
  for this leaf. Price on the banked cells: P(INACTIVE) ir .672 /
  fx .732 / cp .860 / eq .814 / cr .923, n ≈ 3,690 per class;
  R(INACTIVE) .634–.670 (near-universal caption). A2 leaf-level price
  of record for the 16 combos carrying it as conjunct. Residual 10-Q
  walk owed; price subject to restatement. [This fragment; amends
  V27-AC-2.]
- **V27-PC-3** — sh_not_caps_near10_v27 — HOLD-BY-GAP → REJECT as
  the delta's S1_LOCK leg; HOLD as stratum. Completed-walk price:
  ir 69 / 3 / 2 of 74, P(ACTIVE) .932 — the lock claim (1 Gold FP,
  delta corpus) does not reproduce; cp P(INACTIVE) .878 against ir
  .027 (two populations, one label). [This fragment; closes
  V27-AC-3.]
- **V27-PC-4** — sh_not_floors_near10_v27 — HOLD-BY-GAP → REJECT as
  the delta's S1_LOCK leg; HOLD as stratum (thin). Completed-walk
  price: ir P(ACTIVE) .880 / P(usage) .920, fx P(usage) .720,
  n = 25 per class. [This fragment; closes V27-AC-4.]
- **V27-PC-5** — sh_gl_had_no_deriv_v27 — HOLD-BY-GAP → HOLD as
  stratum; REJECT as lock/guard; completed price stands: P(INACTIVE)
  ir .498 / fx .648 / cp .780 / eq .754 / cr .790, n = 910–911 per
  class (83,989 rows, 81,323 pairs). Supersedes both slice prices;
  the delta's 89% / 85% claim fails on the full frame. The slice
  non-reproduction is closed as register-side accession-of-record
  drift (join-side fact, stands) plus slice non-representativeness
  (era profile peaks 2008). [This fragment; closes V27-AC-5.]
- **V27-PC-6** — sh_dr_7a_no_enter_v27 / sh_lc_no_longer_prob_v27 —
  HOLD-BY-GAP (census form stands; predicate moved): their hits walk
  landed entire (run derivative-efts-hits-v27-a-gap-20261204T131547Z,
  24,846 rows, exit 0) and stands banked; pricing owed in the
  follow-on pass. [This fragment; amends V27-AC-6 / V27-AC-7.]
- **V27-PC-7** — shard-A census restated: 29 priced / 2 hold-by-gap
  (walk landed, pricing owed) / 4 hold-by-error-gap. Register-wide
  v27: adopt 15 / reject 16 / hold 26 / hold-by-gap 2 /
  hold-by-error-gap 11 (70 leaves). [This fragment.]
