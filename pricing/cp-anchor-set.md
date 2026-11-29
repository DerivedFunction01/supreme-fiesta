# CP priced positive-use anchor set — lane 06 supply for lane 02's NEAR leaves

Requested by lane 13 under the NEAR-draw form (SPEC §7, commit
2c43015). Every price below is from lane 06's passes on the
213-accession register CP basis (62 gold positives: ACTIVE_YE +
EXITED_YE; 151 INACTIVE; priced at pass 1, grown-base caveat in
`pricing/cp-form-satisfaction.md`), except where a row names its
own basis. Widths are token windows. Machine form:
`pricing/cp-anchor-set.json`.

## 1. The context side — the 16 specifics

crude oil, natural gas, heating oil, gasoline, gold, silver,
copper, aluminum, corn, wheat, soybeans, cattle, coffee,
electricity, coal, propane. The NEAR leaves pair a specific (or a
commodity-related word: commodity, commodities) on one side with
an instrument suffix on the other. Specifics context is uniformly
stronger than related-words context at the same width.

## 2. NEAR-priced anchors (pooled; per-era in the JSON)

| anchor | width | P | R | tp/fp |
|---|---|---|---|---|
| specific NEAR swaps | 8 | 1.000 | .226 | 14/0 |
| specific NEAR swaps | 20 | .900 | .290 | 18/2 |
| specific NEAR contracts | 8 | .667 | .581 | 36/18 |
| specific NEAR contracts | 20 | .634 | .726 | 45/26 |
| specific NEAR instruments | 8 | .652 | .242 | 15/8 |
| specific NEAR instruments | 20 | .625 | .403 | 25/15 |
| related NEAR swaps | 8 | .760 | .306 | 19/6 |
| related NEAR contracts | 8 | .387 | .935 | 58/92 |
| related NEAR contracts | 20 | .355 | .984 | 61/111 |

Era behaviour lane 02 must carry into the leaves: **specific NEAR8
swaps holds P 1.000 in every era that fires** (pre-2001, FAS 133,
FAS 161, offsetting; ASU no fires on this basis). Specific NEAR8
instruments is P 1.000 in FAS 161 (R 1.000 on that thin cell) and
offsetting. Specific NEAR8 contracts is P 1.000 in the offsetting
cell. **In the ASU era no suffix form spots CP at any width** —
bare or contextual — so ASU leaves built on these anchors price
as draw sources, not detectors.

## 3. Options anchor (the draw shape for the options family)

specific NEAR8 option/options, plus a hedging/derivative anchor
within 20 of the option form:

- agriculture + metals combined: **P 1.000, R .081 (tp 5, fp 0)**
- agriculture alone (corn, wheat, soybeans, cattle, coffee):
  P 1.000 (tp 2, fp 0) at both the bare NEAR8 and anchored forms
- metals alone (gold, silver, copper, aluminum): NEAR8 P .750
  (tp 3, fp 1) → anchored **P 1.000 (tp 3, fp 0)**
- mechanism vocabulary (strike, exotic, barrier, knock-in/out,
  lookback, asian) is context only: standalone P .411, and the
  mechanism-tightened combo keeps P 1.000 at tp 3 — it never
  spots CP alone and no leaf should be built on it unpaired.

## 4. Position-statement and designation anchors (bare forms)

- **Futures stance form** (the filer's own position language —
  purchases/sales/positions held — as against CFTC-frame text):
  P .875 / R .226, adopted as a tree leaf in pass 2. The raw
  futures phrase without the stance reading prices P .679 / R
  .306; the stance split is what carries the ACTIVE side.
- **Designation language** binds FAS 133 onward only (lane 03's
  era finding, carried in the tree): "designated" NEAR a CP
  instrument form is an anchor from 2001; before 2001 the era's
  anchors are notional and fair-value position statements.
- **Union + specific-list** (the tree's union set plus the
  specific-commodity list form): P .632 / R .887.
- **Era pair, pre-2001**: union + list + (`futures contracts` +
  `forward contracts`): **P .843 / R .956** — the pair is a
  combination anchor; pooled, `forward contracts` alone carries
  IR/FX bleed and is not a CP anchor outside the pair.
- **Count anchors, pre-2001 only** (count form, not NEAR):
  total battery hits T≥6 → P .721 / R 1.000; FY1996–97 T≥4 →
  P .909 / R 1.000, on the at-floor pre-2001 population.
- **Extraction shortlist, pre-2001 only**: 38 era phrase forms
  (list in `pricing/cp-extract3-results.json`) whose union
  prices P .842 / R .941 on the untouched FY1999–2000 holdout.

## 5. Form census — gold satisfaction per instrument family

Gold specimens carrying the form / INACTIVE filings firing it,
213 basis (`pricing/cp-forms-results.json`). This is the
needed-side map for the draw's second wave: the tail families'
specimens price against the §2–§3 anchors (basis swaps against
specific NEAR swaps; written calls against the options combo;
spot deferred forwards against specific NEAR contracts;
participations against the forwards/futures head forms).

| form | gold | INACTIVE fires |
|---|---|---|
| forwards | 38 | 32 |
| futures | 36 | 16 |
| swaps | 20 | 1 |
| collars (incl. zero-cost/costless) | 13 | 9 |
| participations | 9 | 10 |
| caps/floors (contract forms) | 6 | 7 |
| options on specifics | 4 | 1 |
| basis swaps | 4 | 3 |
| written calls | 3 | 1 |
| spot deferred forwards | 2 | 0 |
| total return agreements | 2 | 3 |
| contracts for difference | 0 | 0 |

## 6. Negative anchors — forms that do not carry ACTIVE price

Bare suffixes collapse after pre-2001 (pooled: instruments
P .297, contracts P .296, swaps P .393; ASU-era precision .027 /
.027 / .000). "commodity instruments" is the best bare
instruments bigram and still weak (P .667 / R .194). Generic
instrument forms are reported with the context combination that
prices them (§2), never as standalone evidence — a leaf built on
a bare suffix is a leaf built on the FP mass priced in
`pricing/cp-instruments-fp-account.md`.
