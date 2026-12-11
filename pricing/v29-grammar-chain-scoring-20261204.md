# v2.9 grammar-chain pricing — the 30 fired leaves priced as chains (lane 14, 2026-12-04)

Register scored: `pricing/v29-grammar-chain-firing.json` (fc721061) —
the v2.9 delta's 30 grammar-chain leaves (shared 10 / fx 8 / eq 5 /
cp 4 / ir 3 by live-register class; 20 compiler-emitted, 10
`build_leaves.py` literals), fired entire by lane 02 (counts
`derivative-efts-counts-v29gc-20261204T121532Z`, hits
`derivative-efts-hits-v29gc-20261204T125827Z` + the datesplit cure
`derivative-efts-hits-v29gc-datesplit-20261204T165127Z`). This is
leg 1 of the v2.9 delta mining commission: the leaves' own hit-set
prices, which the guard-fixes fragment (`c4b06ca4`) deferred to on
its face. Data companion:
`pricing/v29-grammar-chain-scoring-20261204.json`.

**Findings first.** (1) **The guard-fixes leg-A adoption does not
survive its own supersession term.** `v29_ir_s1_demote`'s
no-swaps-outstanding leg was adopted (V29-1) on a form census
(INACTIVE 91.9%, n=1,193) with the term that the two gc leaves'
hit-set price supersedes it if it moves. It moves: on hit sets the
chains price ir **P(nonuse) .600 (tight) / .640 (medium), with
P(ACTIVE) .350 / .440** — a hard demote on either chain
false-demotes a third to two-fifths of its firings. The chains are
rejected as the demote trigger; what survives is an EXITED
enrichment (state price: P(EXITED) .250/.200, R(EXITED) .072
against the ir EXITED base rate .025). (2) **Both remaining
exited-signal pairs invert.** `swaps were terminated` prices ir
P(ACTIVE) .765/.746 against P(EXITED) .104/.100 — termination
vocabulary is the live-book maturity form, the guard-fixes leg-B
finding reproduced on hit sets; `forward contracts settled` prices
fx P(ACTIVE) .588/.570 against P(EXITED) .044/.049. All four
chains are rejected as exited signals. (3) **Six chains adopt** —
the fx currency-hedges-fair pair (P(ACTIVE) .840/.831) and the cp
crude/natgas swap chains (P(ACTIVE) .874–.927); for the cp chains
the guard-fixes form census (usage 94.3%) reproduces on hit sets.
(4) **Tier tightening is a true successive intersection and buys
nothing on-frame:** in all eight tight/medium pairs the tight set
is contained in the medium set on every decided specimen
(T∩M prices identical to T), so the tight tier is a strict subset
whose removal of the medium-only mass moves no price — the medium
tier is the earning form of each pair. (5) **The ir exit stack
inverts its legs** (combinations below): unioning the two
exited-signal legs prices P(ACTIVE) .669 / P(nonuse) .331, worse
for the demote purpose than the no-swaps leg alone — the stack
buys EXITED recall (.072 → .137) with ACTIVE mass. (6) Census:
**adopt 6 / reject 8 / hold 16** of 30.

**The union, as it stands.** The main hits file (610,941 lines)
carries three cells that died mid-pagination on EFTS HTTP 500;
their rows are superseded by the datesplit cure (4,004 lines),
filtered on (leaf, form, year cell) for exactly:
`gc_fx_curr_fwd_contr_t | 10-K | 2018` (800 main rows dropped;
datesplit 1,094 = the counts cell exact),
`gc_fx_curr_hedg_fair_m | 10-Q | 2014` (400 dropped; 934 exact),
`gc3_eq_deriv_liab_fv | 10-Q | 2012` (1,900 dropped; 1,976
exact). Union = 610,941 − 3,100 + 4,004 = **611,845 rows = the
counts grand total**, verified per leaf and in total.
Pagination-overlap duplicates stand in both files (103 main, 1
datesplit); dedupe on (leaf, accession:document) before joining
drops 104, leaving 611,741 deduped hit rows. The delta's per-leaf
10-year estimates (53–1,577) understate the local counts
(1,283–89,904) by an order of magnitude or more — different corpus
and window; as the firing register's note carries, its weights do
not transfer and no price here rests on them.

**Specimen frame:** register heads on a stable
`register/knowns.csv` snapshot (sha256 24b30e2b…; 43,769 data
rows; copy hash equal to the live file at copy time), heads the
last row per (cik, fiscal_year, risk_class), cross-checked
against the store's `current_state` view read minutes later:
**28,137 decided key-cells compared, 0 disagreements**. Decided
states only, fiscal_year 2001–2025. **Join: accession-exact, with
dash normalization on both sides.** Frame per class: ir 5,628
decided cells (ACTIVE 1,309 / EXITED 139 / INACTIVE 4,024
accessions of record), fx 5,629 (1,114 / 110 / 4,247), cp 5,627
(586 / 43 / 4,843), eq 5,629 (736 / 117 / 4,621), cr 5,624
(321 / 19 / 5,129); divergent-state accessions dropped per class:
ir 1, fx 3, cp/eq/cr 0. Usage base rates on the frame: ir .265 /
fx .224 / cp .115 / eq .156 / cr .062. On-frame specimens per leaf
run n=18 to n=1,059 — the decided annual accessions of record are
a thin slice of the leaves' document populations, as in every
fragment of this family; prices are stated on the specimens that
land, never extrapolated to the counts.

**The chain form.** Each leaf is a bare-token NEAR chain (one
leaf, `gc_phr_eq_downrnd`, is an AND of three quoted phrases); its
links are the consecutive token pairs at their compiled widths,
carried per leaf in the companion. Per the standing chain form
(`pricing/instrument-menu-family.md`) and §7 stacking (owner
direction 2026-12-04, SPEC §7 at 5f085cd21), **the combination is
the priced unit**: the full chain conjunction, priced per class ×
era, legs carried. Two prices are kept throughout and never
pooled: the **class price** — P(usage) under the leaf's fired
class (the compiler class read beside it where the two diverge) —
and the **state price** — the ACTIVE / EXITED / INACTIVE split on
the same specimens, which is what guard and demote consumptions
read. Singly-priced leaves below are leg prices, not derivations.

## Verdicts by family

### ir chains (8 leaves)

- **gc_act_we_ent_swap_t / _m — HOLD as ir stratum (both tiers).**
  The family's strongest ir leg: t P(ACTIVE) .725 / P(usage) .794,
  R(usage) .239 (n=436); m .721 / .785, R .270 (n=498); era usage
  .867 / .775 / .722 (m). Class-pure — next class fx P(usage)
  .375. Below adoption purity, so no adoption; the register class
  (ir) stands over the compiler's (shared) on the cross-class
  readings, which are not close.
- **gc_ir_no_swaps_outst_t / _m — REJECT as the
  `v29_ir_s1_demote` trigger; HOLD as EXITED-enriched stratum.**
  Finding (1) above. The misfire mode the guard-fixes fragment
  named on the census (swap-specific absence over caps/IRLC/
  embedded ACTIVE legs, 4.9% of the census population) is the
  dominant term on hit sets, not a tail: P(ACTIVE) .350/.440.
  What the chains do carry is exit mass: they capture 7.2% of all
  ir EXITED specimens (R(EXITED) .072, both tiers) at P(EXITED)
  .250/.200 — an enrichment stratum for combination use, not a
  hard seat. Register class shared, compiler class ir: the ir
  reading governs (the demote is ir-coded), and the cross-class
  readings (fx P(usage) .475/.480, cp .275/.280) confirm the form
  is not an ir non-use lock in any case.
- **gc_pas_swaps_term_t / _m — REJECT as exited signal (both
  tiers).** Finding (2). In ir the chains are live-book forms:
  P(usage) .870/.846, era-stable; their EXITED share (.104/.100)
  is enriched over base (.025) but the ACTIVE mass is seven times
  it. As usage legs they duplicate `we entered swap` at lower
  precision and are not held separately.
- **gc_sh_rem_notional_m — HOLD as ir stratum.** The
  partial-guard leg prices as a live-book anchor in ir only:
  P(usage) .880 / P(ACTIVE) .840 (n=50), era-stable .79–.93;
  cross-class P(usage) .34–.54. Single tier, no tight pair — a
  combination leg, not a standalone guard.
- **gc2_ir_fwd_start_ir — HOLD as ir stratum.** P(usage) .805 /
  P(ACTIVE) .754 (n=118): forward-starting rate swaps, a genuine
  usage form at leg strength.

### fx chains (8 leaves)

- **gc_fx_curr_hedg_fair_t / _m — ADOPT as fx stratum (both
  tiers).** t P(ACTIVE) .840 / P(usage) .857, R(usage) .215
  (n=307); m .831 / .854, R .264 (n=378); era-stable (usage
  .82–.90 across the three eras, m). The tight tier is the
  precision form, the medium the recall form; both clear the
  adoption bar the family's adopted strata clear.
- **gc_fx_curr_fwd_contr_t / _m — HOLD as fx leg (both tiers).**
  The bare currency-forward-contracts chain is the family's fx
  recall carrier: P(usage) .660/.659 at n=978/1,059, R(usage)
  .527/.570 — over half the frame's fx usage specimens carry it —
  but a third of its population is INACTIVE (programme and policy
  prose), so it prices as a leg. Era decay .769 → .621/.625.
- **gc_fx_fwd_contr_sett_t / _m — REJECT as exited signal (both
  tiers).** Finding (2): fx P(EXITED) .044/.049 against P(ACTIVE)
  .588/.570.
- **gc2_fx_fwd_econ_hdg — HOLD as fx leg.** P(usage) .608 (n=79):
  economic-hedge prose is policy-diluted.
- **gc2_fx_emb_deriv_fx — HOLD as fx leg.** P(usage) .709 /
  P(ACTIVE) .688 (n=189): embedded-derivative prose in an FX
  context, usage-leaning at leg strength.

### cp chains (4 leaves) — all ADOPT as cp stratum

- **gc_cp_crude_swap_t** P(ACTIVE) .927 (n=41); **_m** .920
  (n=50). **gc_cp_natgas_swap_t** P(usage) .952 / P(ACTIVE) .921
  (n=63); **_m** .916 / .874 (n=95), R(usage) .138. The
  guard-fixes form census for these forms (usage 94.3%, n=158)
  reproduces on hit sets at .92–.95. Two named reservations, both
  on the face: the on-frame support is thin (n=41–95 per leaf —
  the forms' populations live mostly off the decided frame), and
  adoption here is the leaves' stratum price only — the
  `v29_cp_s0_rescue` rule leg that codes the two _m chains stands
  **rejected** (V29-7) on its own elim-population specimen reads,
  a different population from the leaves' general one, and this
  adoption does not disturb it.

### eq chains and the warrant-liability complex (8 leaves read under eq: 5 fired eq, 3 fired shared)

- **gc_eq_warr_acct_liab_m — HOLD as eq leg.** eq P(usage) .705 /
  P(ACTIVE) .654 (n=78), and class-pure: every other class reads
  P(INACTIVE) .936–1.000 on the same specimens. Compiler class eq
  stands over register class shared. It is the warrant-liability
  stack's precision leg (below).
- **gc_eq_warr_not_idx_m — HOLD as eq leg.** P(usage) .771 /
  P(ACTIVE) .657 / P(EXITED) .114 (n=35, thin): the
  not-indexed-to-own-stock liability-classification form.
- **gc_phr_eq_downrnd — HOLD as eq leg (thin).** The family's one
  non-NEAR leaf prices class-pure: eq P(ACTIVE) .722 at n=18 and
  zero usage specimens in all four other classes. The
  down-round/derivative-liability/ASC 815-40 conjunction is exact
  but its on-frame mass is too thin to adopt.
- **gc2_eq_emb_conv_bif — REJECT as eq positive.** Inverts: eq
  P(usage) .357 / P(INACTIVE) .643 (n=28). The population is
  issuer-side bifurcation prose — bifurcated conversion options
  in the filers' own converts (R-B7's issuer side), not held eq
  positions; the register's 21175-form specimen (options embedded
  in convertibles *held as investments*) is the opposite side of
  the instrument and this chain does not separate them.
- **gc3_eq_stk_idx_fut — HOLD as eq leg.** P(usage) .658 /
  P(ACTIVE) .605 (n=76): held stock-index futures (the
  separate-account / insurer-book form, CNA's specimen class).
- **gc3_eq_warr_fv_chg — HOLD as eq stratum.** P(usage) .567
  (n=448), R(usage) .298 — the warrant stack's recall leg.
- **gc3_eq_warr_fv_liab — HOLD as eq stratum.** P(usage) .716 /
  P(EXITED) .142 (n=232). Era form is the finding: P(usage) .200
  in 2001–2008 (n=10) against .735 (2009–2016) and .743
  (2017–2025) — the warrant-liability fair-value caption is a
  post-2008 form, and its pooled price is carried by the later
  eras.
- **gc3_eq_deriv_liab_fv — HOLD as eq stratum.** Its best reading
  is eq (P(usage) .400, n=555, R(usage) .260) but the caption is
  class-diffuse — cr R(usage) .221 and cp .202 on the same
  specimens — and era-decaying (.53 / .41 / .35). A recall
  stratum, not a class form; register class shared stands (no
  compiler class was carried, and no single class's reading
  earns reassignment).

### Shared forms (2 remaining leaves)

- **gc2_sh_not_hold_deriv — HOLD as shared non-use stratum.**
  The delta's `positive` role is a mislabel: "does not hold
  derivative" is a non-use attestation, and it prices as one —
  P(INACTIVE) ir .639 / fx .637 / cp .854 / eq .825 / cr .961 at
  n≈280 per class. Not lock-grade in ir/fx, where roughly a third
  of its population stands ACTIVE on other legs: the sentence is
  class-scoped absence prose ("does not hold derivative
  *instruments in this category*…"), and the register's other
  classes for the same keys carry the use. A stratum for
  combination use, never a hard seat.
- **gc2_eq_nolong_recl_eq — REJECT as eq state signal.** A coin
  flip in its own class (eq P(ACTIVE) .444 / P(nonuse) .555,
  n=63), and the sentence is not class-bound: its ir reading is
  P(usage) .730 — "no longer a derivative liability" reclass
  prose appears in filings whose ir books are live. Register
  class shared stands; no class earns the form.

## Combinations priced (legs carried)

- **Tier intersections (8 pairs).** Successive intersections
  over accession sets: counts total → medium pairs → tight pairs.
  On every decided specimen the tight set is contained in the
  medium set (T∩M = T in price, all 8 pairs); off-frame the
  containment holds save ≤17 pairs in three families (we_ent 6,
  curr_fwd_contr 17, curr_hedg_fair 3). Tightening therefore
  removes mass without moving any price — per pair, the medium
  tier is the earning form and the tight tier's price is the
  medium price read on a subset. No inversion in any pair.
- **STACK_ir_exit_nonuse** (no_swaps_outst {t,m} ∪ swaps_term
  {t,m}, ir): pairs 10,643; n=166 — A 111 / E 19 / I 36,
  **P(ACTIVE) .669 / P(nonuse) .331, R(EXITED) .137**. The
  combination **inverts its legs' reading for the demote
  purpose**: the no-swaps leg alone prices P(nonuse) .640; the
  stack, dominated by the live-book swaps_term leg, is an
  ACTIVE-majority set. Stacking two exited-signal chains does
  not compound exit evidence here because the legs are not the
  same signal — one attests absence, the other narrates
  maturities. Recorded as the family's §7 caution: arity is
  evidence-determined, and this stack's evidence runs the other
  way.
- **STACK_fx_fn_rescue** (curr_hedg_fair {t,m} ∪ curr_fwd_contr
  {t,m}, fx): pairs 95,701; n=1,195 — P(usage) .668, R(usage)
  .652. The union is the fx recall form; its precision is the
  hedg_fair leg's (.854) diluted by the curr_fwd leg's (.659) —
  legs carried, the stack priced as a recall instrument only.
- **STACK_cp_s0_rescue_legs_m** (crude_m ∪ natgas_m, cp): pairs
  11,771; n=113 — P(usage) .894 / P(ACTIVE) .858, R(usage) .161.
  The coded rescue legs' union price; the all-tier union prices
  identical (the tight tiers add no on-frame specimens). The
  V29-7 reservation above applies to the stack as to the legs.
- **STACK_eq_warrant_liability** (warr_fv_chg ∪ warr_fv_liab ∪
  warr_acct_liab_m ∪ deriv_liab_fv, eq): pairs 83,957; n=880 —
  P(usage) .425, R(usage) .438. The stack prices **below its
  precision legs** (acct_liab .705, fv_liab .716): the diffuse
  deriv_liab_fv caption leg contributes 53,031 of the union's
  pairs and dilutes the combination to a recall instrument. The
  narrow stack (without acct_liab) prices the same (.425) — the
  acct_liab leg adds only 17 specimens to it and moves no price.
  Legs carried; no pooled verdict rests on the stack.

## Compiler-class divergences

Three leaves carry one (firing register, note): the register
class governs the fire; the compiler class is read beside it, and
in all three cases the readings settle the divergence.
`gc_ir_no_swaps_outst_{t,m}` (register shared / compiler ir):
priced under ir above — the ir reading is the operative one and
it rejects the trigger use. `gc_act_we_ent_swap_{t,m}` (register
ir / compiler shared): the register class stands — ir P(usage)
.785–.794 against fx .375 and below elsewhere; the compiler's
shared reading is not supported. `gc_eq_warr_acct_liab_m`
(register shared / compiler eq): the compiler class stands — eq
is the only class whose reading is usage-bearing (.705 against
≤.064 elsewhere).

## Census

30 leaves priced entire: **adopt 6 / reject 8 / hold 16**.
Adopted: the fx curr_hedg_fair pair and the four cp swap chains.
Rejected: the no-swaps pair (as demote trigger — primary
verdict; stratum hold carried), the swaps_term pair, the
fwd_contr_sett pair, gc2_eq_nolong_recl_eq, gc2_eq_emb_conv_bif.
Held: the remaining 16 as strata and legs. Split verdicts are
counted by their primary verdict, as in the v27 fragments. No
leaf stands unpriced and none is held by gap — the fire was
complete on both phases and the union verifies exact.

## Checklist lines for lane 13

- V29-9 | adopted | `gc_fx_curr_hedg_fair_t_v29` + `gc_fx_curr_hedg_fair_m_v29` — fx fn_rescue chains adopted as fx stratum | local hit-set price: t P(ACTIVE) .840 / P(usage) .857, R(usage) .215 (n=307); m .831 / .854, R .264 (n=378); era-stable .82–.90 | basis: register snapshot 24b30e2b…, cross-checked exact (28,137 cells, 0 disagreements) | intent: usage realization | era: all | src: v29-grammar-chain-firing.json (fc721061); this fragment
- V29-10 | adopted | `gc_cp_crude_swap_{t,m}_v29` + `gc_cp_natgas_swap_{t,m}_v29` — cp fn_rescue chains adopted as cp stratum; coded-legs union STACK_cp_s0_rescue_legs_m P(usage) .894 / P(ACTIVE) .858 (n=113) | local hit-set price: P(ACTIVE) .874–.927 per leaf (n=41–95); the c4b06ca4 form census (usage 94.3%) reproduces | basis: snapshot 24b30e2b… | intent: usage realization | era: all | src: fc721061; this fragment — adoption is the leaves' stratum price only; V29-7's rescue-rule rejection stands undisturbed on its elim-population reads
- V29-11 | rejected (as trigger) | `gc_ir_no_swaps_outst_t_v29` + `gc_ir_no_swaps_outst_m_v29` as the `v29_ir_s1_demote` trigger — REJECTED at hit-set price; held as EXITED-enriched stratum (P(EXITED) .250/.200, R(EXITED) .072) | local hit-set price: ir P(nonuse) .600/.640 with P(ACTIVE) .350/.440 (n=40/50), against the form census INACTIVE .919 (n=1,193) | basis: snapshot 24b30e2b… | intent: non-use attestation | era: all | src: fc721061; this fragment — **supersedes the leaf-price basis of V29-1** under c4b06ca4's own supersession term (the demote leg's adoption rested on the form census; its leaf price has landed and fails demote grade)
- V29-12 | rejected | `gc_pas_swaps_term_t_v29` + `gc_pas_swaps_term_m_v29` as exited signal — termination vocabulary is the live-book maturity form | local hit-set price: ir P(ACTIVE) .765/.746, P(EXITED) .104/.100 (n=115/130), era-stable | basis: snapshot 24b30e2b… | intent: state transition | era: all | src: fc721061; this fragment (reproduces V29-2's leg-B finding on hit sets)
- V29-13 | rejected | `gc_fx_fwd_contr_sett_t_v29` + `gc_fx_fwd_contr_sett_m_v29` as exited signal — settled-forward prose is routine in live fx programmes | local hit-set price: fx P(ACTIVE) .588/.570, P(EXITED) .044/.049 (n=204/263) | basis: snapshot 24b30e2b… | intent: state transition | era: all | src: fc721061; this fragment
- V29-14 | rejected | `gc2_eq_nolong_recl_eq_v29` as eq state signal (eq P(ACTIVE) .444 / P(nonuse) .555, n=63; ir reading P(usage) .730 — not class-bound); `gc2_eq_emb_conv_bif_v29` as eq positive (eq P(usage) .357 / P(INACTIVE) .643, n=28 — issuer-side bifurcation prose, R-B7) | basis: snapshot 24b30e2b… | intent: state transition / usage realization | era: all | src: fc721061; this fragment
- V29-15 | hold | ir legs held as strata: `gc_act_we_ent_swap_{t,m}` (P(usage) .794/.785, R .239/.270 — register ir over compiler shared), `gc2_ir_fwd_start_ir` (.805, n=118), `gc_sh_rem_notional_m` (ir live-book anchor .880, n=50; cross-class diffuse) | basis: snapshot 24b30e2b… | intent: usage realization | era: all | src: fc721061; this fragment
- V29-16 | hold | fx legs held: `gc_fx_curr_fwd_contr_{t,m}` (P(usage) .660/.659, R(usage) .527/.570 — the fx recall carrier), `gc2_fx_emb_deriv_fx` (.709, n=189), `gc2_fx_fwd_econ_hdg` (.608, n=79) | basis: snapshot 24b30e2b… | intent: usage realization | era: all (curr_fwd era decay .769→.62) | src: fc721061; this fragment
- V29-17 | hold | eq legs and stack held: `gc_eq_warr_acct_liab_m` (eq .705, class-pure — compiler eq over register shared), `gc3_eq_warr_fv_liab` (.716; post-2008 form), `gc3_eq_warr_fv_chg` (.567, R .298), `gc_eq_warr_not_idx_m` (.771, n=35), `gc_phr_eq_downrnd` (.722 ACTIVE, n=18, class-pure), `gc3_eq_stk_idx_fut` (.658), `gc3_eq_deriv_liab_fv` (eq .400, class-diffuse, era-decaying); STACK_eq_warrant_liability P(usage) .425 / R .438 (n=880) — a recall instrument priced below its precision legs, legs carried | basis: snapshot 24b30e2b… | intent: usage realization | era: all (fv_liab 2009+) | src: fc721061; this fragment
- V29-18 | hold | `gc2_sh_not_hold_deriv_v29` — shared non-use stratum (the delta's positive role is a mislabel): P(INACTIVE) ir .639 / fx .637 / cp .854 / eq .825 / cr .961 (n≈280/class); not lock-grade in ir/fx | basis: snapshot 24b30e2b… | intent: non-use attestation | era: all | src: fc721061; this fragment
- V29-19 | combination | STACK_ir_exit_nonuse INVERTS its legs for the demote purpose: stack P(ACTIVE) .669 / P(nonuse) .331 / R(EXITED) .137 (n=166) against the no-swaps leg's P(nonuse) .640 — the two exited-signal legs are not the same signal (absence attestation vs maturity narration); tier intersections in all 8 pairs are true successive intersections with T∩M = T on-frame (tightening moves no price; the medium tier is each pair's earning form) | basis: snapshot 24b30e2b… | intent: guard-fence | era: all | src: fc721061; this fragment
- V29-20 | census | v29 grammar-chain family priced entire: 30 leaves — adopt 6 / reject 8 / hold 16 (split verdicts counted by primary verdict); union verified exact (610,941 − 3,100 superseded + 4,004 datesplit = 611,845 = counts grand total; 104 pagination duplicates deduped); frame cross-checked exact against current_state (28,137 cells, 0 disagreements); no leaf held by gap | basis: snapshot 24b30e2b… | intent: — | era: 2001–2025 | src: fc721061; this fragment + companion JSON
