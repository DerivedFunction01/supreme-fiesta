# v3.0 candidate pricing — the 27 `_v30` leaves and decisions D1–D7, priced as claims on current gold

Item 1 re-audit, the v3.0 delta's candidate claims (intake
676f1fb07). Nothing is adopted from the delta: every leaf and
every decision is priced here against current gold, and
delta-sourced verdicts are named as such. Assembly: the three
terminal-collected hits shards of the commissioned fire —
exited `derivative-efts-hits-v30-exited-az-20261205T010552Z`
(hits.jsonl 35,766,037 B, sha256 03549539…, 105,983 lines =
hits_stored exact), eq
`derivative-efts-hits-v30-eq-az-20261205T010555Z`
(88,980,475 B, sha256 2201615c…, 265,575 lines), irfxcp
`derivative-efts-hits-v30-irfxcp-az-20261205T002612Z`
(66,883,428 B, sha256 f1b4239f…, 198,177 lines); zero error
cells, zero gte cells, tranche_complete True on all three
walks (all verified first-hand at this seat). Counts of
record: eq c1434c60… and irfxcp f037e271…, byte-identical in
the hits dirs and the counts runs; the exited hits-dir
counts (0958a231…) differ in bytes from the rd2 counts of
record (12643da8…) while per-leaf walk-basis totals agree on
all seven leaves and on the shard total — a form divergence,
named, no price rests on it. Instrument: the 27 leaves in
their asserted roles (18 positive, 7 closing_exited,
2 boil_burden), priced per leaf against the class its claim
addresses — the 13 audit-EQ leaves against gold eq (8 of the
13 carry register risk_class **shared**, named on the face),
the IR/FX/CP leaves against their register classes, the 7
closure leaves against all five classes. Bar: current gold —
lane 13's key-cells `scratch/lane13-gold-cells-20261204-1633.csv`,
sha256 8f198764…, 37,850 cells (7,570 keys × 5 classes);
`register/knowns.csv` sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns heads on 37,849 of
37,850 cells (one disagreement, 1045942_2009 eq: gold
ACTIVE_YE, knowns head INACTIVE; knowns is live past the
16:33 stamp and the stamped extract governs). Join
accession-exact with dash normalization on both sides;
dedupe on (leaf, accession:document) — 569,735 rows,
569,617 distinct pairs (118 pagination duplicates removed);
no divergent multi-key accession touches any priced set in
any class (0 dropped). Era bands are accession-year bands:
E1 pre-2008, E2 2008–2015, E3 2016+. Frame populations:
ir INACTIVE 5,455 / ACTIVE_YE 1,932 / EXITED_YE 183;
fx 5,836 / 1,597 / 137; cp 6,514 / 994 / 62;
cr 7,193 / 358 / 19; eq 6,517 / 912 / 141.

**Chained-NEAR standing (on the face, once).** 16 of the 27
leaves are chained-NEAR expressions (3+ operands, successive
NEAR(n)): the seven EQ chains `v30_eq_warr_der_fv_v30`,
`v30_eq_warr_bs_mod_v30`, `v30_eq_warr_lvl3_fv_v30`,
`v30_eq_conv_bif_der_v30`, `v30_eq_warr_apic_v30`,
`v30p2_eq_trs_v30`, `v30p2_eq_swp_defcomp_v30`; the five
IR/FX chains `v30_ir_cap_swp_v30`, `v30_ir_cap_col_swp_v30`,
`v30_ir_fwd_ir_swp_v30`, `v30_ir_fix_by_swp_v30`,
`v30_fx_curr_opts_v30`; the four closure chains
`v30_ex_no_deriv_out_v30`, `v30_ex_no_warr_out_v30`,
`v30p2_ex_no_swp_out_v30`, `v30p2_ex_no_fwd_out_v30`. Each
such leaf's price below is a **link price** under the §7
labelling rule — the chain evaluated exactly as written
(adjacent-pair chaining, in order, per-hop bounds), which is
the only composition lane 11's plausibility control cleared
on the no-position control (all 16 fire 0 on arm A). No
weaker composition of any chain's operand set was evaluated
or is priced.

**Adoption bar (stated once).** A leaf adopts when its
claim's headline price reaches the family's standing
adoption grade — ≳ .84 pooled, era-stable with no era
majority against the claim, on n ≥ 30 on-frame specimens
(the lowest adopted stratum in this family prices
.840/.857). A claim at or below .50 pooled is rejected (the
majority of its firings contradict it, or it is a coin
flip); between the two it holds as a leg or stratum price.

## Findings

- **No `_v30` leaf adopts on current gold. Census:
  adopt 0 / hold 14 / reject 13 of 27.** The family's
  strongest leaf, `v30_ir_fwd_ir_swp_v30`, prices ir
  P(ACTIVE) .764 era-stable — a genuine leg, below the
  adoption grade every adopted stratum in this programme
  clears. The delta decided these leaves on its own
  N = 4,378 corpus; on the full register none carries its
  asserted role at grade.
- **The expectation basis fails on every leaf.** Counted
  totals against the register `est_hits_10yr` run ×18.2
  (`v30p2_eq_warr_mark_v30`) to ×111.6
  (`v30_ir_cap_col_swp_v30`) — grid total 569,735 counted
  against 19,040 expected (×29.9). The 10-year expectation
  does not survive contact with the 25-year grid on any
  leaf; every price below is computed on the fired sets,
  never on the estimates.
- **D1 `v30_s1_closure_nb_demote` FALLS on all three
  legs.** Its asserted basis — the no-swaps-outstanding
  form at 91.9% INACTIVE — reproduces nowhere: leg A as
  coded prices ir P(INACTIVE) **.333** with leak .474
  (n=57); leg B prices non-ACTIVE .544 (ir) / .541 (fx) /
  .668 (cp) with pre-2008 leaks of .73 (ir) and .65 (fx);
  leg C, the demote's best leg, prices eq P(non-ACTIVE)
  .815 with an .185 leak (n=670). The 91.9% figure states
  no population anywhere in the delta, and the form's
  priced population is not it.
- **The closure family fails as EXITED detectors entire**
  (cross-reference X2). Every one of the 7 leaves prices
  P(EXITED_YE) ≤ .20 in every class, and the termination /
  settlement forms invert in ir: `v30p2_ex_hdg_term_v30`
  leaks .789 in ir (era-stable), `v30p2_ex_swp_term2_v30`
  .651, `v30p2_ex_der_sett_v30` .530. This is the standing
  conviction's population reproduced on the new forms —
  `sh_lc_no_longer_prob` was rejected as an EXITED detector
  at pooled P(EXITED) .022 (7b86a012), and termination
  vocabulary was convicted as the live-book maturity form
  in the grammar-chain pricing (2486e272). Two leaves hold
  as non-use strata (`v30_ex_no_warr_out_v30`,
  `v30p2_ex_no_fwd_out_v30`); none holds as an exit
  instrument.
- **D6 `v30_eq_asc815_s0_rescue` FALLS as coded.** The
  rescued population after both coded exclusions prices eq
  P(ACTIVE) **.541** (n=464: 251 ACTIVE / 190 INACTIVE /
  23 EXITED) — barely majority-ACTIVE, against the
  liability-warrant form the audit asserts. The APIC
  exclusion works against the rescue on overlap: it removes
  148 keys of which 92 are ACTIVE, moving the pooled price
  .566 → .549 (the mixed books carry both liability
  warrants and APIC warrant prose). Two inclusion legs hold
  as eq strata at leg prices (der_fv .689, warrs_liabs
  .627); one coded leg is below coin-flip (conv_deriv
  .470); one coded leg (eq_inst_asr) has no local price at
  all.
- **D2 FALLS, D3 is UNPRICEABLE-AS-ASSERTED, D4 and D5
  STAND, D7 STANDS** — per-decision bases in the Decisions
  section. D5's stand is the convergence at X4: the drop of
  `v29_cp_s0_rescue` is this seat's own priced disposition
  (c4b06ca4, both legs rejected at 94.3% of decided firings
  on live books). D7's stand is a consistency verdict: the
  register's own frame carries the dedesignated flag on
  98 ACTIVE_YE cells and 12 EXITED_YE cells, none on
  INACTIVE — the retention is R-B6's and R-D2's standing
  construction, not a delta novelty.

## Per-leaf prices — EQ group (priced against gold eq)

Frame eq: 912 ACTIVE_YE / 141 EXITED_YE / 6,517 INACTIVE
keys. FP specimens for an ACTIVE claim are fired keys whose
gold eq state is not ACTIVE_YE.

### v30_eq_warr_der_fv_v30 — `warrants NEAR(4) derivative NEAR(4) fair NEAR(2) value` [chain]

22,748 counted (×21.0 the estimate); 222 on-frame.
P(ACTIVE) **.689**, P(INACTIVE) .239, P(EXITED) .072;
recall .168 of all gold eq ACTIVE keys. Era P(ACTIVE):
E1 .750 (n=4, thin) / E2 .728 / E3 .652 — mild decay, no era
against. FP specimens: 1006614_2000, 1014052_2018,
1029744_2017, 1082733_2016, 1083743_2012, 1086745_2014,
1103021_2016, 1109546_2014 (69 FP keys) — the
warrant-derivative-fair-value caption rides in the notes of
filers whose eq book is issuer-side or held in another
class; 1014052_2018's own eq evidence is its derivative
liability captions with gold eq INACTIVE.
**Verdict: HOLD** as eq stratum — the warrant-liability
complex's best v30 leg (and a D6 inclusion leg), below the
adoption grade.

### v30_eq_warr_bs_mod_v30 — `warrants NEAR(6) black NEAR(2) scholes` [chain]

43,166 counted (×20.2); 455 on-frame. P(ACTIVE) **.314**,
P(INACTIVE) .629 — inverted in every era (E1 .159 /
E2 .315 / E3 .383). FP specimens: 1000230_2004,
1004724_2008, 1009759_2000, 1009833_2002, 1009891_2007,
1011509_2020, 1013556_2002, 1014052_2018 (312 FP keys).
Black-Scholes warrant prose is the valuation-method
boilerplate of every warrant-issuing filer, equity- and
liability-classified alike; it asserts a model, not a
position.
**Verdict: REJECT** as an eq positive.

### v30_eq_warr_lvl3_fv_v30 — `warrants NEAR(6) level NEAR(2) 3 NEAR(4) fair` [chain]

13,081 counted (×25.6); 117 on-frame. P(ACTIVE) **.684**,
P(INACTIVE) .231, P(EXITED) .086; recall .088. The Level 3
fair-value caption is narrower than the general
derivative-FV form and prices like it.
**Verdict: HOLD** as eq stratum.

### v30_eq_conv_bif_der_v30 — `conversion NEAR(2) option NEAR(5) bifurcated NEAR(5) derivative` [chain]

1,832 counted (×25.1); 15 on-frame (thin — stated plainly).
P(ACTIVE) **.400**, P(INACTIVE) .467. FP specimens:
1158694_2014, 1277270_2009, 1309082_2023, 1577898_2014,
1624326_2018, 1690334_2019, 715446_2015, 726293_2009 (9 FP
keys). The population is issuer-side bifurcation prose —
bifurcated conversion options in the filers' own converts
(R-B7's issuer side), the form the grammar-chain pricing
rejected as `gc2_eq_emb_conv_bif_v29` at P(usage) .357.
**Verdict: REJECT** as an eq positive.

### v30_eq_warr_apic_v30 — `warrants NEAR(3) additional NEAR(3) paid NEAR(3) capital` [chain] (boil_burden)

41,779 counted (×20.4); 435 on-frame. P(ACTIVE) **.294**,
P(non-ACTIVE) **.706** — as a positive claim it inverts in
every era (.164 / .313 / .318). By construction the form
fires on APIC warrant prose, which is R-B2's
non-grounding side (equity-classified issuer warrants).
Its price as D6's exclusion leg is carried at D6, where it
is the family's one serviceable non-ACTIVE form.
**Verdict: REJECT** as a positive claim; the exclusion use
is priced, not adopted, at D6.

### v30p2_eq_warr_liab_v30 — `warrant NEAR(2) liability`

36,171 counted (×28.5); 306 on-frame. P(ACTIVE) **.533**,
P(INACTIVE) .333, P(EXITED) .134; recall .179. The
singular form is the warrant-liability caption at
coin-flip-adjacent strength. Named here because the audit
groups it with the EQ leaves while D6's coded form does
**not** carry it as a rescue leg — the leaf prices, the
leg does not exist.
**Verdict: HOLD** as eq leg.

### v30p2_eq_warrs_liabs_v30 — `warrants NEAR(4) liabilities`

31,689 counted (×24.5); 268 on-frame. P(ACTIVE) **.627**,
era .444 (n=9) / .615 / .648 — a post-2008 form improving
into the later eras. FP specimens: 1006459_2012,
1037927_2000, 1075736_2002, 1080319_2019, 1081074_2011,
1082278_2012, 1083743_2012, 1084475_2008 (100 FP keys).
**Verdict: HOLD** as eq stratum — a D6 inclusion leg at leg
price.

### v30p2_eq_warr_mark_v30 — `warrant NEAR(4) mark`

1,403 counted (×18.2, the family's smallest exceedance);
21 on-frame (thin — stated plainly). P(ACTIVE) **.667**,
no EXITED mass.
**Verdict: HOLD** as eq leg, thin.

### v30p2_eq_warrs_deriv_v30 — `warrants NEAR(4) derivative`

30,360 counted (×21.1); 322 on-frame. P(ACTIVE) **.547**,
P(INACTIVE) .382. The one-link shortening of der_fv's chain
buys recall (.193) at precision — the two prices are the
chain-form's own comparison: the longer chain is the
precision form, this is the recall form.
**Verdict: HOLD** as eq leg.

### v30p2_eq_conv_deriv_v30 — `conversion NEAR(3) derivative`

16,824 counted (×23.5); 183 on-frame. P(ACTIVE) **.470** —
below coin-flip; era .333 (n=3) / .512 / .436. FP
specimens: 1014052_2018, 1017491_2013, 1020475_2012,
1055726_2022, 1068874_2015, 1078717_2002, 1080319_2019,
1084475_2008 (97 FP keys). Conversion-derivative prose is
the issuer-side convert note's standard vocabulary (R-B7);
as a D6 inclusion leg it is priced again there and fails
there too.
**Verdict: REJECT** as an eq positive.

### v30p2_eq_trs_v30 — `total NEAR(2) return NEAR(2) swap` [chain]

5,035 counted (×91.5); 104 on-frame. P(ACTIVE) **.625**
under eq, era-stable (.581 / .675 / .606). Register class
shared stands on the face: at the register a total return
swap classes by its underlyings, and this leaf's eq reading
prices the eq state of TRS-carrying filers, not a TRS-to-eq
assignment. It is also D1 leg C's NOT-leg carrier and a D6
inclusion leg; both uses are priced at the decisions.
**Verdict: HOLD** as a shared leg, read under eq here as
commissioned.

### v30p2_eq_swp_defcomp_v30 — `swap NEAR(5) deferred NEAR(2) compensation` [chain]

4,053 counted (×33.5); 61 on-frame. P(ACTIVE) **.131** —
the family's most inverted positive leaf, against in every
era (.150 / .174 / .056). FP specimens: 1010247_2003,
1012271_2000, 1012967_2002, 102037_2025, 1056239_2003,
1057058_2002, 1069533_2009, 107140_2014 (53 FP keys). The
swap/deferred-compensation population is
compensation-liability hedging prose (deferred-comp
programmes hedged with swaps and rabbi-trust forms) — an
ir-side or non-position population wearing an eq group
label.
**Verdict: REJECT** as an eq positive.

### v30p2_eq_fwd_eq_v30 — `forward NEAR(4) equity` (boil_burden)

17,434 counted (×25.4); 248 on-frame. P(ACTIVE) **.323**,
era decay .569 / .345 / .191. FP specimens: 100378_2011,
100378_2013, 100378_2014, 100378_2015, 100378_2016,
1005276_2013, 1013871_2024, 1014739_2024 (168 FP keys).
Forward/equity prose is ASR and forward-sale boilerplate:
1013871_2024's eq evidence is its Note 15 ASR paragraph and
capped-call note (gold eq EXITED_YE there), and the form's
decided mass is two-thirds non-ACTIVE and worsening.
**Verdict: REJECT** as an eq positive.

## Per-leaf prices — IR / FX / CP (priced against their register classes)

### v30_ir_cap_swp_v30 — `cap NEAR(3) agreements NEAR(4) swap` [chain] (ir)

12,266 counted (×44.8); 156 on-frame. P(ACTIVE) **.705**,
P(INACTIVE) .256, P(EXITED) .039; recall .057.
**Verdict: HOLD** as ir leg.

### v30_ir_cap_col_swp_v30 — `cap NEAR(3) collar NEAR(4) swap` [chain] (ir)

9,148 counted (×111.6, the family's largest exceedance);
102 on-frame. P(ACTIVE) **.422**, era decay .512 / .424 /
.269 — against in the pooled price and worsening. FP
specimens: 1005276_2013, 1038363_2000, 1044269_2002,
1046568_2002, 1057877_2009, 1066026_2006, 1069183_2003,
1080359_2009 (59 FP keys). The cap/collar/swap chain's
population is the hedging-programme description prose of
filers whose ir state rests on other legs or on no book.
**Verdict: REJECT** as an ir positive.

### v30_ir_fwd_ir_swp_v30 — `forward NEAR(3) interest NEAR(2) rate NEAR(2) swap` [chain] (ir)

40,936 counted (×69.3); 454 on-frame. P(ACTIVE) **.764**,
era-stable .784 / .781 / .743; recall .180 — the family's
strongest leaf on both legs. FP specimens: 1005276_2013,
104207_2013, 1046568_2002, 1056239_2002, 1056239_2003,
1075415_2005, 1078271_2023, 1080359_2009 (107 FP keys).
**Verdict: HOLD** as ir stratum — a genuine forward-swap
position form, below the adoption grade.

### v30_ir_fix_by_swp_v30 — `fixed NEAR(4) interest NEAR(2) rate NEAR(2) swap` [chain] (ir)

113,518 counted (×53.2), the family's mass leaf; 1,140
on-frame. P(ACTIVE) **.740**, recall **.437** of all gold
ir ACTIVE keys; era .801 / .733 / .701. FP specimens:
1004434_2003, 1005276_2013, 1006837_2009, 1008586_2015,
1009626_2008, 1011174_2011, 1011290_2017, 1012967_2003
(296 FP keys). The fixed-rate-swap phrase is both the
position form and the definitional prose of every swap
note; the definitional mass is the dilution.
**Verdict: HOLD** as ir stratum — the family's ir recall
carrier at leg precision.

### v30_fx_curr_opts_v30 — `foreign NEAR(2) currency NEAR(2) options` [chain] (fx)

17,112 counted (×48.6); 316 on-frame. P(ACTIVE) **.601**,
era decay .853 (n=95) → .500 / .486: the pre-2008 form
prices at adoption grade in its own era and at coin-flip
after — the currency-options programme prose of the later
eras is policy and programme description. FP specimens:
1008848_2016, 1008848_2017, 1008848_2018, 1018164_2008,
1020569_2001, 1020569_2016, 1029318_2010, 1048566_2007
(126 FP keys).
**Verdict: HOLD** as fx leg, era-decayed — the pooled
price is carried by E1 and does not transfer forward.

### v30p2_cp_gold_v30 — `gold NEAR(4) forward` (cp)

1,936 counted (×22.8); 17 on-frame (thin — stated plainly).
P(ACTIVE) **.412**. FP specimens: 1222333_2011,
1436229_2017, 1450923_2009, 1507605_2017, 1593812_2015,
1690437_2022, 314203_2009, 748268_2017 (10 FP keys). The
gold-forward population on-frame is miner disclosure prose
— hedging-policy and royalty/streaming forms — majority
non-ACTIVE at thin n.
**Verdict: REJECT** as a cp positive.

### v30p2_cp_corn_v30 — `corn NEAR(4) futures` (cp)

3,261 counted (×65.2); 41 on-frame. P(ACTIVE) **.732**,
era 1.000 (n=4) / .579 / .833; recall .030. FP specimens:
1095007_2014, 1227265_2014, 1269190_2014, 1320947_2009,
1369628_2014, 1373670_2007, 1386164_2014, 1713407_2024
(11 FP keys).
**Verdict: HOLD** as cp leg, thin.

## Per-leaf prices — closure / exited leaves (priced against all five classes)

The claim priced is the coded role: a closing/exited
instrument — the firing asserts the filer's book is closed
or exited. Two prices are kept per class and never pooled:
P(INACTIVE) (the non-use reading) and P(EXITED_YE) (the
exited reading the role names), with P(ACTIVE_YE) as the
leak. EXITED base rates on the frame: ir .024 / fx .018 /
cp .008 / eq .019 / cr .003.

### v30_ex_no_deriv_out_v30 — `no NEAR(4) derivative NEAR(2) contracts NEAR(3) outstanding` [chain]

12,156 counted (×43.6); 198 on-frame keys. Per class
P(INACTIVE) / P(EXITED) / leak: ir .338 / .056 / **.606**;
fx .414 / .035 / **.551**; cp .510 / .035 / .455;
eq .712 / .020 / .268; cr .748 / .005 / .248. Leak
specimens (ir): 1006614_2000, 1007273_2012, 1015328_2004,
1015328_2020, 102037_2025, 1024401_2000 (120 ir FP keys).
The sentence is class-scoped absence prose inside a
derivatives note — "no derivative contracts outstanding"
of the kind the note is about, while the filer's swaps
book stands (the `gc2_sh_not_hold_deriv_v29` form, held
there as a stratum at P(INACTIVE) ir .639 — this tighter
chain prices worse in ir, not better). It inverts in the
two classes D1 leg B spends it on.
**Verdict: REJECT** as a closure/demote instrument; no
stratum hold is carried in ir/fx at these prices.

### v30_ex_no_warr_out_v30 — `no NEAR(3) warrants NEAR(3) outstanding` [chain]

57,666 counted (×19.7); 670 on-frame keys. P(INACTIVE):
fx .924 / cp .948 / cr .973 / ir .869 / eq .775 — the
family's strongest non-use form. Leak in its governing
class (eq, D1 leg C): .185, era .110 / .137 / .272 — the
E3 leak is rising (post-2016 filers attesting no warrants
outstanding while an eq book stands on other legs).
P(EXITED) ≤ .040 in every class. Leak specimens (eq):
1002517_2013, 1005699_2011, 1008586_2015, 1012127_2002,
1014763_2012, 1018281_2015, 1028153_2011, 1045942_2009
(124 eq FP keys).
**Verdict: HOLD** as a non-use stratum (all classes);
**REJECT as an EXITED detector** — its exited share is
2.2% of its eq firings against a 1.9% base rate, no
enrichment that carries a seat.

### v30p2_ex_no_swp_out_v30 — `no NEAR(4) swaps NEAR(4) outstanding` [chain]

3,773 counted (×55.5); 55 on-frame keys. ir: P(INACTIVE)
.346 / P(EXITED) **.200** / leak **.455**; fx leak .527
(majority ACTIVE); cp P(INACTIVE) .727; eq .818;
cr .836. Leak specimens (ir): 1012100_2015, 1015328_2020,
104918_2014, 1171825_2005, 1313918_2006, 1313918_2007,
13239_2000, 1331757_2012 (25 ir FP keys, shared with leg
A's list below). This is the new width variant of the
no-swaps-outstanding form, and it prices as the form
prices: X1's conviction reproduces on it exactly.
**Verdict: REJECT** as the D1 leg-A demote trigger;
**HOLD as an ir EXITED-enriched stratum** (P(EXITED) .200
against the .024 base — the disposition 2486e272 gave the
pair, carried to the variant).

### v30p2_ex_swp_term2_v30 — `swaps NEAR(2) terminated`

7,854 counted (×54.9); 86 on-frame keys. ir: P(INACTIVE)
.221 / P(EXITED) .128 / leak **.651**; fx leak .477;
cp P(INACTIVE) .767; eq .837; cr .849. The termination
vocabulary in ir is the live-book maturity form — swaps
terminate inside running programmes by maturity and
replacement — exactly the grammar-chain conviction on
`gc_pas_swaps_term_{t,m}` (ir P(ACTIVE) .765/.746,
P(EXITED) .104/.100); this leaf reproduces it at .651/.128.
**Verdict: REJECT** as an exited signal.

### v30p2_ex_no_fwd_out_v30 — `no NEAR(3) forward NEAR(4) outstanding` [chain]

9,597 counted (×38.4); 124 on-frame keys. P(INACTIVE):
ir .686 / fx .557 / cp .879 / eq .871 / cr .944; fx
P(EXITED) .121 (enriched against the .018 base) with fx
leak .323; ir leak .226.
**Verdict: HOLD** as a non-use stratum; **REJECT as an
EXITED detector** — even its best exited reading (fx .121)
sits under a leak three times it.

### v30p2_ex_der_sett_v30 — `derivative NEAR(3) settled`

9,937 counted (×45.2); 115 on-frame keys. ir leak **.530**
(majority ACTIVE), cp leak .435, fx leak .270; P(EXITED)
.017–.026 in every class — no exited enrichment anywhere.
Settled-derivative prose is the routine settlement
vocabulary of live programmes (the `gc_fx_fwd_contr_sett`
conviction: fx P(EXITED) .044/.049 against P(ACTIVE)
.588/.570).
**Verdict: REJECT** as an exited signal.

### v30p2_ex_hdg_term_v30 — `hedges NEAR(3) terminated`

5,000 counted (×57.5); 52 on-frame keys. ir leak **.789**,
era-stable (.875 / .722 / .808); fx leak .615; P(EXITED)
≤ .058 everywhere. Hedge-termination prose is dedesignation
and discontinuation narration inside live books — the
filers narrating terminated hedges are the filers running
hedge programmes.
**Verdict: REJECT** — the family's most inverted closure
leaf.

## Decisions D1–D7, priced as claims

### D1 — `v30_s1_closure_nb_demote` (delta: ADOPTED) — **FALLS**

Asserted basis: "including `no-swaps-outstanding`, 91.9%
`INACTIVE`" — the only figure the decision carries, with
**no population or basis stated anywhere in the delta**.
Priced legs (coded form, S1_LOCK → S3_RESID):

- **Leg A (ir)** — `gc_ir_no_swaps_outst_{m,t}_v29` ∨
  `v30p2_ex_no_swp_out_v30`, priced from the fired sets
  (the gc pair from the v29gc fire, the variant from this
  fire): union n=57 keys — ACTIVE_YE 27 / INACTIVE 19 /
  EXITED_YE 11: **P(INACTIVE) .333, P(non-ACTIVE) .526,
  leak .474**. The variant alone prices n=55,
  P(non-ACTIVE) .545 / leak .455, and adds no on-frame key
  the pair does not already carry (the union is the pair's
  set). Leak specimens: 1012100_2015, 1015328_2020,
  104918_2014, 1171825_2005, 1313918_2006, 1313918_2007,
  13239_2000, 1331757_2012, 1474735_2015, 1477294_2011
  (27 keys). **X1, priced:** the grammar-chain pricing
  (2486e272) rejected this pair as the `v29_ir_s1_demote`
  trigger at ir P(nonuse) .600/.640 with P(ACTIVE)
  .350/.440 on its frame, against the form census's .919;
  on the current frame the pair prices P(non-ACTIVE) .526
  — the direction agrees and the conviction strengthens.
  The census figure (.919, n=1,193, filed as prose only at
  c4b06ca4) is not reproduced by any fired-set price.
- **Leg B (ir/fx/cp)** — (`v30_ex_no_deriv_out_v30` ∨
  `v30p2_ex_no_fwd_out_v30`) ∧ ¬`sh_dedes_rc`, priced
  **without the NOT leg**: `sh_dedes_rc` has no fired set
  in this run or in the leaf set, so the leg as coded is
  priced as an upper bound on firings (the NOT can only
  shrink the set), the gap named here on the face. Union
  n=307 keys per class: ir P(non-ACTIVE) **.544** / leak
  .456; fx **.541** / .459; cp **.668** / .332. Era is the
  conviction: E1 leak .733 (ir) / .651 (fx) — pre-2008 the
  no-contracts/no-forwards-outstanding sentences sit in
  live books' notes at majority rates. Leak specimens
  (ir): 1006614_2000, 1007273_2012, 1015328_2004,
  1015328_2020, 102037_2025, 1024401_2000 (140 keys).
- **Leg C (eq)** — `v30_ex_no_warr_out_v30` ∧
  ¬(`eq_trs_v22` ∨ `eq_trs_v25` ∨ `v30p2_eq_trs_v30`):
  the leaf alone prices eq P(non-ACTIVE) **.815** / leak
  .185 (n=670); applying the one fired NOT leg
  (`v30p2_eq_trs_v30`) removes 13 keys and prices **.819 /
  .181** (n=657). The `eq_trs_v22` / `eq_trs_v25` NOT legs
  have no fired sets — named as a gap; they can only shrink
  the set further, and at .18 the leak is already five
  times the demote's asserted error budget.

A hard demote whose three legs false-demote 47%, ~45%,
and 18% of their firings does not stand at any leg, and
the asserted .919 basis is priced at .333 on its own form.
**D1 FALLS.** (Delta-sourced verdict: the adoption is the
delta's; the fall is priced here.)

### D2 — `v30_cp_s1_demote` (delta: ADOPTED) — **FALLS**

The audit states no legs and no figures; the coded form is
the `v29_cp_s1_demote` form, and its legs stand priced at
c4b06ca4 (`pricing/v29-guard-fixes-20261204.md`): the
`cp_t2_beacon_lock` ∧ `cp_fp_utility_power_mktg_v28` leg
**REJECTED** on its local census (n=44, ACTIVE 61.4% — the
demote strips seats from own-book energy marketers); the
`cp_k9_band_lock` leg **HOLD-BY-GAP** (k_rc is a count over
the delta's own leaf set; the lock's population has no
local specimens); the `cp_4to8_csa_nopo_lock` leg
**HOLD-BY-GAP** (the lock's population — ISDA book ∧ class
anchor ∧ no physical offtake — is locally empty). No new
`_v30` leaf is a leg, and no fired set in this run prices
any of the three. An adoption carried by one rejected leg
and two specimen-less legs does not stand; the
delta-internal corroboration (11 CP FPs carrying the
demote's rule_reason in the root-cause diagnosis) is the
delta's record, quoted at intake, not a basis.
**D2 FALLS** — legs: one priced against, two
unpriceable-as-asserted.

### D3 — `v30_soft_*` (delta: ROLLED BACK) — **UNPRICEABLE-AS-ASSERTED**

The identifier names no leaves anywhere in the delta — no
code, no research file — so the covered lock set (the
0.70–0.85 precision band) is unrecoverable from the bundle
and the rollback's regression figures (FX −0.0318,
EQ −0.0536, IR −0.0142) are the delta's record only.
Nothing in this re-audit's own s1 prices confirms or
refutes the rollback; the verdict that stands on the fact
is that the decision cannot be priced as asserted. The
cure is the delta's to supply: name the lock set.

### D4 — expiry / B1b extensions (delta: REJECTED) — **STANDS**

The delta states no legs or figures for the rejection.
The verdict rests on the available local evidence for the
expiry form: this seat priced the expiry extension at
c4b06ca4 leg B — `ir_clos_swap_exp_v26` extended from the
t1 seat to all ir locks — and rejected the extension on
its form census (n=722 decided 720, usage-bearing 79.9%:
expiry vocabulary in ir evidence is predominantly the
live-book maturity form). A rejection of expiry extensions
is the disposition that local price supports. **D4
STANDS** as a rejection, on local evidence; the delta's
own basis is unstated and no delta price is adopted.

### D5 — `v29_cp_s0_rescue` (delta: DROPPED) — **STANDS**

Convergence X4, priced at c4b06ca4: the same rescue was
rejected at this seat on both legs — the crude/natgas
form census (n=159, decided 158) lands on live books at
**94.3%** of decided firings, the delta's own figure; and
the eliminated-analog population (the census's 10 INACTIVE
specimens, read in full) carried zero eliminated rows with
in-year usage — attribution-away ×3, prior-year books ×4,
consolidated-book attribution ×1, express no-transaction
×1, absence prose ×1. The seat leg
(`cp_4to8_mod09_era_po_unmet`) was rejected with it. The
drop is the locally priced disposition, reached
independently at both seats. **D5 STANDS.**

### D6 — `v30_eq_asc815_s0_rescue` (delta: IMPLEMENTED) — **FALLS as coded**

The claim (X3): the coded inclusion legs identify
ASC 815-40 liability-warrant books wrongly seated in
S0_ELIM, rescued to S3_RESID on firing ∧ no exclusion leg.
Priced from the fired sets (eq):

- Inclusion legs singly: `v30_eq_warr_der_fv_v30`
  P(ACTIVE) .689 (n=222); `v30p2_eq_warrs_liabs_v30` .627
  (n=268); `v30p2_eq_trs_v30` .625 (n=104);
  `gc3_eq_stk_idx_fut_v29` .598 (n=82, from the v29gc
  fire — its standing disposition in the grammar pricing
  is HOLD as eq leg at .658 usage / .605 ACTIVE on that
  frame); `v30p2_eq_conv_deriv_v30` **.470** (n=183) —
  below coin-flip, rejected as a leg above.
  `eq_inst_asr`: **no local fired set and no local price**
  — the gap is named; the audit's "live-verified" is the
  delta's record only.
- Inclusion union (four fired `_v30` legs): P(ACTIVE)
  **.565** (n=559); with gc3 added, **.566** (n=631).
- Exclusions as coded: ∧ ¬`v30_eq_warr_apic_v30` removes
  148 keys (92 ACTIVE / 56 non-ACTIVE) → P(ACTIVE) **.549**
  (n=483); ∧ ¬`eq_warr_equity_excl_v25` (fired set from
  the s0elim-eq shard) removes 19 more → **.541** (n=464:
  251 ACTIVE / 190 INACTIVE / 23 EXITED). Rescued-set FP
  specimens: 1006459_2012, 1006614_2000, 1013871_2013,
  1017491_2013, 1020475_2012, 1037189_2007, 1037927_2000,
  1049632_2000 (213 keys).

The liability/APIC split is R-B2's distinction in
direction — the APIC leaf's own firings price .706
non-ACTIVE — but the coded combination does not sustain
the rescue as asserted: the rescued population is barely
majority-ACTIVE, the APIC exclusion strips more ACTIVE
than non-ACTIVE mass from it (the mixed books again), one
inclusion leg is below coin-flip, and one has no local
price. **D6 FALLS as coded.** What survives is leg-level:
der_fv and warrs_liabs hold as eq strata (above), and a
rescue re-coded on those legs alone is a new claim, not
this one. (The singular `v30p2_eq_warr_liab_v30`, grouped
with the EQ leaves by the audit, is not a coded leg; it
prices .533 as a leaf, above.)

### D7 — state-semantics retentions (delta: RETAINED) — **STANDS**

No fire is needed; the verdict is consistency against the
register's own standing rules and its own frame. Of the
37,850 gold cells, 110 carry dedesignated = True — **98 on
ACTIVE_YE cells, 12 on EXITED_YE cells, 0 on INACTIVE
cells**: the register itself carries dedesignation as an
event flag orthogonal to state (R-B6's construction — the
flag prices the discontinuation event; the state follows
the position at the anchor), so a dedesignated position
held at the anchor stands ACTIVE_YE in the register's own
practice. AOCI-only residue as `historical_only` is R-D2
verbatim (AOCI/translation residue is not use). **D7
STANDS** — the retentions are the register's standing
semantics, retained correctly.

## Coverage account

Cells: 1,350 counted cells over the 27 leaves (50-cell
grid each); all harvested exact, cell-for-cell — counted
569,735 = banked rows 569,735 = Σ hits_stored
(105,983 + 265,575 + 198,177), zero error cells, zero gte
cells, zero partial cells; the 675 EX-13-grid cells carry
counts 0 and stand unwalked under the zero-cell rule.
Deduped pairs 569,617 (118 pagination duplicates removed).
On-frame specimens per leaf run n=15 to n=1,140 — the
decided annual accessions of record are a thin slice of
the leaves' document populations, as in every fragment of
this family; prices are stated on the specimens that land,
never extrapolated to the counts. Auxiliary fired sets
consumed for the decision legs, each from its own
terminal-collected run: the gc pair and gc3 from the
v29gc fire (610,941-line main + 4,004-line datesplit cure;
the three superseded cells of that union belong to other
leaves and do not touch the legs priced here), and
`eq_warr_equity_excl_v25` from the s0elim-eq shard
(55,278 lines, exact entire). Leaf census: **adopt 0 /
hold 14 / reject 13** (split verdicts counted by their
primary verdict, as in the v27/v29 fragments — the closure
leaves' EXITED-detector rejections are carried on their
faces; `v30p2_ex_no_swp_out_v30`'s primary verdict is its
demote-trigger rejection with the stratum hold carried).
Decision census: **D1 FALLS / D2 FALLS / D3
UNPRICEABLE-AS-ASSERTED / D4 STANDS / D5 STANDS / D6
FALLS as coded / D7 STANDS.**
