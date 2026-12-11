# Generator-space joint account — pass 2 (prefix pools resolved)

Findings first. All prices are held-out (pricing half, stratified
50/50, seed 20261129) on the standing bases over the corrected
pre-2001 store; the survival cut is the bake-off's: precision ≥ .80
with ≥ 3 pricing-half firings. Era priced: pre-2001 only. This pass
re-prices pass 1's account with the prefix pools completed: the
eight shared names the AST resolver left unresolved in pass 1 are
resolved at their home by evaluation (lane 02's resolution,
`harvest/generator-pools-resolved.json`, commit 87e230d; this lane's
evaluator, `mining/prefix_pools_eval.py`, commit c2ba7ca), and the
cross-check between the two resolutions shows no divergence.

## Findings

1. **Pool completion moves no headline price.** The instruments /
   contracts / swap account is identical to pass 1 on every basis —
   GEN phrase, corpus-mined and bare forms, precision and firings
   cell for cell (the table below is pass 2's; it is also pass 1's).
   Pass 1's conclusions stand entire: the instruments theory prices
   false as an ACTIVE-side tie for FX and CP, confirmed as
   false-positive mass for EQ, non-distinctive for CR; contracts in
   CP (.826/23) remains the sole headline survivor. The AST pools'
   thinness did not bias pass 1's account.
2. **The register-growth delta on the standing bases is nil.** The
   staging register grew 1,610 → 2,039 rows between the passes, but
   basis membership is unchanged (A-fx 76, A-cp 77, B-ir 76, B-fx 76,
   B-cp 77, B-cr 76, B-eq 76; 381 distinct units in both passes) —
   the growth landed outside the held pre-2001 A/B bases. The two
   deltas therefore separate cleanly: what moved in pass 2 is the
   pool completion alone, and it moved only the NEAR fringes
   (finding 3).
3. **The pool completion's price yield is the A-fx NEAR fringe.**
   Pass 1's A-fx NEAR side was nearly silent (live terms few,
   firings ~0); with the fx prefixes resolved (12 `fx_prefixes` +
   the currency-name alternation), A-fx gains NEAR survivors toward
   ACTIVE: base_option NEAR .933/15, base_basis NEAR .917/12,
   base_hedge NEAR .833/18, base_volatility NEAR 1.0/6, base_spread
   NEAR 1.0/5, suffix_contract NEAR .875/8, suffix_activity NEAR
   .857/7, and specimen-scale 1.0 survivors at 3–4 firings
   (base_call, base_put, suffix_arrangement, suffix_commitment,
   suffix_position, suffix_transaction NEAR 1.0/7). One named
   specimen-scale entry: **suffix_instrument NEAR prices 1.0/6 on
   A-fx** (top term `hedging instruments`) — the instruments
   vocabulary in loose form, at 6 firings, against the phrase form's
   .481/27 on the same basis. It does not disturb finding 1: the
   theory's tie is a phrase-form claim and prices false in that
   form in both passes; the NEAR entry is a combination candidate,
   not a spotter.
4. **B-eq's NEAR fringe dilutes slightly; the FP account stands.**
   The enlarged prefix space adds firings to B-eq's NEAR carriers
   without adding precision: base_basis NEAR .857/35 → .846/39,
   base_option NEAR .857/35 → .833/36, base_volatility NEAR
   .957/23 → .846/26, suffix_agreement NEAR 1.0/10 → 1.0/11; four
   pass-1 NEAR survivors fall under the cut (suffix_contract NEAR,
   suffix_transaction NEAR, suffix_activity NEAR, base_cap NEAR).
   The phrase side — the FP mass's priced form — is identical
   (suffix_instrument .821/28). A-cp and B-cr survivor sets are
   identical to pass 1; B-ir, B-fx, B-cp have none in either pass.
5. **Treasury locks remain total absence.** base_lock NEAR records
   zero pricing-half firings on every basis in pass 2, as in pass 1.
6. **The credit/basket space remains nearly empty, at pass 1's
   counts.** credit_basket phrase, pricing half: A-fx 1.0/2,
   A-cp 1.0/2, B-ir 1.0/1, B-fx .5/2, B-cp 0.0/1, B-cr 0.0/2,
   B-eq 0.0/1 — identical to pass 1 on every basis. NEAR: no
   pricing-half entry on five bases (zero firings); B-fx 0.0/1,
   B-cr 0.0/2. On the home basis B-cr the phrase form's derivation
   half prices 1.0/1 and its pricing half 0.0/2 (tp 0) — the two
   pricing firings sit in cr-ACTIVE units, as pass 1 found. Per the
   supersession rule registered with lane 14, these pass-2 counts
   supersede pass 1's for cr-pass3's pricing; the supersession is
   numerical identity, stated as such.
7. **The space grew ~33×; the overlength count is a space
   consequence, not a corpus change.** Prefix surfaces: 2,257
   (pass 1: a pooled cross-class list of 68 surfaces over thin
   per-class pools). Evaluated pools: ir 7, fx 13, cp 5, cr 1, eq 3
   patterns (AST pools: ir 1, fx 2, cp 2, cr 1, eq 1 class strings).
   Dropped-overlength bodies: 7,584,781 against pass 1's 338 — the
   drop counter runs per candidate body over the crossed space, so
   it scales with the space; the corpus is the same 487 bodies.
   The two `ast_missing_from_eval` patterns (an ir rate alternation,
   a cp commodity alternation) are AST-form artefacts: the
   evaluated pools cover the same ground through builder-resolved
   patterns, verified surface-by-surface against lane 02's
   resolution (all eight names covered: strong_core_terms 6/6,
   fx_prefixes 12/12, all_prefixes 14/14, currency_name_prefixes
   1/1, naked_prefixes 1/1, general_commodity_prefix 1/1,
   _SOFT_PRICE 2/2, strict_core_terms cr 1/1 + eq 2/2). Pool
   regeneration is content-stable modulo one fx pattern — the
   currency-name alternation — whose string differs only in
   alternation ordering (the builder assembles from a set; same
   matched language).

## Runs of record

The pass ran as three basis shards over the fleet, after the
single-run form failed twice (run history below). All shards:
script `mining/suffix_account.py --prefix-pools`, corrected
pre-2001 fixture (sha256 `f2ce82b5…`, venue-resident copy,
sha-verified in-script), register staging at 2,039 rows.

| shard | bases | venue | run | wall | account output |
|---|---|---|---|---|---|
| msi | B-cp, B-cr, B-eq | MSI | `derivative-mining-suffix2-msi-20261129T202030Z` | 2,166.1 s | `mining/suffix-account2-msi.json` (162,641 B, sha256 `97448518…`) |
| msi2 | A-fx, B-ir | MSI | `derivative-mining-suffix2-msi2-20261129T221814Z` | 1,524.1 s | `mining/suffix-account2-msi2.json` (115,709 B, sha256 `1965ed3e…`) |
| msi3 | A-cp, B-fx | MSI | `derivative-mining-suffix2-msi3-20261129T235114Z` | 1,528.9 s | `mining/suffix-account2-msi3.json` (114,028 B, sha256 `79eeeda6…`) |

Merged account: `mining/suffix-account2.json` (sha256 `a67b9f43…`);
derivation of record: `mining/suffix-derivation2.json` (354,659 B,
sha256 `55b98704…`, the msi shard's copy; the msi3 shard's
derivation is byte-equal in size and differs only in the fx
alternation ordering of finding 7). Resolved pools:
`mining/prefix-pools.json` (13,591 B, sha256 `9ca1127c…`).
Fast-firing equivalence gate: green in every run that carried it —
the dead full run and shards msi + msi3 record 11,400 + 11,550 =
22,950 (unit, phrase) pairs agreeing, the full gate count; shard
msi2's record carries 0 (the gate's pairs sit in the other shards'
partitions as run). Retrieval: msi and msi2 outputs byte-exact via
base64 window readbacks; msi3 byte-exact via the branch-on-origin
transport (venue-pushed branch, sha verified both sides).

**Run history, as priced evidence.** (i) The unsharded run
(`derivative-mining-suffix2-20261129T185452Z`, hp-envy) died at the
3,600 s job timeout during pricing, GEN complete and the gate
green; its `prefix-pools.json` was retrieved and stands as the
pools of record. (ii) The first shard fires on both local venues
failed at warmup: the 50 MB fixture upload crawled at ~130 KB/s
through the egress path and the warmup window expired mid-upload
(fixture truncated at 38.9 MB and 31.8 MB in the attempt dirs);
light no-upload jobs reached both venues in ~30 s. Cure: lean
shards (uploads 51 MB → 2.7 MB) pricing against the venue-resident
corrected store, sha-verified in-script. (iii) Both hp-envy lean
shards starved in accumulation (process alive at full instantaneous
CPU but +4.5 CPU-minutes over 37 wall minutes on the first; the
second repeated the signature after a full-rate GEN phase) and were
killed; their bases re-fired on MSI as msi3. (iv) msi3's first fire
failed on its fixture source — the venue run dir it pointed at had
been trimmed; a probe located the surviving copy in the msi shard's
run dir and the re-fire settled. Total shard wall 5,219.1 s; the
dead and starved runs' compute is named waste in the cost account.

## Headline account — instruments vs contracts vs swap, per basis

GEN phrase family, pricing half (precision / firings); corpus-mined
and bare forms beside. **Every cell is identical to pass 1** — that
identity is this pass's headline result (findings 1–2).

| basis | target | instruments (GEN) | contracts (GEN) | swap (GEN) | instruments (corpus) | contracts (corpus) | swap (bare) |
|---|---|---|---|---|---|---|---|
| A-fx | ACTIVE | .481/27 | .636/22 | .625/24 | .417/36 | .500/30 | .700/20 |
| A-cp | ACTIVE | .542/24 | **.826/23** | .667/18 | .576/33 | .677/31 | .647/17 |
| B-ir | INACTIVE | .500/26 | .423/26 | .304/23 | .579/38 | .515/33 | .200/20 |
| B-fx | INACTIVE | .542/24 | .423/26 | .333/21 | .600/35 | .531/32 | .222/18 |
| B-cp | INACTIVE | .409/22 | .045/22 | .211/19 | .371/35 | .281/32 | .125/16 |
| B-cr | INACTIVE | .857/21 | .880/25 | .842/19 | .914/35 | .906/32 | .833/18 |
| B-eq | INACTIVE | **.821/28** | .815/27 | .783/23 | .842/38 | .833/36 | .750/20 |

## Survivors at the cut, by basis (GEN families, pass 2)

- A-fx: base_core_option .846/13, base_otc 1.0/4, base_swaption
  1.0/4, base_special_futures 1.0/5, base_special_other .857/7 —
  plus the NEAR fringe of finding 3 (base_option NEAR .933/15,
  base_basis NEAR .917/12, base_hedge NEAR .833/18,
  base_volatility NEAR 1.0/6, base_spread NEAR 1.0/5,
  suffix_contract NEAR .875/8, suffix_instrument NEAR 1.0/6,
  suffix_activity NEAR .857/7, suffix_transaction NEAR 1.0/7,
  base_call NEAR 1.0/3, base_put NEAR 1.0/3, suffix_arrangement
  NEAR 1.0/4, suffix_commitment NEAR 1.0/4, suffix_position NEAR
  1.0/4).
- A-cp: suffix_contract .826/23, base_futures .833/18, base_option
  NEAR .875/16, base_hedge NEAR .923/13, base_special_other 1.0/5,
  base_special_futures .833/6, base_otc 1.0/4, base_swaption 1.0/3,
  base_volatility NEAR .800/5, suffix_contract NEAR .833/6,
  suffix_arrangement NEAR 1.0/3, suffix_transaction NEAR 1.0/3 —
  identical to pass 1.
- B-ir: none. B-fx: none. B-cp: none — as pass 1.
- B-cr: suffix_contract .880/25, suffix_instrument .857/21,
  base_derivative .909/33, base_forward .889/27, base_swap .842/19,
  base_futures .824/17, base_collar 1.0/7, base_embed 1.0/5 —
  whole-vocabulary separation, corpus context not class evidence;
  identical to pass 1.
- B-eq (all toward INACTIVE — the FP account, not evidence):
  suffix_instrument .821/28, suffix_contract .815/27,
  base_derivative .861/36, base_forward .833/30, base_basis NEAR
  .846/39, base_option NEAR .833/36, base_volatility NEAR .846/26,
  base_warrant NEAR .875/8, base_collar .875/8, suffix_agreement
  NEAR 1.0/11, base_call NEAR 1.0/3 — phrase side identical to
  pass 1; NEAR side per finding 4.

## Credit/basket account for lane 14 (superseding pass 1)

Bodies: the 84 enumerated credit_basket forms (12 heads ×
instrument tails; phrase and NEAR bodies identical by construction)
in `mining/suffix-derivation2.json`. Per-shape counts, pricing half
(precision / firings), derivation half beside for the home basis:

| basis | target | phrase (pricing) | NEAR (pricing) |
|---|---|---|---|
| A-fx | ACTIVE | 1.0/2 | — (0 firings) |
| A-cp | ACTIVE | 1.0/2 | — (0 firings) |
| B-ir | INACTIVE | 1.0/1 | — (0 firings) |
| B-fx | INACTIVE | .5/2 | 0.0/1 |
| B-cp | INACTIVE | 0.0/1 | — (0 firings) |
| B-cr | INACTIVE | 0.0/2 (tp 0; derivation 1.0/1) | 0.0/2 |
| B-eq | INACTIVE | 0.0/1 | — (0 firings) |

These counts supersede pass 1's for cr-pass3 under the registered
rule and are numerically identical to them; cr-pass3 names this
edition (`mining/suffix-account2.json`) as the account priced
against. The standing divergences are unchanged: the credit-linked
noun set and the named index forms are lane-14-side forms the
enumerated space cannot generate; options-on-credit maps across
base_option / base_swaption × cr prefixes with no merged family
name on either side.

## Specimens and routings

Instruments-phrase FP specimens are carried in
`mining/suffix-account2.json` under `instruments_fp_specimens`
(A-cp 14 specimens over 11 FP units, B-cp 18 over 13, B-eq 5 phrase
+ 3 NEAR) — the same standards-prose / cross-class population as
pass 1, on the same units. The EQ side's classified account remains
lane 15's (`pricing/eq-census.md`); the CP side's remains finding
1–2 of pass 1, unchanged. Any leaf consequence of this account
routes through lane 13.

## Cost account (owner cost frame)

Form (b) throughout — feature extraction so no model is needed at
decision time; the gold is sunk. Fetch: nothing fetched; the held
store was already paid under lane 02's harvest. Owned compute:
5,219.1 s of settled shard wall on MSI for 381 units over the
completed space ≈ 13.7 s per unit evaluation (pass 1: 3.3 s/unit
over the thin-pooled space) — the pool completion costs ~4× the
unit price and yields, in price terms, the A-fx NEAR fringe and a
negative result on the headline account; it says so in its own
row. Named waste: the unsharded run's ~3,600 s to its timeout and
the two starved hp-envy shards' partial walls, both in the run
history above. Marginal money cost ~zero after the sunk fetch,
against the decision-model route's $0.000046/decision forever
(d1.2).

## Addendum — credit_basket cell granularity (lane 14, 2026-11-29)

Lane 14's cell-by-cell supersession check (cr-pass3 addendum,
commit 16a1e00) confirms identity on every credit_basket cell
its pass 3 priced against, and names one delta finding 6's
"identical counts" phrasing glossed: **B-fx NEAR had no live
pricing cell in pass 1** (no pricing entry; derivation null)
and prices **0.0 on 1 firing in pass 2** (the "credit linked"
term at width 20; derivation cell 0.0/1). The firing is new to
both halves in pass 2 — the enlarged prefix pool's fringe, on
the false side of a non-home basis. It touches no price pass 3
quoted (the basket account rests on the phrase side), and the
supersession otherwise stands as stated: every phrase cell and
the B-cr NEAR cell are numerically identical across editions.
