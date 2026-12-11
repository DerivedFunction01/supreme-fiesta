# Generator-space joint account — pass 1 (suffix test, generalized)

Findings first. All prices are held-out (pricing half, stratified 50/50,
seed 20261129) on the standing bases over the corrected pre-2001 store;
the survival cut is the bake-off's: precision ≥ .80 with ≥ 3 pricing-half
firings. Era priced: pre-2001 only — the post-2001 body gap stands as
named in the pipeline smoke's activation census.

## Findings

1. **The owner's instruments theory prices as: false for FX and CP as an
   ACTIVE-side tie, confirmed as a false-positive mass for EQ, and
   non-distinctive for CR.** Instruments-suffixed forms are the weakest
   of the three headline families on both ACTIVE bases (A-fx .481,
   A-cp .542 — neither survives), while on B-eq they fire at .821 toward
   INACTIVE (28 pricing-half firings): in this era the instruments
   vocabulary marks eq-inactive filings — compensation-plan, debt and
   standards prose — not equity derivative users. On B-cr instruments
   separates at .857, but so does everything (.82–.91 across the whole
   derivative vocabulary): cr-inactive filings are derivative-prose
   dense, and instruments is corpus-typical there, not a signal.
2. **Contracts is the headline survivor, and only in CP.** A-cp
   suffix_contract prices .826/23 (top forms: `futures contracts`
   .875/16, `forward contracts` .90/10, `commodity futures contracts`
   .80/5, `derivative contract` 1.0/4) — the one headline family over
   the cut on an ACTIVE basis. On A-fx contracts prices .636 and swap
   .625; neither survives. The swap family (a base, not a suffix)
   prices mid-pack everywhere on the ACTIVE side and separates
   nowhere except B-cr (.842, where everything does).
3. **The era's dominant instruments false-positive mechanism is
   standards prose.** The named specimens on A-cp, B-cp and B-eq are
   dominated by the SFAS 133 title span ("Accounting for Derivative
   Instruments and Hedging Activities") and its adoption boilerplate,
   firing `derivative instruments` in filings of every state — plus
   non-use statements and cross-class prose (an fx forward note firing
   on a cp-inactive unit; a counterparty-credit paragraph firing on a
   cp-active one). The standards-title span is a named guard target
   for lane 09's stripper apparatus (guards leg).
4. **The loose (NEAR) shape carries the false-positive mass, as the
   shape split predicted.** On B-eq the NEAR families price the
   comp-plan complex toward INACTIVE: base_option NEAR .857/35
   (argmax width 5, recall .909), base_basis NEAR .857/35,
   base_volatility NEAR .957/23 (the Black-Scholes sentence mass),
   base_warrant NEAR .875/8, suffix_agreement NEAR 1.0/10,
   suffix_transaction NEAR 1.0/8. On the ACTIVE bases the NEAR side is
   nearly silent (live terms few, firings ~0) except in CP, where
   base_option NEAR .875/16 and base_hedge NEAR .923/13 survive toward
   ACTIVE — commodity options/hedge prose is class-shaped there.
5. **Treasury locks price as total absence in this era.** base_lock
   NEAR fires 0 on every basis (2 live terms on B-ir, no firings) —
   consistent with pre-2001 pass 1's 0 documents for `treasury lock(s)`
   and with lane 04's priced form being a later-era niche carrier.
6. **The enumerated credit/basket space is nearly empty pre-2001.**
   credit_basket phrase firings: A-fx 2 @1.0, A-cp 2 @1.0, B-ir 1 @1.0,
   B-fx 2 @.5, B-cp 1 @0.0, B-cr 2 @0.0 toward INACTIVE — the two B-cr
   firings sit in cr-ACTIVE units (a weak positive cr signal at
   specimen scale, 2 firings). NEAR identical by construction. This
   matches lane 14's pass-3 seed finding (basket default swap: true
   zero in cr1; generated ≠ firing).

## Run of record

`derivative-mining-suffix-20261129T180744Z` on MSI, exit 0, wall
1,240.3 s. Script `mining/suffix_account.py` v3; outputs
`mining/suffix-account.json` (314,527 B) and
`mining/suffix-derivation.json` (268,107 B), retrieved byte-exact.
Population: 381 distinct units over the seven standing bases
(A-fx 76, A-cp 77, B-ir 76, B-fx 76, B-cp 77, B-cr 76, B-eq 76 —
the register had grown to 1,610 rows at staging, so bases are larger
than pass 2's). Fast-firing equivalence gate: 22,950 (unit, phrase)
pairs agree with the reference implementation. Seeding: acct-cik's
generator space (the owner's re-point; no Campbell Appendix 1 forms) —
364 enumerated base × suffix cross-products plus standalone bases
from `battery/core.json`, bodies crossed with pooled class prefixes
from `defs/*_regex.py`; shape rule tight (phrase) iff base groups ⊆
{CORE_UNAMBIGUOUS, UNAMBIGUOUS} and suffix ∈ UNAMBIGUOUS_SUFFIXES,
loose forms priced as NEAR (term × class context, widths 5/10/20/40/80
priced from minimum distance, argmax emitted).

**Named limitation — prefix resolution.** The AST resolver followed
literals, concatenations, f-strings and `build_alternation` calls in
the class defs modules, but prefix lists assembled from shared names
stayed unresolved (`strong_core_terms`, `all_prefixes`,
`currency_name_prefixes`, `fx_prefixes`, `naked_prefixes`,
`_SOFT_PRICE`, `general_commodity_prefix`, `strict_core_terms` — the
full list is in the output's `gen_provenance.unresolved`). Resolved
pools: ir 1, fx 2, cp 2, cr 1, eq 1 class strings, plus the pooled
cross-class prefix list (68 surfaces, including the credit,
commodity-price and share/stock/dividend forms, in the derivation
file). Prefixes pool cross-class by construction, so the thinness is
shared across classes rather than favouring one; the suffix/base
families — the account's subject — are fully enumerated. 338
overlength bodies were dropped at the phrase-length cap. The
follow-on pass resolves the shared pools at their home in
`derivatives_core.py`; per-class prefix completeness is that pass's
priced output, not assumed here.

## Headline account — instruments vs contracts vs swap, per basis

GEN phrase family, pricing half (precision / firings); corpus-mined
and bare forms beside for the three headline families.

| basis | target | instruments (GEN) | contracts (GEN) | swap (GEN) | instruments (corpus) | contracts (corpus) | swap (bare) |
|---|---|---|---|---|---|---|---|
| A-fx | ACTIVE | .481/27 | .636/22 | .625/24 | .417/36 | .500/30 | .700/20 |
| A-cp | ACTIVE | .542/24 | **.826/23** | .667/18 | .576/33 | .677/31 | .647/17 |
| B-ir | INACTIVE | .500/26 | .423/26 | .304/23 | .579/38 | .515/33 | .200/20 |
| B-fx | INACTIVE | .542/24 | .423/26 | .333/21 | .600/35 | .531/32 | .222/18 |
| B-cp | INACTIVE | .409/22 | .045/22 | .211/19 | .371/35 | .281/32 | .125/16 |
| B-cr | INACTIVE | .857/21 | .880/25 | .842/19 | .914/35 | .906/32 | .833/18 |
| B-eq | INACTIVE | **.821/28** | .815/27 | .783/23 | .842/38 | .833/36 | .750/20 |

Reading: B-cp's contracts price (.045 toward INACTIVE) is the mirror
of A-cp's survivor — contract phrases are a near-pure cp-ACTIVE
indicator on this population. B-eq's bolded cell is the theory test's
point: instruments "survives" on B-eq only as an INACTIVE marker.

## Survivors at the cut, by basis (GEN families)

- A-fx: base_swaption 1.0/4, base_otc 1.0/4, base_special_futures
  1.0/5, base_core_option .846/13. No headline family.
- A-cp: suffix_contract .826/23, base_futures .833/18, base_option
  NEAR .875/16, base_hedge NEAR .923/13, base_special_other 1.0/5,
  suffix_arrangement NEAR 1.0/3, suffix_transaction NEAR 1.0/3.
- B-ir: none (suffix_obligation 1.0/1 and base_basis NEAR 1.0/2 are
  under the firing floor).
- B-fx: none (base_forward_price 1.0/1 under the floor).
- B-cp: none (suffix_instrument NEAR 1.0/1 under the floor).
- B-cr: suffix_contract .880/25, suffix_instrument .857/21,
  base_derivative .909/33, base_forward .889/27, base_swap .842/19,
  base_collar 1.0/7, base_embed 1.0/5 — whole-vocabulary separation,
  read as corpus context, not class evidence.
- B-eq (all toward INACTIVE — the FP account, not evidence):
  suffix_instrument .821/28, suffix_contract .815/27, base_option
  NEAR .857/35, base_basis NEAR .857/35, base_volatility NEAR
  .957/23, base_warrant NEAR .875/8, suffix_agreement NEAR 1.0/10,
  suffix_transaction NEAR 1.0/8, suffix_activity NEAR .800/10,
  base_derivative .861/36, base_forward .833/30.

## Specimens — the false-positive mass, named

Instruments-phrase FP specimens are carried in full (accession,
phrase, context span) in `mining/suffix-account.json` under
`instruments_fp_specimens` for A-cp (11 FP units), B-cp (13) and
B-eq (5 phrase + 3 NEAR). The recurring shapes:

- **Standards prose** (all three bases): SFAS 133 title and adoption
  spans — CIK 5016 FY2000, 97432 FY1998, 940944 FY2000, 106640
  FY1998, 203248 FY2000, 3000 FY1999, 1985 FY1998.
- **Disclosure-regime prose**: CIK 5272 FY1997/1998/2000 (AIG trading
  subsidiaries' VaR and disclosure-amendment text), 70040 FY1997
  (off-balance-sheet financial instruments discussion).
- **Cross-class prose**: CIK 6176 FY2000 (an fx forward-exchange note
  plus a no-trading statement firing on a cp-inactive unit), 16040
  FY2000 Cabot (interest rate / fx programme prose), 773840
  FY1998/1999 (counterparty-credit paragraph), 19704 FY1999 (a metal
  cap/floor cp-active filer's standards prose firing toward
  INACTIVE), 852952 FY2000 (cotton commodity prose).

CP side (lane 06): the A-cp specimens above are the cp account's
named set; the class's priced behaviour is finding 1–2 (contracts
carries, instruments does not).

EQ side (lane 15): this pass's B-eq prices corroborate lane 15's
classified account of record (`pricing/eq-census.md`, section
"Instruments-suffix false-positive account (owner theory test, EQ
side)") from an independent population — lane 15's 675-body all-era
gold corpus against this pass's pre-2001 held bases. The four
families there (comp-plan instruments; debt instruments in eq
windows; equity instruments naming the shares themselves, shape-
priced inside the comp family; non-use statements carrying the
instruments vocabulary — Forrester 1023313 FY2011, lane 15's primary
read, and Roblox 1315098 FY2022, this lane's primary deposit with
lane 15's 5/5 verification) stand as the EQ account; this pass adds
the era price: the mass is already full-size pre-2001, and its NEAR
carriers are the option/basis/volatility families priced above.
Lane 15's warrant/convertible specimens (W1–W3, C1–C6) are likewise
the account of record; this pass's derivation agrees independently
on shape — WARRANT is a MISC base, so the space contains no tight
warrant phrase, only NEAR forms.

## Derivation list and routings

`mining/suffix-derivation.json` is the factored derivation list
(bodies × pooled prefixes, shape riding the body) for lane 02's
re-pointing of any Campbell-seeded pass. The credit_basket bodies
(12 enumerated heads × instrument tails; phrase and NEAR bodies
identical by construction) go to lane 14 with their per-shape counts
from this account; the divergences named earlier stand (credit-linked
noun set and named indices are lane-14-side forms the enumerated
space cannot generate; options-on-credit maps across base_option /
base_swaption × cr prefixes). Convertibles carry no enumerated form
in the generator's cross-product space; their counting home is the
EQ issuer/embedded side under R-B2/R-B7, priced from lane 15's
pieces. Any leaf consequence of this account routes through lane 13.

## Cost account (owner cost frame)

Form (b) throughout — feature extraction so no model is needed at
decision time; the gold (decision-model fill) is sunk and not this
pass's cost. Fetch: the held store (487 bodies, 50,327,552 B) was
already paid under lane 02's harvest; this pass fetched nothing.
Owned compute: 1,240.3 s on MSI for 381 units across the full
enumerated space in both shapes ≈ 3.3 s per unit evaluation,
marginal money cost ~zero after the sunk fetch — against the
decision-model route's $0.000046/decision forever (d1.2). The pass
wins no P/R headline for its headline families (finding 1), and says
so in its own row: its yield is the priced shape split, the survivor
list, and the specimen set, not a new spotter.
