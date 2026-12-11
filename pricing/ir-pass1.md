# IR pass 1 — phrase-form pricing on the prose population (lane 04)

Findings first. The interest-rate class in prose is carried by one form family:
**"interest rate" NEAR swap** — at NEAR width 6 it strictly dominates the flat
phrase "interest rate swap(s)" on every axis (same register behaviour, higher
panel recall at the same false-positive count). The wider compound union buys
**no** additional panel recall over that single NEAR form and more than doubles
its panel false positives; most compound additions are error, not coverage, on
this population. Form-level recall is effectively solved — the core form fires
in 12/12 adjudicated ACTIVE_YE register filings — and the open cost is
document-level false fire in adjudicated non-users (8/25 INACTIVE for the core
form), whose windows are dominated by historical/terminated positions stated
in position language and by POT ("may enter into") language: that residue is
the Tier-2 year-anchor problem, priced below, not a phrase-set problem.
Caption-like "table" forms turn out not to be table-bound: they fire in prose
at 93–100% of their full-text rate and are EFTS-expressible as flat phrases.

## Run of record

- Venue fire on **local-main (MSI)** — the primary route (Colab overflow,
  reopened by owner ruling 2026-11-28, was not needed): run
  `deriv-ir-pass1-20261129T021645Z`, caller `derivative-user:lane-04`.
- Script `pricing/ir_pass1.py`; data `pricing/ir-pass1-data.json` (this pass's
  full per-form record). Population: the 1,000 fixture bodies
  (fix-renderer-10k-htm store), 0 read failures. Panel join: 196 docs
  (86 panel ir=1 / 110 ir=0). Register join: 40 IR-adjudicated docs
  (12 ACTIVE_YE, 25 INACTIVE, 1 EXITED_YE, 2 UNRESOLVED).
- Venue failure history (same cause class as the CP/CR/EQ fires at ~01:58Z):
  the 151 MB fixture upload through the local forwarder was cut mid-stream
  three times — run `deriv-ir-pass1-20261129T015838Z` stranded in `starting`
  when its dispatch client was killed, `deriv-ir-pass1-20261129T020639Z`
  failed "upload fixture.sqlite failed: Connection to 127.0.0.1 closed by
  remote host", `deriv-ir-pass1-20261129T021058Z` failed identically at
  `fixture.part-05` of a 19 MB split-parts manifest. **Fix:** a byte-identical
  complete copy of the store already sat on local-main in the EQ lane's run
  dir (the CR lane's pass1b run uses the same copy); the run of record
  uploads only the small files, links to that copy venue-side, and verifies
  sha256 `e0e9bbf0…f532f` before pricing. The run's exit code is 1 on a
  post-write summary-print bug (`KeyError: 'ph_swaption'`) that fired *after*
  `ir-pass1-data.json` was fully written; the data file validates complete
  (1,000 docs, 0 failures) and is the deliverable of record.
- Caller mint: `derivative-user` was not in the venue caller registry; it was
  added to the loader copy `pipeline/venue/config/callers.json` (+ programmes
  map) from this lane. Per the runner's rule the mint is not complete until
  the platform store is synced — surfaced to main with this report.

## Per-form pricing (headline forms; full 58-form table in the data JSON)

Panel columns are against the panel ir flag on the 196 joined docs
(reference reading, not truth). Register: fired counts over adjudicated docs.

| form | docs | panel tp/fp/fn | register A / I-fired / E |
|---|---|---|---|
| n_ir_swap_w6 — "interest rate" NEAR swap ≤6 | 297 | 77 / 9 / 9 | 12 / 8 / 1 |
| ph_irs — "interest rate swap(s)" | 293 | 75 / 9 / 11 | 12 / 8 / 1 |
| U_compound (all compound phrases) | 358 | 77 / 23 / 9 | 12 / 11 / 1 |
| U_all_headline (compound + NEARs + anchors) | 377 | 78 / 29 / 8 | 12 / 12 / 1 |
| ph_swapagr — "swap agreement(s)" | 185 | 47 / 2 / 39 | 9 / 3 / 1 |
| n_swap_notional_w20 (anchor) | 194 | 55 / 2 / 31 | 7 / 3 / 1 |
| n_swap_fairvalue_w20 (anchor) | 237 | 65 / 7 / 21 | 11 / 8 / 1 |
| n_swap_designated_w20 (anchor) | 180 | 51 / 3 / 35 | 9 / 4 / 0 |
| n_swap_outstanding_w20 (anchor) | 156 | 42 / 4 / 44 | 10 / 4 / 0 |
| n_fwdstart_swap_w10 | 30 | 14 / 0 / 72 | 2 / 1 / 0 |
| ctx_irrisk — "interest rate risk" | 507 | 66 / 55 / 20 | 8 / 14 / 1 |
| ctx_irrm — "interest rate risk management" | 99 | 15 / 6 / 71 | 1 / 3 / 0 |
| t_swap (bare) | 368 | 78 / 27 / 8 | 12 / 12 / 1 |
| t_cap (bare) | 413 | 52 / 42 / 34 | 7 / 13 / 0 |
| t_floor (bare) | 406 | 38 / 36 / 48 | 7 / 8 / 0 |
| tb_derivinstr — "derivative instruments" | 452 | 68 / 37 / 18 | 11 / 13 / 0 |

Reading: the NEAR carrier's panel precision is 77/86 = 89.5% at 89.5% recall
against the panel's own labels; the residual panel "errors" are themselves
partly panel error (below). Widening the class NEAR from 6 to 10 changes
nothing; width 3 loses 2 tp. Adding the class NEARs for cap/floor/collar to
the compound set adds 3 fp and 0 tp (U_compound_plus_classnear tp 79 is the
swap-NEAR's own gain, not the caps': n_ir_cap_w6 alone is tp 18 / fp 6 and
fires in only 1 register ACTIVE doc — IR caps are rare in this population;
ph_ircap fires in 0).

## Priced errors by mechanism

Window-level classification (±350 chars, capped samples) of the headline
union's hits:

- Register ACTIVE docs (96 windows): POSITION 62, HIST_TERM 17, OTHER 12,
  POLICY 1, POT 1, NONUSE 3 — true positions dominate; the HIST_TERM share is
  comparative-period position language inside genuinely active filings.
- Register INACTIVE/EXITED docs (75 windows): POSITION 24, POT 15,
  HIST_TERM 13, NONUSE 11, OTHER 11, POLICY 1. The false-fire mass is
  (a) terminated/prior-year positions narrated in present position language —
  separable only by year anchoring, not by any phrase change; (b) POT language
  ("may enter into interest rate swaps…") — a priced, named mechanism the
  Tier-2 gate must carry; (c) explicit non-use sentences the form cannot see.
  No phrase variant priced this pass removes these without removing ACTIVE
  recall with them (the anchor NEARs at w20 cut register I-fired from 8 to
  3–4 but also cut ACTIVE fired to 7–10 of 12 — that trade is the Tier-2
  combination-pricing question, not a pass-1 adoption).
- Panel-0 docs that fire (48 windows): OTHER 19, POSITION 16, NONUSE 6,
  POLICY 3, HIST_TERM 3, POT 1 — a third of the windows are live position
  language in panel-negative filings (panel false negatives and FX/CP swap
  bleed into the bare forms), so panel fp overstates form error; the register
  is the binding error measure.
- Panel-1 docs that fire (178 windows): POSITION 84, OTHER 34, HIST_TERM 24,
  POT 16, NONUSE 15, POLICY 5 — panel positives are mostly real positions.

## Table-transfer verdict

Caption-like compounds fire in prose (HTML `<table>` spans excised) at
nearly their full-text doc rate: "derivative instruments" 448/452,
"notional amount(s)" 245/262, "cash flow hedge(s)" 244/249, "fair value
hedge(s)" 130/132, "aggregate notional" 45/45, "location and fair value" 2/2.
Only "derivative liabilities" (93/145), "derivative assets" (82/115) and
"interest rate contracts" (20/40) show real table dependence. Verdict: the
table-shaped forms are **not table-bound in 10-K prose** — they live in
narrative notes/MD&A text — and every one is a flat phrase, hence
EFTS-expressible as-is; no NEAR re-formulation is needed for transfer.
Caveat: "prose" here still includes linearized table text that the source
HTML does not wrap in `<table>` tags, so the prose rate is an upper bound.
As IR forms they are class-blind (tb_derivinstr fp 37, the worst of the
large forms) — they belong to Tier-1 USER_ANY, not to the IR set.

## Candidate build-ready IR phrase set

Kept (carriers):
- `n_ir_swap_w6` — "interest rate" NEAR swap, gap ≤6 — primary carrier.
- `ph_irs` — "interest rate swap(s)" — the flat-phrase subset, for EFTS
  shapes that cannot carry the NEAR.
- `n_fwdstart_swap_w10` — forward-starting swap NEAR (fp 0, tp 14).
- `ph_swapagr` — "swap agreement(s)" (fp 2; catches agreement-only docs).
- Zero-fp niche carriers, low volume: `ph_tlock` (treasury lock, tp 5),
  `ph_irfuture` (tp 3), `t_swaption` (tp 3), `ph_ircollar` (tp 2),
  `n_ir_collar_w6` (tp 4).

Kept as the priced anchor layer for Tier-2 ACTIVE gating (not class firing):
`n_swap_notional_w20` (fp 2), `n_swap_designated_w20` (fp 3),
`n_swap_outstanding_w20` (fp 4), `n_swap_fairvalue_w20` (fp 7) — combination
pricing against the carrier is pass-2 work.

Rejected, with reason:
- Bare `t_swap` / `t_cap` / `t_floor` / `t_collar` as class forms — class
  bleed (FX/CP swaps) and homographs (market cap, price/building floor);
  fp 27/42/36 on panel, register I-fired 12/13/8.
- `ctx_irrisk` — risk-factor boilerplate, fp 55, fires in 14/25 INACTIVE.
- `ctx_irrm` as a carrier — recall 15/86 panel; context signal only.
- `tb_derivinstr`, `tb_derivassets`, `tb_derivliab`, `tb_cfhedge`,
  `tb_fvhedge`, `tb_notionalamt` as IR forms — class-blind generics
  (Tier-1 USER_ANY material).
- `ph_irderiv` — "interest rate derivative(s)": tp 18 / fp 3 but fires in
  only 4 register ACTIVE docs against 1 INACTIVE — generic-mention heavy;
  rejected as a carrier, retained as a context candidate.
- `ph_ffswap` (fixed/floating-rate swap variants) and `ph_fra` (forward
  rate agreement): 0 panel tp in this population — unproven, not disproven;
  held out of the build set pending a population where they occur.

## Other-class specimens (specimen hunting only; no other set built)

28 screen hits, mostly false screens (transport/logistics text,
deferred-compensation language). Genuine specimens:

- **Weather derivatives** — accession `0001193125-06-043961`: "various types
  of property and casualty, weather and credit protection to clients. These
  products include structured reinsurance…" — explicit weather-derivative
  product line (reinsurer).
- Freight-derivative adjacency (weak) — accession `0001193125-11-050252`:
  CME Group's ~15% stake in IMAREX ASA, a freight-derivatives exchange —
  an equity stake in a venue, not own use.
- Not other-class (already classes): credit default swaps in a holdings
  table, accession `0000825313-23-000011` (CR); WTI crude futures table,
  accession `0001193125-19-085366` (CP).
- No longevity/mortality, carbon/emissions, variance or correlation swap
  specimens were found in this population.

## What this pass could not price

- NEAR-form occurrence counts (doc-level only this pass) and prose-side
  occurrence counts for the table forms (doc-level only).
- Era-conditional error rates per form beyond doc counts by era (recorded
  in the data JSON; the register's 40 docs do not support era × mechanism
  cells).
- The Tier-2 combination price (carrier × anchor × year-anchor): the
  components are priced singly above; per SPEC §7 the combination must be
  priced before any elimination is adopted, and that is pass 2.
- `ph_ffswap` / `ph_fra` — absent from this population, so unpriced rather
  than rejected on evidence.
- EX-13 document-set effects: the population is primary documents only.

## Restart-reconcile disposition (2026-11-29)

The VM restart at 2026-11-29T02:26:43Z left one orphan under this programme: the lane-04 deriv-ir-pass1 run on local-main, ~9 min old at detection, no owner set planted. Disposition: **COLLECT — no re-drive.** The orphan is the pass's run of record (`deriv-ir-pass1-20261129T021645Z`, started 02:16:45Z, 521 s wall): its venue-side record had not settled when the restart severed the connection, so it read as in-flight. Its product was already collected by the lane before the restart — `pricing/ir-pass1-data.json` fully written and validated on the venue, read back, and committed with this report at `8f9a2a7` (the run's exit 1 was the post-write summary-print bug noted in the venue record above, after the data was complete). Re-driving would duplicate a completed, validated pass; nothing from the orphan remains outstanding.
