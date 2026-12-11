# IR instrument-form satisfaction — lane 04's supply for the register seat's account

Joinable form: `pricing/ir-form-satisfaction.csv` (30 rows, built by
`pricing/build_ir_form_satisfaction.py`). Three legs per form, kept
separate in the CSV because they measure different things:

- **EFTS population** — filing counts from lane 02's merged counts
  table (2001–2025, 10-K + 10-Q + EX-13), plus the lane-04 existence
  tranche for forms that had no leaf (below).
- **Register mentions** — the current register (385 IR keys,
  last-in-file) whose ir evidence text mentions the form, by state.
  A mention in evidence is an upper bound on specimens, not the form
  grounding the verdict: collars are the standing example (48
  mentions, 41 of them in INACTIVE evidence — policy and other-class
  collars carried in the ir read).
- **Priced bases** — lane 04's own passes over the fixture population
  (register join 150 at pass 3), where the form was priced as a leaf.

## Findings

**Every form family the commission named exists in EFTS, and most
already carry gold.** Collars (EFTS phrase 8,083; 48 register
mentions), swaptions (8,641; 11 mentions, 9 ACTIVE), Treasury locks
(9,062; 4 mentions, 2 ACTIVE), basis swaps (6,397; 5 mentions),
FRAs (881 — the thinnest leafed phrase in the class; 6 mentions,
all ACTIVE, four of them one filer, 5272). The class's thin tail is
real but populated; nothing named is a phantom.

**Corridors exist in gold and had no leaf.** Two register keys,
both ACTIVE — 731939 FY1998 and FY1999 — evidence interest rate
corridors, and the 210-leaf vocabulary carries no corridor leaf at
all. The form was invisible to the counts table, not absent from
the filings; the existence tranche (below) leafed it and counts
408 filings (2001–2025). Its gold is pre-2001, the era the counts
table does not cover — the register census, not EFTS, is its
existence proof for the era that holds it.

**The zero-gold generator space is named, and EFTS has settled
which of it exists.** The existence tranche (29 leaves, lane 02's
harvest form, counts only, run `deriv-ir-formexist-20261129T185955Z`,
exit 0, 1,299 s; counts deposited at
`pricing/ir-form-existence-counts.json`) counted every zero-gold
and unleafed form over 2001–2025. Verdicts:

- **Exist in EFTS, zero gold — draw targets:** callable swaps
  (592 filings), constant-maturity swaps (468), amortizing swaps
  (459), cancellable swaps (173), zero-coupon swaps (126),
  extendable swaps (71 — plural surface only; the singular phrase
  counts 0), knock-out swaps (26). Plus two surfaces over families
  that already carry gold under another name: "swap option(s)"
  (2,484 — the swaption family's synonym, which the register's
  evidence never uses) and "treasury rate lock(s)" (3,396 — the
  treasury-lock family's variant surface). Corridors, golded but
  unleafed, count 408.
- **Do not exist under the named form — vocabulary ghosts:**
  accreting swaps (0 singular, 0 plural across 25 years and three
  form types) and range-accrual swaps (0/0; the bare "range
  accrual" term counts 58, which is the structured-note space, not
  an interest rate swap form). Neither should be drawn against or
  emitted as a generator candidate in this form.
- The generic "rate lock(s)" surface counts 26,425 — the mortgage
  pipeline's mass, context-bound under the generic-instruments
  rule, and the EFTS-scale confirmation of the IRLC tail's size.

**The swap base is the mass centre by an order of magnitude** —
the plain phrase evidences 221 of 385 register keys (121 ACTIVE),
EFTS 295,064 filings for the two phrase leaves — and every other
family is one to two orders smaller. That is the diversity fact
for the ML pipeline (owner direction, recorded in the lane file):
unstratified extraction or drawing over this gold re-finds swaps
only. The form families in the CSV are the strata; per-family
quotas and per-family novelty tracking are the corrective form.

## Gold mass per form family (register mentions, unique keys)

| family | mentions | ACTIVE / INACTIVE / EXITED |
|---|---|---|
| swap base (plain phrase) | 221 | 121 / 91 / 9 |
| swap agreements | 46 | 35 / 7 / 4 |
| collars | 48 | 7 / 41 / 0 |
| ccirs / cross-currency | 18 | 15 / 3 / 0 |
| caps | 18 | 12 / 5 / 1 |
| pay/receive fixed | 12 | 12 / 0 / 0 |
| swaptions | 11 | 9 / 2 / 0 |
| rate locks (generic surface) | 11 | 9 / 2 / 0 |
| IRLC / lock commitments | 7 | 7 / 0 / 0 |
| forward-starting | 6 | 4 / 1 / 1 |
| FRA | 6 | 6 / 0 / 0 |
| basis swaps | 5 | 3 / 2 / 0 |
| treasury locks | 4 | 2 / 2 / 0 |
| futures | 4 | 4 / 0 / 0 |
| floors | 3 | 3 / 0 / 0 |
| corridors | 2 | 2 / 0 / 0 |
| amortizing / accreting / callable / extendable / cancellable / zero-coupon / CMS / range-accrual / knock-out swaps; swap options | 0 | — |

## Novelty yield per family — lane 04's rounds (pass 1 → 2 → 3 → 3b)

- **swap base** — no new form since pass 1. Pass 3's novelty was
  the CCIRS naming boundary (R-B1 v2, adopted at RULES v10): a
  distinction inside the family, not a new instrument.
- **mortgage pipeline tail (IRLC)** — pass 3b's new family, the
  only genuinely new instrument family in the lane's recent rounds;
  it closed the carrier's register recall gap (47/47).
- **caps / floors** — no new instrument form; pass 3's novelty was
  the EQCAP false-friend class on the NOT side.
- **forward-starting** — priced since pass 1; no new form.
- **collars, swaptions, treasury locks, basis swaps, FRA,
  corridors, futures** — no lane-04 pricing round has targeted
  them; their specimens arrived through register reads (round 1a
  residue reads surface swaption positions, per the register's
  resolver lines), so their novelty yield is register-side, still
  live, and unmeasured by this lane's passes. They are the tail
  the form-stratified draws exist to reach.

## What this supply does not settle

- Mention counts are not specimen counts where the form must
  *ground* the verdict; lane 13's head/tail split should read the
  ACTIVE-mention column as the specimen ceiling per form.
- EFTS counts cover 2001–2025. Pre-2001 existence rests on the
  register census (corridors, floors and FRA gold is concentrated
  there) and lane 03's pre-2001 store, not on the counts table.
- The register is live: this census ran against 385 current IR
  keys on 2026-11-29 and will drift as reads land; the builder
  script re-derives every number from the register and counts
  files as they stand when run.
