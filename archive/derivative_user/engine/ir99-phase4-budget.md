# IR 0.9/0.9 — Phase 4 decision layer: the FP budget and the form faces (finalized seat)

Findings first. The FP budget the stack must fit, re-derived on the frozen frame from the frozen baseline, is a frontier — FP ≤ TP/9 at TP ≥ ⌈.9 × scored ACTIVE_YE⌉ — and the per-era set is the binding form of it: the five era ceilings sum to 212 against the pooled ceiling's 214, because each era is held to the bar on its own face. The stack must add 763 true positives over the baseline while shedding FP net in four of five eras; the TP fight is concentrated in pre133 (401 of the 763, against a false-negative pool of 451) and the FP fight in fas161 (−37) and offsetting (−18). The machine-readable budget is `ir99-phase4-budget.json` beside this record, derived from the baseline account (`ir99-baseline.json`, the baseline strike run's results) and the frozen frame file itself — no figure in it is transcribed.

## The budget

Basis: the frozen frame entire at catch-up 1675 (8,671 keys; sha256 25528ea0…), the freeze record's 11 errata cells excluded from every denominator, 2,144 scored ACTIVE_YE. Baseline: the persisted classifier bundle scored as-is through the irscore harness at threshold prob_active ≥ 0.5, parity pooled — TP 1,167, FP 233 (140 INACTIVE + 93 EXITED_YE), FN 977, P .8336, R .5443. Recall also reports against the reachable population (1,785 positives; baseline reachable R .5451) until Phase 1 closes; the budget is stated on the full-frame denominator.

| Era | Scored ACTIVE_YE | Baseline TP | Baseline FP (INACT / EXITED) | Baseline FN | TP target at R .9 | TP gap | FP ceiling at target | FP delta required |
|---|---|---|---|---|---|---|---|---|
| pre133 | 506 | 55 | 7 (6 / 1) | 451 | 456 | +401 | 50 | +43 headroom |
| fas133 | 596 | 407 | 64 (39 / 25) | 189 | 537 | +130 | 59 | −5 |
| fas161 | 258 | 176 | 62 (33 / 29) | 82 | 233 | +57 | 25 | −37 |
| offsetting | 292 | 199 | 47 (28 / 19) | 93 | 263 | +64 | 29 | −18 |
| asu2017 | 492 | 330 | 53 (34 / 19) | 162 | 443 | +113 | 49 | −4 |
| pooled | 2,144 | 1,167 | 233 (140 / 93) | 977 | 1,930 | +763 | 214 | −19 |

The budget is a frontier, not a point: any operating point above the TP target buys FP room at 1 per 9 TP, per era and pooled, and a crediting decision is admissible in an era only if the stack's era totals stay on or under the era frontier at the achieved TP. Reconciliation with the plan's Phase 4 line, named not smoothed: the plan's "≤ ~177" was priced on the superseded scoring-account population (1,768 reachable ACTIVE_YE of the census frame — TP target 1,592, ceiling 176). On the frozen frame entire the pooled ceiling is 214 and the binding per-era set sums to 212; the frozen frame governs, and the plan figure stands as a measurement over its subset.

Where the fight is. pre133 carries over half the TP gap: its recall must move from .1087 to .9 on the era branch that anchors on notional/outstanding and carries no designated forms — the derivation's hardest branch, priced as such. The FP reductions concentrate where the baseline's precision is weakest: fas161 (P₀ .7395, −37 required, its FP majority EXITED_YE) and offsetting (−18). fas133 and asu2017 sit near their ceilings already (−5, −4) — their constraint is holding FP flat while adding 130 and 113 TP.

## Crediting rules — the stack

Crediting operates on combinations of features, never on a single product. The crediting unit is the stack: instrument × state × era × adjacent context. A product-grid cell enters the decision layer only inside the combination its binding and its companion features form, at the combination's Phase 3 price; a form too noisy to credit singly is evidence only inside its combination, priced as such. A single product credited alone rebuilds the .5562 equilibrium this plan exists to replace, and stands refused by form.

Each claim type credits only on its burden of evidence: an ACTIVE crediting rests on the bound position statement — instrument and state evidence in span, era-appropriate anchor; an EXITED claim rests on the termination statement, never on the position's absence; the dedesignation flag rests on a standing position plus cessation evidence; non-use rests on its operator-priced forms, never on silence. An unmet burden is a named gap, never a discounted credit.

Crediting is arithmetic against the budget above: a combination is credited toward a claim in an era only as its measured Phase 3 price (per era, in its declared kind) allows — its FP contribution at its TP yield must keep the stack inside the era's frontier. Era is a feature of the combination, never a filter: crediting is decided per era, at the per-era price, against the per-era budget. Lane 14's pricing of the landed members (d3-pq, d3-refire, d4-f18 on the 2,000 face) and the remaining members' cured re-fire prices enter as crediting evidence as they land; the budget does not move when they land — credits are fitted to it. Calibration is last, exactly once, on the frozen frame, over the credited stack only; nothing before it tunes widths, thresholds, or portfolios.

## EXITED_YE — fence/claim over the same instrument set

The state separation is built at the evidence layer, not the threshold. Over the same IR instrument set as the position forms, the termination-statement form runs in two signs, each priced in Phase 3 before it is trusted in either (a fence's sign is empirical): as a claim, it credits EXITED_YE cells in their own scoring line — state claims scored apart, the FP split carried on every read; as a fence, a termination statement standing inside an ACTIVE-credited span withdraws the ACTIVE credit for that cell. The mass it prices against is the baseline FP's EXITED_YE component: 93 of 233 pooled (39.9%), per era pre133 1 / fas133 25 / fas161 29 / offsetting 19 / asu2017 19 — the single largest named FP component, and the majority of fas161's FP. The claim's support is the frame's EXITED_YE cells (208, errata-excluded per the freeze record's denominators). An EXITED crediting never rests on absence: no termination statement in span, no claim and no fence — the cell's ACTIVE credit stands or falls on the position evidence alone.

## Dedesignation — a flag layer over the position forms

Dedesignation is a flag, never a state and never a state leaf. The flag layer sits over the position forms: a flag credit requires a standing position credited by the stack over the same cell, plus cessation evidence in span. The flag form's legs each carry the IR instrument set at tight width — `"dedesignated" NEAR(8) <IR instrument set>`, `"de-designation" NEAR(8) <IR instrument set>` — never a bare fragment or generic-core anchor; the convicted samples ("dedesignated" NEAR "interest rate"; "de-designation" NEAR "swap") bleed across classes and stand refused. not+designate is the undesignated flag over a standing position, never non-use — the flag layer does not leak into the NONUSE split.

The flag is priced as a flag, on its own yardstick: the frame's 74 dedesignated cells (58 over ACTIVE_YE, 15 over EXITED_YE, 1 over INACTIVE; by era pre133 2 / fas133 25 / fas161 18 / offsetting 17 / asu2017 12), errata excluded — the freeze record's errata block carries dedesignated = 0 among the 11 excluded cells, so the exclusion is vacuous on this population and the yardstick stands at the full 74. Flag claims are scored apart from state claims on every read. The baseline instrument scored no flag claims; the flag layer is Phase 4's to stand up. Cells whose era branch carries no flag form under the era branching (the pre-133 branch carries no designated forms) are named gaps on the flag's face, priced as read — never silently unscored.

## Standing prep for Phase 5

The tree-as-oracle harness stands from the sample-first comparison and the irscore harness; the remaining gap queue (governed 123 / list-bridge 145 / grid union 46 / derived union 37) is the investigation population when Phase 4's stack stands. Phase 5 prep is standing; no Phase 5 act is taken in this record.
