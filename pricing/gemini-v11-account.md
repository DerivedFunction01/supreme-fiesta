# Gemini v1.1 dimension scorer — bake-off pricing on the register basis (lane 03, successor seat)

## Findings

- The v1.1 dimension scorer is priced fresh on the
  register basis, thresholds re-fit on our gold:
  run `derivative-mining-v11-20261203T123755Z`
  (local-main — azure read gone at commission time,
  so the commission's lane-02-placement fallback
  carried it; run record is the placement evidence),
  instrument `pricing/v11_scorer_price.py`, data at
  `pricing/gemini-v11-price.json`. Basis: file-order
  head labels over the staged current-gold snapshot
  (knowns md5 7ceaa2edca42fee5f7562595565f9261;
  5,512 decided filings on that snapshot — the
  register grew past the commission's 4,411 between
  commission and fire), bodies the seen-pass1
  packets: 1,428 decided filings packet-covered and
  priced. Protocol is the candidate's own eval form
  re-based: sha1(cik)%5 CIK-grouped folds,
  out-of-fold scores, per-class L2 (ir 5.0, else
  2.0), ACTIVE threshold swept 0.25–0.70 on pooled
  OOF scores, chosen by Youden's J; EXITED by the
  package's fixed rule (p_exited ≥ 0.45, not
  ACTIVE). Base features are our leaf-hit vectors
  (harvest/leaves.json leaves of the class plus the
  gen shared leaves, evaluated offline over the
  packet) — the cascade's input layer, the closest
  reproducible analogue of their cascade features,
  whose aggregate form is lane 02's production
  internal and not a shipped artifact. Their
  multi-class J and HMM smoothing ride unshipped
  modules and are not reproduced (their own
  raw↔HMM delta is ≤0.007 J on their basis); the
  price is precision / recall per era × class
  against the MODELS.md adoption bar in headline
  form (P and R both ≥ 0.80).
- **The scorer does not reach the bar in ir, fx, or
  cp, and the dimensions add almost nothing on our
  gold.** Overall ACTIVE prices (full form): ir
  P .657 / R .890 (thr .275), fx P .695 / R .828,
  cp P .695 / R .812 — recall at bar, precision
  well under it. Against the base (leaf features
  only), the 26 dimensions move Youden's J by
  ir +0.022, fx +0.014, cp +0.004, cr +0.003: the
  package's dimension ΔJ claims (+0.038 prose ir,
  +0.065 reporting cr, +0.048 all-dims cp) do not
  reproduce at anything like their size on this
  basis; the scorer's power is in the leaf base,
  not the dimensions.
- **CR reaches the bar overall — as a fas133
  price.** Full form cr P .800 / R .857, expressible
  form P .816 / R .857. But 87 of cr's 98 covered
  ACTIVE filings are fas133 (that cell: P .819 /
  R .885, at bar); pre2001 carries 4 actives,
  offsetting 2, asu 0. The CR price is one era's
  price and is staged as such, not as a class
  price.
- **The two unexpressible dimensions are free to
  exclude.** The expressible-only form (24 dims)
  matches or beats the full form on ir (J .680 vs
  .673) and cr (.843 vs .841) and sits within .003
  on fx and cp: p_cp_matrix and e_sfas119 carry no
  measurable price on our gold, so the architecture
  ruling's exclusion costs the candidate nothing.
  They are priced as unexpressible cells in the
  account below, not as failures, per the
  commission.
- **The EXITED leg prices at zero.** At the
  package's fixed exited rule the scorer predicts
  EXITED_YE nowhere out-of-fold — recall 0.0 in
  every class and form, on covered EXITED
  populations ir 36, fx 39, cp 20, cr 4. The
  candidate as thresholded is an ACTIVE-vs-rest
  instrument; its exited threshold (0.45, fit on
  their basis) never fires on ours. EXITED remains
  a combination verdict in the register's form;
  nothing in this candidate prices it.
- **Era shape:** the scorer carries pre2001 and
  fas133 (recall .84–.93 at P .65–.77) and degrades
  across fas161 and asu (ir asu P .420 / R .656;
  fx asu P .429 / R .581) — the modern eras are
  where it is weakest, concordant with the
  register's own era profile. The one modern cell
  at bar, cp asu (P .818 / R .857, 21 actives),
  does not cure the CP temporal named gap: the
  candidate's own temporal_2020plus_j stands at
  0.0 on its fit, a forward-temporal validation;
  our asu cell is a within-era out-of-fold price
  on 189 filings and is a different measurement.
  The gap stands as named.
- **EQ stands as a named gap, unfitted.** The
  candidate's EQ head is unfit on its own basis
  (J 0.0 in every cell); no threshold price is
  manufactured for it here. Its covered population
  on our gold, for the bake-off's sizing: 1,428
  filings, ACTIVE by era 34 / 84 / 23 / 21 / 18,
  EXITED 3 / 9 / 1 / 5 / 4.
- **Cascade comparison, same labels, same
  population:** the boolean cascade's leaf-union
  stage (predict ACTIVE iff ≥1 class leaf fires)
  prices at recall .99–1.00 and precision
  ir .325, fx .328, cp .263, cr .093 — a recall
  instrument, as the cascade's first stage is
  designed to be. The scorer trades that recall
  (.81–.89) for roughly double the precision
  (.66–.70; cr .80). Neither reaches the bar as a
  standalone ACTIVE decision in ir/fx/cp; the
  comparison is staged for the bake-off as
  priced, not resolved here.

## Expressibility account, per dimension

Form key: a dimension is EFTS-expressible when its
value is a hit-set membership of an EFTS query
(phrase, NEAR, AND of phrases, or a date slice) —
a feature the evidence route can serve. All 26
dimensions compute offline from body text; the
account is about the evidence form, not the
computation.

- firm (7): var_debt, no_debt, for_ops, for_debt,
  purch_obl, passthrough, conv_buyback — phrase
  sets; expressible as phrase leaves / hit sets.
- reporting (6): deriv_bs, item305_tab —
  phrases, expressible. oci_cfh, lvl2_fv, isda_csa,
  item305_hypo — document-level AND of phrase
  sets; expressible as AND queries (hit-set
  intersections), not as single leaves.
- prose (7): eff_fix, fx_named, tense_fut,
  zero_bal, policy_only — phrase sets, expressible.
  rate_lock — phrase set, expressible as a feature;
  the intake's standing caution rides it (the
  counter-specimen class: a rate-lock leaf prices
  only in a usage construction, never on the bare
  name — as a scorer feature it is the package's
  form and is priced as such, not staged as a
  leaf). cp_matrix — NOT expressible: a
  document-level co-occurrence matrix whose second
  leg is a substring stem ("hedg"), which no EFTS
  query carries; priced as an unexpressible cell.
- era (6): asu_2017, libor_sofr, vppa — phrase
  sets / AND forms, expressible. mod, asu —
  fiscal-year gates; expressible as EFTS date
  slices, not leaves. sfas119 — NOT expressible as
  extracted: a fiscal-year gate conjoined with a
  document-level co-occurrence, in the pre-2001
  slice where the evidence route's date form does
  not reproduce the fiscal-year boundary; priced
  as an unexpressible cell.

## Run and placement notes

- First fire `derivative-mining-v11-20261203T123240Z`
  failed at import: the venue container's python3
  carries no numpy. The instrument was rewritten
  pure-stdlib (sparse multinomial logreg, process
  pool; the delta runs' standing form on this
  venue) and re-fired under the same job; the
  sealed run.sh was not altered — the instrument
  is an upload, outside the seal. Second fire's
  instrument ran green (25 s); its gitback push
  was rejected because the failed first fire's
  readback branch already existed, so collection
  rode the venue run directory directly,
  byte-exact (price json md5
  dc92b8c9d1c6b2fa061ef0c93c3075bf).
- Coverage bound: 1,428 of the snapshot's 5,512
  decided filings are packet-covered; the rest are
  unpriced here and no figure extrapolates to
  them.
- Environment correction (2026-12-03, after the
  owner's word): the numpy absence above was this
  seat's job form, not the repo. The repo declares
  its environment in pyproject.toml (numpy==2.1.3
  among nine pins) and builds it into var/venv via
  init_venv.py; venue jobs are to run repo code
  with that venv's interpreter. The v11 job ran the
  instrument under the venue's system python
  instead. Verified the same day: run
  `derivative-mining-venvcheck2-20261203T134133Z`
  built var/venv from origin master's pyproject on
  the venue and imported the pinned stack
  (numpy 2.1.3, scipy 1.14.1, duckdb 1.1.3), exit
  0, readback `lane-03-venvcheck2-readback`. The
  priced figures stand as produced — the
  pure-stdlib instrument is the run of record;
  the correction governs this seat's job form from
  here, not the price.

## Checklist reconciliation

- Checklist reconciliation: against
  `pricing/acct-cik-checklist.md` (basis of record
  2026-11-30: 4,695 gold rows over 939 filings,
  4,669 decided) — this pass's basis is the
  2026-12-03 snapshot above (5,512 decided
  filings; 1,428 packet-covered priced). No
  checklist cell changes state: a candidate
  pricing tests no class × lifecycle cell to the
  floor form, and the scorer's weakest era cells
  (ir/fx offsetting and asu) sit in exactly the
  cells the checklist carries as below-floor, so
  those prices inherit the thin-gold caveat the
  checklist already records. The EXITED zero
  above is concordant with the checklist's EXITED
  line (a combination verdict, never a single
  detector) and moves no cell.

## Disposition

- Returned to lane 13 for the bake-off: per
  era × class precision/recall for the base,
  full, and expressible-only forms against the
  0.80 headline bar; the expressibility account
  per dimension with the two named unexpressible
  cells; the CP temporal dimension and the EQ
  head as named gaps with their populations; and
  the leaf-union cascade comparison on the same
  labels. The candidate's priced shape on our
  gold: a recall-strong, precision-short ACTIVE
  scorer in ir/fx/cp, at bar only in cr's fas133
  cell, with a zero-priced EXITED leg and
  dimension contributions an order below the
  package's claims.
