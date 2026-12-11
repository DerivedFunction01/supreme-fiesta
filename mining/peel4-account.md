# Peel 4 account — the re-key diff, produced (lane 03, successor seat)

## Findings

- The re-fire ran green on local-main and the diff is produced
  entire: run `derivative-mining-peel4-20261201T071825Z` (job
  `derivative-mining-peel4`, local form, caller
  `derivative-user:lane-03`) launched with root_pid 3101623
  stamped — the launch defect of peel3 did not reproduce —
  and finished 2026-12-01T07:21:53Z, exit 0, outcome
  ran-green, readback branch `lane-03-peel4-readback`
  pushed (PEEL4_OK | GITBACK_OK). Output collected from
  the venue run directory and verified byte-exact:
  `mining/verb-peel4.json` (623,073 bytes) and
  `mining/verb-peel4-candidates.json` (152,997 bytes),
  landed beside this account. Peel2's output of record
  (origin master `e9c81850`) was collected the same way
  for the diff (631,437 / 139,448 bytes).
- The diff is not confined to the shared accessions, and
  that is the account's headline for the register seat:
  **968 of 1,256 peel2 rungs moved** (962 re-priced in
  place, 6 lost, 0 gained; 288 unchanged), and priced
  units fell panel-wide, 1,167 → 903 (−264, −23%).
  Movement is overwhelmingly downward (over the moved
  rungs: tp 20,400 → 17,053; fp 55,728 → 43,137; per-rung
  tp fell on 708 rungs and rose on 46; fp fell on 858 and
  rose on 17).
- The mechanism is code-verified: the two staged loaders
  differ in exactly the `load_units` keying hunk and
  nothing else, and both staged input sets are
  byte-identical except `verb_peel.py` (knowns md5
  f3d79cca… in both stagings), so every movement below is
  the re-key's effect alone. The old form keyed
  (accession, risk_class) with the last row winning — one
  unit per accession and class. The ruled form keys
  (cik, fiscal_year, risk_class) with the last row in
  file order winning — which collapses the other way:
  a register key naming several accessions keeps only
  the last one's body. On the staged snapshot, 435 of
  9,220 distinct register keys name more than one
  accession (282 among priced-state keys), so 282 priced
  accession-units vanish by that collapse; multi-key
  (accession, class) pairs (105 pairs) yield offsetting
  extra units under the per-key form. Whether the
  last-row-per-key collapse across accessions is the
  ruling's intent or an implementation consequence the
  register seat did not price is lane 13's to rule; the
  implementation is faithful to the ruled key and
  last-row form, and this account prices its effect
  without reconstructing an alternative.

## The diff, priced

- Rungs per class (peel2 → peel4): ir 193 → 187,
  fx 294 → 294, cp 212 → 212, cr 241 → 241,
  eq 316 → 316; total 1,256 → 1,250.
- Moved rungs per class: eq 277, fx 260, cp 183,
  ir 138, cr 110 (962 re-priced in place plus the 6
  lost ir rungs below = 968 affected).
- The 6 lost rungs, all ir, all of one family, each
  carrying peel2 firings of 1 tp / 1 fp scale:
  "have entered into interest", "have entered into
  interest rate", "have entered into interest rate
  swap", "we have entered into interest", "we have
  entered into interest rate", "we have entered into
  interest rate swap". No rung exists in peel4 that did
  not exist in peel2.
- Priced units per class (peel2 → peel4): ir 230 → 177,
  fx 234 → 181, cp 234 → 181, cr 236 → 183, eq 233 →
  181. Every era cell of every class fell or held; no
  era cell rose (era detail in `verb-peel4.json` against
  peel2's output of record).
- Candidates: 364 → 401 staged (67 gained, 30 lost, on
  (term, class, era)); the gained set concentrates in
  ir swap phrasing and fx pre2001/fas161 cells, the lost
  set in cp pre2001 and fx forward phrasing. Full sets in
  the two candidates files landed with the peel outputs.

## Guard reconciliation

- The guard population verified on the run's own staged
  snapshot, as in the peel3 account: exactly **14
  accessions serve more than one CIK** in the staged
  knowns (11,934 register rows, 9,220 distinct register
  keys).
- On those 14 accessions: 795 register keys sit; priced
  units under the old (accession, class) key numbered
  **70**; priced units under the register key number
  **781** — the shared-accession expansion the ruling
  directed, an order-of-magnitude widening of the priced
  base exactly where the old collapse bound. The
  panel-wide unit fall above comes from the single-CIK
  territory, not from the guard population.
- The direction's 161 anchors are again not reproduced
  from the staged snapshot: distinct (cik, fiscal_year)
  pairs on the shared accessions recount to 159, and
  priced units on them to 158 (the 781 above counts
  (cik, fiscal_year, risk_class) units). The 161 stands
  as the direction's stated fixture-panel basis, carried
  not re-derived, as the peel3 account recorded.

## Disposition

- The re-key diff owed to the register is produced and
  landed; peel4 is the re-keyed priced form, and peel2
  stands superseded as the priced form wherever the two
  differ. The Gemini ledger item's execution half —
  re-pricing the affected rungs — is discharged by this
  run; its pricing at the register seat is lane 13's.
- One question is carried to lane 13 with the diff, not
  answered here: the ruled key's last-row collapse
  across the 435 multi-accession keys (282 priced) —
  intent or consequence. The diff as produced implements
  the ruled form exactly; if the register seat rules the
  collapse unintended, the cure is a loader change (one
  unit per register row, no last-row win across
  accessions) and a further re-fire, which this seat
  does not pre-empt.
- Run-id note for the record: the fire's daemonize stub
  stands as run `derivative-mining-peel4-20261201T071821Z`
  (a claiming record, no launch); the run of record is
  `...T071825Z` above. A same-named coral attempt under
  lane 13's separate commission
  (`derivative-mining-peel4-20261201T071057Z`) was refused
  at launch on an outstanding approval episode for the
  coral host and produced nothing; it is not this diff's
  basis and no third fire is minted from this seat on
  either venue.
