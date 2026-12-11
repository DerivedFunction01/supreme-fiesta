# CP false-positive account — the "instruments" suffix (lane 06)

CP side of the owner's theory test ("instruments" as a suffix
ties to derivatives except in commodities and equity, where
false positives live). Lane 03 runs the priced cross-class test;
this is the CP exception account it reads. Script
`pricing/cp_instruments.py`; run
`derivative-cp-instruments-20261129-20261129T171529Z`, MSI,
exit 0; data `pricing/cp-instruments-results.json`. Basis: the
213 register CP accessions with packed bodies (36 register rows
grown since the pack have no body and stand outside this
account, named in the data file).

## The CP verdict on the theory: confirmed, and stronger than pooled

In CP the suffix does not tie to a position — not even with the
derivative prefix:

| form | df | precision | recall | tp | fp |
|---|---|---|---|---|---|
| financial instruments | 201 | .299 | .968 | 60 | 141 |
| derivative instruments | 120 | .333 | .645 | 40 | 80 |
| debt instruments | 72 | .250 | .290 | 18 | 54 |
| hedging instruments | 46 | .391 | .290 | 18 | 28 |
| equity instruments | 34 | .147 | .081 | 5 | 29 |

`derivative instruments` fires in **80 INACTIVE filings**
against 40 ACTIVE ones, spread across every era (pre-2001 16,
FAS 133 20, FAS 161 15, offsetting 13, ASU 16) — the failure is
not an era accident. No instruments-suffixed form is CP
evidence in any combination this lane would carry; the forms
enter the CP account as exceptions, priced, not as pooled
error.

## The FP shapes (426 firing contexts over 107 INACTIVE filings)

Named from the contexts, in mass order:

1. **Neighbour-class policy description.** The filer uses IR
   or FX derivatives and describes them generically —
   "currency hedges and interest rate swaps to hedge known
   market exposures; terms of derivative instruments are
   structured to match the terms of the risk…" — the largest
   shape. The instruments form is class-blind prose over
   another class's position.
2. **Standards title and adoption prose (~17%).** SFAS 133 is
   literally titled "Accounting for Derivative Instruments
   and Hedging Activities"; every adoption note and policy
   summary quotes it, position or none.
3. **Express non-use statements (~12%).** "The Company does
   not hold or issue derivative financial instruments for
   trading purposes" — the form inside a negation, the
   Bonanza shape in instruments dress.
4. **Fair-value-of-financial-instruments boilerplate.**
   The SFAS 107/159 disclosure every filer prints; this is
   the whole of the `financial instruments` mass (df 201 of
   213, P .299).
5. **Neighbour-class instruments proper (~3%).** Mortgage
   rate-lock commitments and loans held for sale described as
   derivative financial instruments in CP-inactive filings —
   type specimen 0000799292-05-000016 (FY2004, 12 occurrences).
6. **Debt-instrument and embedded-derivative review prose;
   equity/issuer instruments (~1% each).** Financing
   instruments and the review of their terms, not positions.

Named heavy FP specimens for lane 03's pass: 0000799292-05-
000016 FY2004 (12 occurrences, shape 5), 0000897723-11-000023
FY2011 (8), 0000720005-07-000143 FY2007 (7), 0000042888-03-
000007 FY2002 (5; shapes 1–3 in one filing).

## The NEAR matrix — context does not save the suffix (owner's follow-up, priced)

Priced on the same basis (`pricing/cp_nearsuffix.py`; run
`derivative-cp-nearsuffix-20261129-20261129T174853Z`, MSI,
exit 0): commodity context at NEAR8 / NEAR20 against each
generic suffix, vs the bare suffix alone. Two context sides —
the specifics (16-list) and the commodity-related words
(prices, price, inventory, inventories, supply, supplies,
production, purchases, demand, consumption, volumes, costs).

| form | bare P / R | + related NEAR8 | + specific NEAR8 | + specific NEAR20 |
|---|---|---|---|---|
| instruments | .297 / 1.000 | .402 / .661 | .652 / .242 | .625 / .403 |
| contracts | .296 / .984 | .387 / .935 | .667 / .581 | .634 / .726 |
| swaps | .393 / .565 | .760 / .306 | **1.000 / .226** | .900 / .290 |

Readings:

- **Instruments is unsalvageable by context.** The tightest
  commodity context (specific NEAR8) reaches only P .652 and
  pays for it with recall .242 — the suffix itself is the
  defect, exactly as the FP shapes above say: the word lives
  in standards titles, non-use statements and neighbour-class
  prose, and proximity to a commodity word does not change
  which of those it is.
- **Contracts is middling:** specifics context buys P .667 at
  R .581 — a combination member at best, never standalone
  (the generic-instruments rule in priced form).
- **Swaps is the suffix that behaves:** bare swaps mass is
  IR/FX bleed (P .393), and a specific within 8 tokens strips
  it entirely — **P 1.000** (tp 14, fp 0) at R .226; NEAR20
  P .900 / R .290. This is the pass-2 specific-NEAR form
  confirming from the suffix side.
- **Related-words context is uniformly weaker than specifics
  context** (instruments .402 vs .652; swaps .760 vs 1.000):
  prices/inventory/supply prose is commodity-adjacent mass,
  not position language — the draw specification's NEAR
  combination rides specifics for the same reason.

Per-era cells are in the run's results file (readback pending
at this writing; the pooled matrix above is from the run's own
output).

## What this prices into

The CP tree carries no instruments-suffixed leaf, and this
account is the priced reason: any future instruments form
proposed for CP enters against these exceptions explicitly.
The account prices into this lane's next pass report (the
repack-and-reprice) as part of the frame/stem FP stages.

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory re-checked, first edition dated
2026-11-29 (unchanged). Gaps found: none new.

## Per-era cells (appended 2026-11-29, on the readback's collection)

Data: `pricing/cp-nearsuffix-results.json` (run
`derivative-cp-nearsuffix-readback-20261129-20261129T175116Z`,
complete exit 0; collected under the restart reconciliation).
The pooled readings split by era into one shape: **the bare
suffix forms are a pre-2001 phenomenon.** Bare precision by
era — instruments .652 / .108 / .156 / .206 / .027; contracts
.643 / .091 / .161 / .200 / .027; swaps .733 / .133 / .385 /
.400 / .000 (pre-2001 / FAS 133 / FAS 161 / offsetting / ASU).
From FAS 133 on, the suffix mass is neighbour-class prose,
and in the ASU era every suffixed form is at or near zero —
no suffix form spots ASU CP at all, which is the starved
cell's vocabulary problem stated from the suffix side.

Specifics context holds its precision in the middle eras
where the pooled number averages it away: swaps + specific
NEAR8 is P 1.000 in pre-2001, FAS 133, FAS 161 and offsetting
alike (R .178 / .250 / .800 / .143); instruments + specific
NEAR20 in FAS 161 is P 1.000 / R 1.000 (tp 5, fp 0) and
instruments + specific NEAR8 the same. Contracts + specific
forms hold .43–.74 precision pre-2013 and also die in ASU
(tp 0). The era law for the matrix: context rescues the
suffixes exactly in the eras where designated-hedge prose
names the specific commodity next to the instrument; the ASU
era's CP users write neither form.
