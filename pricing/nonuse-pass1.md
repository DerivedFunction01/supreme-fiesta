# Lane 11 — Non-use set, pass 1

Findings first. Basis: chain-head rows of `register/knowns.csv` (1,014 rows after
superseded rows are removed by the register's own `supersedes` pointers; 743
INACTIVE heads, 688 with `read.coverage=whole`). Pricing is over the deposited
adjudication evidence strings — every priced row rests on a whole-document read
already in the register; no filing body was re-read in this pass and no SEC/EFTS
work ran on the agent VM. Script: `pricing/nonuse_pass1.py`; data:
`pricing/nonuse-pass1-data.json`. Deposit: 21 hand-priced specimen rows tagged
`<class>.nonuse` in the register (FEATURES.md), states untouched (verified:
only `nonuse` subkeys added).

## Forms enumerated and priced (INACTIVE heads)

| form | shape | INACTIVE rows / filings (whole) | also fires on |
|---|---|---|---|
| NU-1 express non-use | "does/do not use / invest in / hold / engage in" derivatives or hedging, incl. Item 7A form | 84 / 46 (82 whole) | ACTIVE 0, EXITED 0 |
| NU-2 none-outstanding at anchor | "no <class instruments> outstanding at <year-end>" / "none outstanding" | 55 / 49 (53) | ACTIVE 7, EXITED 2 — see ambiguity A1/A2 |
| NU-3 NPNS election | contracts stated to qualify for / be exempt under the normal purchases and sales exception | 2 / 2 (2) | ACTIVE 0, EXITED 0 |
| NU-4 POT potential-only compound | "may enter into / may use" + instrument menu, no position | 17 / 14 (16) | ACTIVE 2 (other-class or other-instrument positions in the same filing) |
| NU-5 programme / permission / practice | R-B5/R-B8 family: programme language, regulator authorization, present-tense stated practice — no anchor position | 33 / 28 (32) | ACTIVE 2 (same caveat as NU-4) |
| NU-6 strategic alternative | risk managed by other stated means (fixed-rate issuance, local production / same-currency invoicing, natural hedges) | 2 direct specimens, always as a compound leg | — |
| NU-0 looked-and-absent | no explicit form; INACTIVE rests on the whole read alone | 466 / 146 (415) | — |

Named specimens, as commissioned:

- **Bonanza Goldfields 1439264 FY2012** — NU-1 direct on ir/cp (Item 7A: "We do
  not hold any derivative instruments and do not engage in any hedging
  activities"), NU-1 umbrella on fx/cr/eq.
- **CIK 94344 FY2004** (Stewart) — NU-1 direct on ir/fx (Note 1Q + Item 7A),
  umbrella on cp; cr/eq are looked-and-absent beside guarantees/reinsurance and
  comp-option boundary shapes.
- **ConEd 23632 FY1997 ir** — NU-2 + NU-5 + NU-6 compound ("from time to time
  enters into… There were no derivative financial instruments outstanding at
  December 31, 1997", risk managed through fixed-rate issuance/refundings):
  INACTIVE, not EXITED_YE — no in-year IR transaction is stated. The same
  filing's cp row is ACTIVE_YE, so the compound is class-scoped, not filing-wide.
- **Cabot 16040 FY2000 eq** — NU-5: own-share forward programme language, none
  stated outstanding. INACTIVE stands, but the shape's classification home is
  open (see A4).
- **NPNS true elections (only two on the register)** — 1481792 FY2022 cp
  (natural-gas forward purchases, Note 13) and 927632 FY2000 cp (Lodestar/FPL
  physical-delivery contracts, Note 2). Both INACTIVE under the register's NPNS
  convention. Every other "NPNS" hit in evidence strings is an adjudicator
  noting its absence — the form is rare, not common.
- **Southern Union 203248 cp FY1997/98/99** — NU-5 authorized-but-unexercised
  (MPSC fund; R-B8's permissive form, already ruled).

## Absence shapes that remain ambiguous

- **A1 — NU-2 does not separate INACTIVE from EXITED_YE.** A none-outstanding
  statement is silent on in-year use. EXITED specimens carry the identical
  surface (42888 FY2002 fx; 75288 FY2005 fx) and separate only on a stated
  in-year transaction/gain-loss. A none-outstanding span alone must therefore
  price as "no position at anchor", never as INACTIVE, in any cascade pass.
- **A2 — NU-2 is instrument-scoped, not class-scoped.** 7 ACTIVE_YE rows carry
  a none-outstanding statement for one instrument inside an otherwise active
  class (59527 FY2018 fx net-investment hedges none, forwards active; 106640
  FY1997/98 fx options none, forwards active). Class-level INACTIVE from NU-2
  requires the statement's scope to cover the class, or a whole read.
- **A3 — ZERO compounds are unpriced as a distinct form.** No chain-head
  evidence string records a filer-stated zero (zero notional/fair-value table
  row, "$—", nil) grounding an INACTIVE row; every "zero" in the evidence
  strings is adjudicator sweep language ("zero battery hits"), which is NU-0,
  not a filer shape. The ZERO lexicon from the disambiguation plan
  ({0, none, nil} + dash forms) has no register specimen yet. Next step: a
  venue-side probe over held fixture text for zero-slot tables, priced before
  the form is claimed.
- **A4 — Own-share forwards have no classification home.** Cabot FY2000 eq
  rests on absence alone; if a specimen ever states an own-share repurchase
  forward outstanding at year-end, neither R-B2 (issuer instruments) nor R-D6
  (warrants) decides whether it is an eq contract the firm enters or an issuer
  instrument. Named for the rules queue (the row's own note already flags it);
  Cummins/60667 ASR specimens show the adjacent ACTIVE/EXITED forms price as
  eq usage when entered, which points toward contract-side, but no rule yet.
- **A5 — NPNS rests on convention, not a register rule.** RULES.md carries
  NPNS only inside R-D8 (cross-class judging). The two election specimens and
  the wave-2 precedent agree (NPNS physical contracts are not derivative
  positions), and 1481792's note records the counterfactual (priced as usage,
  the row would be ACTIVE_YE). A register rule (proposed R-B9) is the cure;
  until it lands, NU-3's INACTIVE price is a convention price, stated as such.
- **A6 — The audit gap the commission named is real and quantified.** NU-0 is
  the register's dominant INACTIVE shape: 466 of 743 INACTIVE heads (415
  whole-coverage) carry no explicit form at all, concentrated pre-2001 (192)
  and in cr/eq (246 of 466). These rows are exactly what a blind re-read audit
  prices; the explicit forms above (NU-1/NU-2/NU-3) are the audit's positive
  controls — a re-read that misses an NU-1 statement in its sample is a failed
  audit instrument, priced before its NU-0 verdicts are believed. 55 INACTIVE
  heads carry no `read.coverage` key at all (pre-protocol rows not yet
  backfilled); they are excluded from every whole-coverage count above and
  cannot serve as audit controls.

## What pass 2 needs

1. Blind re-read audit sample drawn from NU-0 whole-coverage INACTIVE heads,
   stratified by era (pre-2001 oversampled), with NU-1/NU-2 rows as controls —
   venue-side capture/read, per CORE.md protocol item 5.
2. ZERO probe (A3) over held fixtures on a venue.
3. Rules-queue deposits: R-B9 NPNS (A5) and the own-share-forward home (A4),
   routed to lane 13 / the coordinator for adoption, not self-adopted here.
