# v2.7 delta candidate pricing — shard B completion leg (lane 14, 2026-12-03)

Completes `pricing/v27-scoring-20261203.md` (shard A leg, 725e5412):
the complementary 35 leaves of `pricing/v27-candidate-firing.json`
(68 register leaves + the 2-leaf supplement at 81967ea2 = 70), priced
on the same method — local prices on this programme's current gold,
delta weights and headlines not transferred. Data companion:
`pricing/v27-scoring-completion-20261203.json`.

**Headline: the delta's EXITED-enrichment trio does not reproduce.**
Both shard-B members price as live-book markers, not exit detectors:
**cr_gl_cds_term_v27** (the mass member) lands on ACTIVE cr specimens
at 8× its EXITED yield, and **ir_gl_zero_swap_or_v27** lands on ACTIVE
ir specimens at 2.2× its EXITED yield. The enrichment headlines
(19.2× / 17.5× / 10.9×) fall locally, as the delta's own wJ3
diagnostics foreshadowed (cr_gl_cds_term: 98 of 109 on-lock specimens
ACTIVE; ir_gl_zero_swap fp_rate 0.4). Group (1)'s one survivor is
**sh_gl_not_curr_have_or_v27**, adopted as a stratum — the strongest
nonuse form in either shard — and rejected as a hard guard, the same
split verdict shard A gave fx_curr_not_near20.

**Delivery as it stands:** shard B's re-drive
(`derivative-efts-counts-v27-b-rd3-20261204T010924Z`, azure) is
COMPLETE, exit 0, collected out-of-band and hash-verified against the
session: hits.jsonl 137,129,915 B, sha256 cf3859638079ed814…;
counts.json sha256 1681fc23… — byte-identical to the rd2 terminal
counts, the re-drive having re-walked hits on the rd2 counts face.
1,339 cells harvested (10-K / 10-Q × 2001–2025; the counts face also
carries EX-13 cells the hits walk does not harvest — the hit sets are
the priced material, identical in form to shard A), 410,704 hit rows,
hit_errors 0. Walk completeness verified per leaf: hit rows equal the
counts summed over walked cells exactly, no mismatches. Hit rows
deduped on (leaf, accession) before any intersection: 410,704 rows →
400,190 distinct pairs (10,514 duplicates removed).

**The seven-leaf tail, named on this face:** the rd3 clone predates
the leaf-flag cure, so seven leaves carry a seeded legacy
`query_error` flag (HTTP 500 on the counts face) with zero errored
cells and their counted cells un-walked — **cr_part_guar_v27,
ir_pre133_agree_v27, sh_boil_legal_deriv_v27, sh_def_non_deriv_v27,
sh_def_notional_is_v27, sh_dr_ineff_aoci_phr_v27, sh_era_sfas119_v27**.
Their recorded counts are flag-poisoned partial-form reads (28–72 of
75 cells counted), never zeros; all seven price **hold-by-error-gap**.
The run's own face holds tranche_complete false for exactly this
tail. Closing act, for those seven only: the rd4 resume already fired
at lane 02's runner seat (cured canonical harvester, seeded with
rd3's banked counts + progress; drops the legacy flags on entry,
re-counts the missing cells, walks the seven entire). The seven
price on rd4's landing; nothing else here waits on it.

**Specimen frame:** register current heads, decided states only,
accession filing-year 2001–2025 — the menu/beacon frame, rebuilt on
the grown register (6,587 decided keys). **Join: accession-exact,
dash normalization on both sides.** Frame per class: ir 5,137
(ACTIVE 1,272; EXITED 138), fx 5,145 (1,071; 96), cp 5,155
(583; 40), eq 5,129 (674; 96), cr 5,161 (304; 18). Divergent-state
accessions dropped per class: ir 28, fx 20, cp 9, eq 36, cr 4 — this
leg's accession-level drop is stricter than shard A's (6/6/5/0/0) and
the frame runs ~200/class larger on register growth; no shard-A
verdict rested on a margin the drift crosses. Class anchor pairs
recomputed on this frame (banked chain-a/chain-b hit sets): ir
P .676 / R .699 (filed .730 / .699), fx .897 / .098 (.917 / .094),
cp .528 / .113 (.553 / .113), eq .443 / .070 (.490 / .069),
cr .604 / .668 (.636 / .730) — movement ≤ .054 in P, ≤ .062 in R;
no filed verdict rests on an anchor node alone, and none moves.

**Verdict census, shard B (35): adopt 6 / reject 11 / hold 11 /
hold-by-error-gap 7.** Register total over both legs: adopt 14 /
reject 16 / hold 22 / hold-by-gap 7 / hold-by-error-gap 11 — all 70
leaves now priced or gapped with the gap named.

## Verdicts

### Group (1) — beacon-hybrid glue guards, completed

- **cr_gl_cds_term_v27 — REJECT as an EXITED detector and as a
  guard.** On-frame n=22: **16 ACTIVE / 2 EXITED / 4 INACTIVE** —
  P(EXITED) .091, R(EXITED) .111. Its cr-anchor intersection is the
  full hit set (22/22), so as a guard it kills the same 16 ACTIVE
  specimens. Terminated-CDS prose lives in live CDS users' filings —
  the T1a population-form signature, for the third time in this
  programme's pricing (cf. fx_dr_all_fwd_settled, beacon T1a). The
  wJ1 live count (437) and the delta's enrichment headline do not
  transfer; the wJ3 on-lock split (98 ACTIVE of 109) already said so.
- **ir_gl_zero_swap_or_v27 — REJECT in both uses.** On-frame n=59:
  20 ACTIVE / 9 EXITED / 30 INACTIVE — P(EXITED) .153, P(INACTIVE)
  .508. As a guard on the ir anchor (intersection n=50) it kills
  20 ACTIVE to catch 9 EXITED and 21 INACTIVE. The "no interest
  rate swap" phrases are programme-presence prose in this register,
  not exit attestations (the beacon N1a mechanism again).
- **ir_gl_no_irs_agrmt_or_v27 — REJECT as a guard.** n=22: 7 ACTIVE /
  6 EXITED / 9 INACTIVE — P(INACTIVE) .409; its ir-anchor
  intersection kills 7 ACTIVE of 18. Short of every nonuse form
  shard A held, let alone guard grade.
- **sh_gl_not_curr_have_or_v27 — ADOPT as stratum/feature; REJECT
  as a hard guard/lock.** P(INACTIVE) ir .898 / fx .921 / cp .929 /
  eq .818 / cr .976 on n≈380 per class — the strongest nonuse form
  priced in either shard, and the group's one survivor. But its
  ir-anchor intersection (n=64) still carries 24 ACTIVE specimens,
  so lock use would demote real positions; stratum-grade, not
  lock-grade — the fx_curr_not_near20 split exactly.
- The remaining shard-B nonuse forms price below the guards:
  **sh_dr_nonuse_exact_v27 ADOPT as stratum/feature (thin)** —
  P(INACTIVE) .90 ir / .95 fx / .70 cp / .95 eq / .95 cr on n=20 per
  class, and its anchor intersections kill zero ACTIVE specimens;
  **fx_nu1_no_fx_v27 HOLD** (P(INACTIVE) .794 on n=34, but 2 ACTIVE +
  5 EXITED ride it and recall is .007); **sh_nu1_no_deriv_v27 HOLD**
  (stratum in cp/eq/cr at .898/.898/.986; its ir-anchor intersection
  kills 72 ACTIVE of 117 — guard use rejected); **sh_nu1_no_hedge_v27
  HOLD** (weak stratum cp/eq/cr; ir/fx .595/.653); **sh_zone_7a_nonuse
  HOLD** (thin, n=12; ir-anchor intersection 3/3 ACTIVE);
  **ir_nu1_no_irs_v27 REJECT** (inverted: P(ACTIVE) .471 >
  P(INACTIVE) .294).

### Group (2) — NEAR window priors, completed

Shard B carries exactly one swept-width form, the NEAR-chain
**cr_gl_cds_term_v27** (credit NEAR(2) default NEAR(2) swaps
NEAR(8) terminated) — priced in group (1): the tightened NEAR(8)
window does not save it, because the failure is the population form,
not the width. No other group-(2) form stands in this shard; the
caps/floors NEAR(10) distlist pair remains shard-A-unharvested and
its S1_LOCK claim still untested.

### Group (3) — INACTIVE_KILL conjunction pairs, re-checked

All 57 blocked pairs from the shard-A companion were re-checked
against the landed set. **No pair newly stands; the priced count
stays 3 of 60.** The only pairs whose blocking leg names shard-B
material are the 12 cr pairs (f1 `v27_boil_no_anc` = boilerplate-hit
∧ ¬(sh_notional_rc ∨ ch_pos_mat)), and shard B's landing does not
cure them: the fifth boilerplate leaf (sh_boil_cap_ftt_v27) stands
shard-A-unharvested and has never landed; one landed boilerplate
leaf (sh_boil_legal_deriv_v27) is itself error-gap; and the
¬anchor leg is a full-store composite that stands in no shard of
this fire. Cr pairs 1 and 2 additionally carry never-fired f2 legs
(v27_nu2_zero, v27_aoci_roll — delta leaves absent from the firing
register). The other 45 blocked pairs name cascade-internal or
prior-store composites untouched by this landing. All 12 cr pairs
stay **hold-by-gap**, legs named in the companion.

### Definitional-burden family (named in shard A as standing here)

The family fails as a family — definitional prose lives in real
users' filings, the sh_dr_def_incl_swaps signature at full strength:

- **ir_def_swap_agree_v27 — REJECT:** P(INACTIVE) .054 (35 ACTIVE of
  37). **cr_def_cds_is_v27 — REJECT:** .143 (70 of 84).
  **fx_def_curr_is_v27 — REJECT:** .314. **eq_def_warr_is_v27 —
  REJECT:** .353 on n=17. **sh_def_deriv_glossary_v27 — REJECT:**
  .250 ir / .397 fx / .571 cp / .577 eq / .551 cr.
  **sh_def_scope_v27 — REJECT:** .353 / .471 / .612 / .561 / .682 —
  "meets the definition" prose is position-carrying prose. The two
  remaining family members (sh_def_non_deriv, sh_def_notional_is)
  are error-gap, above; the family's priced members give no reason
  to expect a different price when they land.

### Remaining leaves (priced on their own faces)

- **cp_natgas_swap_v27 — ADOPT as stratum/feature:** P(ACTIVE) .917 /
  P(usage) .972 on n=72 (66/4/2), R(usage) .112.
- **cr_cds_bought_sold_v27 — ADOPT as stratum/feature (thin):**
  12 ACTIVE / 1 EXITED / 0 INACTIVE on n=13.
- **cr_linked_v27 — ADOPT as stratum/feature:** P(ACTIVE) .823 on
  n=62.
- **eq_warr_liab_v27 — HOLD:** P(ACTIVE) .554 / P(EXITED) .105 on
  n=287 — the warrant-liability phrase splits between this
  programme's liability-classified ACTIVE population and descriptive
  prose; stratum-weak at this price.
- **eq_swap_deriv_v27 — HOLD:** P(ACTIVE) .556 on n=250 — the
  generic form dilutes. **eq_index_fut_v27 — HOLD:** .608 / usage
  .646 on n=79. **eq_prefixed_use_v27 — REJECT:** P(ACTIVE) .264 —
  the prefixed entry forms land on issuer-side prose.
- **sh_tbl_gross_net_v27 — ADOPT as ir stratum** (P(ACTIVE) .718 on
  n=142), hold in fx/cp/eq/cr. **sh_tbl_loc_bs_v27 — HOLD** (ir .577 /
  fx .460). **sh_tbl_fv_al_v27 — HOLD** (ir .603, weaker elsewhere).
- **sh_boil_trans133_v27 — HOLD as era stratum:** P(INACTIVE)
  .590 ir / .683 fx / .867 cp / .798 eq / .860 cr on n≈890 — era
  conditioning only. **sh_era_asu2017_12_v27 — HOLD as era stratum**
  (post-2017 habitat marker; ir P(ACTIVE) .636 on n≈132).

## Leaf price table (shard B)

Target = the state the leaf's role aims at; P/R against that state on
the leaf's own class (shared leaves: per class in the companion).

| leaf | role → target | on-frame n | A / E / I | P | R | verdict |
|---|---|---|---|---|---|---|
| cp_natgas_swap_v27 | inst → ACTIVE | 72 | 66 / 4 / 2 | .917 | .113 | adopt |
| cr_cds_bought_sold_v27 | inst → ACTIVE | 13 | 12 / 1 / 0 | .923 | .039 | adopt (thin) |
| cr_linked_v27 | inst → ACTIVE | 62 | 51 / 0 / 11 | .823 | .168 | adopt |
| cr_def_cds_is_v27 | def_burden → INACTIVE | 84 | 70 / 2 / 12 | .143 | .002 | reject |
| cr_gl_cds_term_v27 | exit → EXITED | 22 | 16 / 2 / 4 | .091 | .111 | reject |
| eq_def_warr_is_v27 | def_burden → INACTIVE | 17 | 9 / 2 / 6 | .353 | .001 | reject |
| eq_index_fut_v27 | inst → ACTIVE | 79 | 48 / 3 / 28 | .608 | .071 | hold |
| eq_prefixed_use_v27 | inst → ACTIVE | 53 | 14 / 5 / 34 | .264 | .021 | reject |
| eq_swap_deriv_v27 | inst → ACTIVE | 250 | 139 / 9 / 102 | .556 | .206 | hold |
| eq_warr_liab_v27 | inst → ACTIVE | 287 | 159 / 30 / 98 | .554 | .236 | hold |
| fx_def_curr_is_v27 | def_burden → INACTIVE | 51 | 35 / 0 / 16 | .314 | .004 | reject |
| fx_nu1_no_fx_v27 | nonuse → INACTIVE | 34 | 2 / 5 / 27 | .794 | .007 | hold |
| ir_def_swap_agree_v27 | def_burden → INACTIVE | 37 | 35 / 0 / 2 | .054 | .001 | reject |
| ir_gl_no_irs_agrmt_or_v27 | nonuse → INACTIVE | 22 | 7 / 6 / 9 | .409 | .002 | reject (as guard) |
| ir_gl_zero_swap_or_v27 | exit → EXITED | 59 | 20 / 9 / 30 | .153 | .065 | reject |
| ir_nu1_no_irs_v27 | nonuse → INACTIVE | 17 | 8 / 4 / 5 | .294 | .001 | reject |

Shared leaves priced per class in the companion: sh_gl_not_curr_have_or
(adopt, stratum; lock rejected), sh_dr_nonuse_exact (adopt, thin),
sh_tbl_gross_net (adopt ir / hold elsewhere), sh_boil_trans133 /
sh_era_asu2017_12 / sh_nu1_no_deriv / sh_nu1_no_hedge / sh_tbl_fv_al /
sh_tbl_loc_bs / sh_zone_7a_nonuse (hold), sh_def_deriv_glossary /
sh_def_scope (reject). Error-gap (7): cr_part_guar, ir_pre133_agree,
sh_boil_legal_deriv, sh_def_non_deriv, sh_def_notional_is,
sh_dr_ineff_aoci_phr, sh_era_sfas119 — hold-by-error-gap, rd4 closing
act named above.

## Gaps — what still stands open after this leg

- **The seven error-gap leaves** price on the rd4 landing (above).
- **Shard A's residue rides the v27-a rd3 landing, not this one:**
  6 unharvested (incl. sh_boil_cap_ftt and the caps/floors NEAR(10)
  pair), 4 error-gap, and sh_gl_had_no_deriv's full-frame price.
- **Conjunction pairs:** 57 of 60 stay blocked on cascade-internal or
  never-fired legs; no re-fire of this register cures them — the
  blocking forms are not leaves of it.
- **cp_corn_fut_near3_v27:** confirmed absent from the firing
  register's 70 leaves — never fired, no price owed, as shard A
  recorded.

**Where local prices displace the delta's headlines:** the
EXITED-enrichment members standing in shard B both invert locally
(cr_gl_cds_term's mass is ACTIVE mass; ir_gl_zero_swap's anchor
intersection kills ACTIVE at 2.2× its EXITED catch); the
definitional-burden family fails entire where priced; and group
(1)'s yield from both shards is two stratum-grade nonuse forms
(sh_gl_not_curr_have_or here, fx_curr_not stratum in shard A) and no
lock-grade guard anywhere.
