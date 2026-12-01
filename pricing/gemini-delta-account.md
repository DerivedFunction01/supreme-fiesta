# Gemini delta pricing account — chained-NEAR, refusal seats, zone beacons (lane 03, successor seat)

## Findings

- All three families are priced fresh on the register
  basis, run `derivative-mining-delta1-20261201T125432Z`
  (local-main, ran-green, readback
  `lane-03-delta1-readback`), instrument
  `pricing/gemini_delta_price.py`, data at
  `pricing/gemini-delta-price.json`, candidate sets at
  `pricing/gemini-delta-candidates.json`. Basis: labels
  are file-order heads keyed (cik, fiscal_year,
  risk_class) over the staged current-gold snapshot
  (knowns md5 c263c17c921210ae7a524bf70718f39c; 2,080
  decided filings on that snapshot), bodies the
  seen-pass1 packet store — 1,251 decided filings
  packet-covered and priced (1,539 packet dirs in the
  clone). None of the package's figures is carried:
  its labels ride the discharged dedupe and its
  scripts do not share one N, as the intake records.
- **Family 1 — the composed form is the candidate and
  it is weaker than the mirror everywhere, exactly as
  the semantics ruling predicts.** Priced in both
  forms per construction × era × class (ir / fx / cp,
  the classes the package defines sets for). On
  whole-era totals no composed construction reaches
  the precision shape (best: ch_not_val|ir 176 act /
  18 inact / 10 ex, .863; ch_deriv|ir .825; ch_not|fx
  .802) — while the shared-middle mirror, which EFTS
  does not execute, shows 18 era cells at the shape,
  including ch_not_val|ir .909 and ch_deriv|fx .967
  on totals. That contrast is the ruling's content
  measured: the mirror's precision does not transfer,
  and no leaf in this account is priced on it.
- **Era-scoped, six composed leaves do meet the
  shape** (ACTIVE support ≥ 3, ACTIVE share ≥ .90)
  and are the staged candidate set, each carrying
  both forms' prices: ch_cpcr|fx|fas133 (45/4/0,
  .918), ch_deriv|fx|fas133 (36/3/1, .900),
  ch_deriv|ir|fas133 (34/2/1, .919), ch_deriv|ir|
  fas161 (13/1/0, .929), ch_not|fx|fas161 (12/1/0,
  .923), ch_not_val|fx|fas161 (12/1/0, .923 — the
  same firings as ch_not there; the val leg adds no
  exclusion in that cell). The shape lives in the
  fas133/fas161 eras; pre2001, offsetting, and asu
  cells of every composed construction fall below it,
  ch_neg and ch_asu price as broad non-precision
  populations in both forms (composed ch_neg|ir
  80/549/15), and ch_exit is thin everywhere. The
  staged leaves are era-scoped leaves, not
  constructions: their whole-era totals stand below
  the shape and are carried in the candidate set so
  the scoping is on the face.
- **Family 2 — the refusal seats price as thin, clean
  screens; three of seven never fire.** Over ir keys:
  not_party clears 2 (0 ACTIVE errors), not_anticipate
  clears 2 (0), option_not_obligation clears 3 (0) —
  each with the script's guards, each error-free on
  this population, each too thin to carry weight
  beyond its count. or_entering and prior_repayment
  fire nowhere; the fixed-to-fixed CCIRS seat fires
  nowhere on ir keys and nowhere on fx keys either —
  on this basis the seat has no population to price,
  so its R-B1 question (a filing whose own text
  describes the interest exchange) does not arise:
  no filing in the covered population carries the
  seat's text form at all. The screens are returned
  as candidate screens with cleared / error counts;
  a screen's price is its cleared population, and
  none of these overrides a carried position — no
  ACTIVE firing stands against any seat.
- **The on-occasion seat prices at zero population
  and is returned unseated.** Its raw literal forms
  occur in exactly 2 covered filings (940944/1999 and
  97854/1996, both ir INACTIVE, both pre2001), and in
  both the script's guards exclude the seat: each
  filing carries a notional anchor (f_tn fires,
  ch_not fires in both forms) and forward structure
  (f_fwd fires) — the periodic language sits inside
  filings with carried IR structure, and the guarded
  seat fires nowhere (0 cleared, 0 errors). The two
  core specimens do not instantiate the seat at all:
  neither 1275101 (2018 ir ACTIVE_YE) nor 313337
  (2009 ir ACTIVE_YE) carries either literal form in
  its packet — 313337's "from time to time" instances
  are bank-borrowing and forward-looking-statement
  boilerplate, not the seat's text. The new claim
  therefore has no priced population on the register
  basis in its defined form: it neither clears nor
  errs, and it seats nothing. It is listed in the
  candidate file as unseated, with both raw rows, for
  lane 13's staging decision.
- **Family 3 — beacons price as routing burden only,
  and the burden is wide.** Zone presence over the
  1,251 priced filings: Z_ITEM8 1,217, Z_FV_NOTE 881,
  Z_DERIV_NOTE 685, Z_ASU_POLICY 474. Per beacon ×
  class, document-AND and W=150 counts by label are
  in the data file; the routing populations are
  label-mixed at document level almost everywhere
  (e.g. "fair value of financial instruments" routes
  ir 172 act / 107 inact / 18 ex at AND), narrowing
  at W=150 without becoming labels ("derivative
  instruments and hedging activities" W=150 ir
  50/3/4; "hedge ineffectiveness" W=150 ir 20/0/0,
  fx 20/0/0 on 38 docs — the purest routing
  population in the set, still returned as routing
  evidence, not a leaf). No beacon is emitted as a
  candidate, per the commission: a beacon routes, it
  does not score.

## Basis and form notes

- Chain gates (f_tn, f_fwd, hp) port the cascade's
  forms with has_triple_near in the register's cured
  pairwise form (mining/section_anchors.py); the
  seat guards ride the script's shared-form ch_not,
  as scripted. The two-forms ruling governs family
  1's constructions; the seats' single scripted form
  is unchanged by it, and the CCIRS seat's chain
  guard is the script's.
- Era staging for chain leaves uses the same
  precision shape the totals were tested against
  (support ≥ 3, share ≥ .90), applied per era cell;
  the candidate set carries each staged leaf's era
  cell, its whole-era totals in both forms, and its
  shared-form cell, so no staged price hides its
  scoping.
- Coverage bound: 1,251 of the snapshot's 2,080
  decided filings are packet-covered; the remaining
  filings' keys are unpriced here, and no figure in
  this account extrapolates to them. Cr and eq keys
  carry no construction in the package (its sets
  define ir / fx / cp) and are not priced; the seats
  are ir-text forms, priced on ir keys with the
  CCIRS seat's fx firings counted as a secondary
  line (zero).

## Disposition

- The priced account and candidate sets return to
  lane 13 for staging: six era-scoped composed chain
  leaves, three refusal screens with their cleared
  populations, the on-occasion seat unseated with
  its zero-population price, and the beacon routing
  table as burden evidence with no leaf candidates.
  EFTS-executability of the staged leaves is the
  composed form's by construction; lane 02's verify
  is not re-opened by anything here.
