# Calibration trace 2 — why the decision model errs (specimen-level)

Population: the 151 binary disagreements from trace 1 (65 false
presents, 86 missed presents; the 34 gold-EXITED cells are a missing
output form, not calibration, and stay out). Span coverage local for
145; the firing excerpt (FP) or the cell's top spans (FN) read for
every covered specimen, against the gold head's location. Cause
assignments per specimen ride in
scratch/stream/calibration-specimens-classified.json — the regression
set any fix replays against.

## Finding

The model is span-local; the register's truth is filing-global. In
~85% of the binary errors the deciding fact was never inside the
evidence the model was shown — it sat in another registrant's section
of a combined filing, past the excerpt window's cut, in an exhibit
the packet never carried, or in a note the span set never reached.
The model's confidence is confidence about the excerpt, and the
excerpt is the wrong unit of evidence; that is why confidence does
not separate right from wrong (trace 1) and why no threshold move
fixes the yield.

## False presents (65) — why it fired

- A. Registrant scope, 25 (38%): the excerpt states a real position
  — a parent's, a subsidiary's, an affiliate's, or a combined
  filing's consolidated text — priced into this registrant's row.
  Specimens: the NU combined text firing for WMECO and CL&P
  (106170, 23426, incl. the parent's own-share forward in the
  subsidiaries' eq rows); the Entergy cluster (44570, 7323 ×3 years,
  71508 — CitiPower/SCCL/DFLDC facilities and Entergy consolidated
  risk text inside operating-company rows); AYP Energy's parent swap
  (79731); Wise Holdings vs the Combined Companies (13239 ×2).
- B. Window carries no position text, 26 (40%): the excerpt is
  boilerplate, a non-derivative table, or prose (fair-value
  hierarchy text, debt maturity schedules, lease tables, balance
  sheets, pension sensitivity) — the content that triggered
  retrieval sits outside the window. Fires at >=0.90 include a
  health-care-cost trend table (61339) and a regulatory-assets
  table (774459, 67646 — the same window twice).
- C. Cross-class bleed, 4 primary (more as overlap): another
  class's text assigned to this cell by keyword stems — an
  interest-rate excerpt firing the cp cell (106170, 23426, 807882),
  an fx hedging sentence firing ir (1297989).
- D. Tense/modality on own-filing prose, 8 (12%): a 1995 hedge read
  in a 1996 filing (30371), present-perfect policy forms, a window
  cut exactly before the deciding continuation (784977).
- E. Gold-side calls, 2 (3%): the excerpt genuinely shows a
  position and the gold call rests on whole-filing substance
  (93751's trading-table credit line; 921738's $400M notional).

## Missed presents (86) — why it never fired

- F1. Exhibit absent, 27 (31%): the gold position lives in EX-13 /
  the annual-report exhibit, which the packet's document set did
  not carry; the spans come from the primary's cover and front
  matter. Specimens: Bank of America 2002 ×5 cells (70858), Altria
  ×3 (764180), Northern Trust ×2 (73124), Diebold (28823).
- F2. Span starvation, 15 (17%): 0–3 spans, all front matter
  (covers, filer checkboxes, exhibit lists); includes the 6
  zero-span cells (29646 cr; 59558 cr ×2; 811830 cr; 835324 cr —
  risk participation agreements, also a vocabulary gap).
- F3. Span misalignment, 34 (40%): a full span set (often 12) in
  which no span lands on the derivative note or 7A — spans anchor
  on compensation/proxy text, FV boilerplate, and neighbouring
  notes instead.
- G. Criteria vs register, 2 (2%): the model saw position-adjacent
  text and the prompt's own false_friend definition ordered it
  away — "instruments the firm ISSUES (its own warrants/convertible
  debt are not equity-derivative positions)" contradicts the
  register's R-B2 v3 / R-B7 pricing of liability-classified and
  bifurcated instruments (1529377's Level 3 derivative balance;
  862651's warrant liability tables).
- H. Saw it, undecidable in-window, 8 (9%): an unattributed
  derivative balance with the class text elsewhere (40211), another
  class's table (1337013), habitual-use prose (23666), partnership
  open-position prose with no class attribution (701286, 832350).

Span-supply causes (F1+F2+F3) are 76 of 86 misses (88%).

## What this prices

Fixes in expected-yield order, each testable against the specimen
set before it touches a batch: (1) packet document sets carry the
EX-13/annual-report exhibits (F1 — the same absence the gold side
routes as UNRESOLVED); (2) span extraction anchored on
derivative-note and 7A headings, windows carrying the continuation
clause (B, F3, D's truncation form); (3) registrant-boundary signal
in combined filings — section headers naming the registrant, or a
scope pre-pass (A); (4) class-purity in span assignment (C, and the
cross-class specimens inside H); (5) the prompt's false_friend
carve-out for liability-classified/bifurcated own instruments (G).
The harness form: replay the 145 covered specimens plus a control
sample of agreements under any changed pipeline or prompt; a fix
counts only if it flips its cause class without breaking controls.
Threshold changes are not on this list — trace 1 priced that trade
at par.
