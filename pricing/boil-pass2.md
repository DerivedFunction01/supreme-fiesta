# Lane 09 — Boil pass 2: per-class frames, combination pricing, candidates, stage accounting

Run of record: `deriv-boil-hp1-20261129T191204Z` on hp-envy, exit 0, 111 s (script `pricing/boil_pass2.py`, data `pricing/boil-pass2-data.json`). Basis: the 219 deduplicated adjudicated filings, both body stores, register filings only. Pass 1's form set, window (±350 chars), and strip form (share ≥ t AND zero anchored windows) carried unchanged; what varies is the frame, the anchor set, and the candidate list.

## Per-class stem frames — specimen readings, not calibrations

At face value (anchor A0, t = 0.90) the class frames spot per class: ir 1, fx 7, cp 0, cr 0, eq 4 INACTIVE rows — 12 rows against the pooled frame's 8 — with two apparent ACTIVE costs (cr 1, eq 1). **Every one of those readings rests on a frame of 1–4 windows.** The class stems as specified (foreign-currency phrases for fx, equity-contract phrases for eq, credit phrases for cr) are rare in these bodies: fx value rows carry 1–2 windows each (104894 FY2014, 357294 FY2010, 814676 FY2013, 1041368 FY2002, 761648 FY2004 and FY2011, 1383650 FY2011), eq's 2–4 (1130144 FY2006; 67472 FY1999; Whirlpool 106640 FY1997 and FY1999 at 4 windows), ir's single row 1 window (1451448 FY2009). The two costs are 1-window frames (46080 FY2019 eq; 1140361 FY2017 cr). At a frame floor of ≥3 windows only eq's 3 values survive; at ≥5, nothing in any class survives. Under the register's own rule — sub-floor cells are specimen readings, never calibrations — **the per-class frames v1 do not carry strip decisions, and no per-class threshold is adopted from them.** The specimens are named above for the record; the pooled generic frame (hundreds of windows per filing) remains the priced frame. The cure is named, not improvised: the class lanes' own leaf vocabularies are the wider frames, and the boil share is to be priced inside those frames when combination pricing lands in the class lanes' trees — the adoption order already of record.

## Combination pricing — the anchor widening is the priced move (pooled frame)

Anchor variants: A0 = pass 1's set; A1 = A0 + designation / hedge-accounting / accumulated-other-comprehensive language; A2 = A1 + maturity language. Pooled frame, t = 0.90: **A0: cost 0, value 8. A1: cost 0, value 7. A2: cost 0, value 7** (A2 additionally loses an fx-frame specimen; no gain anywhere). The boundary specimen decides the reading: CIK 49648 FY1997 (cp ACTIVE_YE) carries share 0.85 with **zero A0 anchors** — threshold-dependent survival — but **12 A1 anchors**: under A1 its share falls to 8/20 and it is anchor-protected at any threshold. A1's price is one pooled value; its yield is that the strip rule's known boundary case stops depending on the threshold's third decimal. **Combination candidate of record: A1 anchors × t = 0.90 on the pooled frame**, carried into the class lanes' combination pricing on that basis; A2 is rejected on its price. Era split of the pooled A0/0.90 spotting: 3 pre-2001, 5 post-2001 values, zero cost in both eras.

## Candidates — own-surface pricing (register bodies; span gold where it exists)

- **regulatory assets** — does not transfer: 30 docs but 24 active / 6 non-active, windows mixed-dominant (491 mixed / 104 pure). On this lane's surface it is active-filing context. Not adopted; the divergence from the harness's B-cr price is a surface difference (spans vs full bodies), recorded as such.
- **reference to exhibit** — 116 docs, 3,097 pure windows, both sides (76 active / 40 non-active docs). Universal boilerplate context; not a separator.
- **component of stockholders' equity** (lane 11 specimen) — 19 docs, **17 active / 2 non-active** on this surface: reads active-side here, against its 6/0 INACTIVE specimen split on lane 11's population. Not adopted; the contradiction is a conflict specimen for lane 13's queue under the standing rule, not a local adjustment.
- **cash flow hedges are** (lane 11 specimen) — 20 docs, all active; span gold 1 present_use / 3 false_friend. Active-side context; not adopted.
- **PSLRA family** (lane 03) — 106 docs, 168 pure / 10 mixed windows, 64 active / 42 non-active docs: mass on both sides, context only — consistent with its .625 held-out price not holding.
- **incorporation-by-reference family** (lane 03) — 191 docs, both sides; context only.
- **fiscal year ended** — 233 docs (every register filing): the generic-fragment caution priced; non-separating by construction.
- **Convergence gaps** — ASC 480: 4 docs, all active (specimen only). FAS 150: 4 docs, 17 pure / 1 mixed windows, 3 active / 1 non-active (specimen only). **IFRS 9, IAS 39/32, BSM acronym: zero occurrences on the register surface** — the gaps close as absent here, priced zero, nothing adopted.
- **option-pricing model phrase** — 151 docs, windows mixed-dominant (238 mixed / 34 pure), span gold 7 false_friend / 1 present_use: active-filing valuation context; not a stripper (the priced form remains pass 1's `boil_fv_models`).

## Exhibit-index windows — a named class that prices near zero here

23 of 11,712 pooled-frame windows (0.2%) carry exhibit-index markers; 4 are pure. The class stays in the share computation as specified, but on register bodies it moves nothing. The exhibit mass that matters (the Bonanza class) is a document-grain phenomenon — exhibits as separate documents — already priced by the EFTS draw, not by a window class inside bodies.

## NPNS occurrence re-form — priced, and dropped on its price

Bodies: 3,669 forward occurrences; the window form strips 10, the occurrence form (±60 chars, phrases governing the token) strips 4. Both forms price negligible against the base's mass, and the window form's span cost (1 present_use span, guards pass 1) stands. **NPNS does not enter the strip leg in either form; the re-form's price closes the item.**

## Stage accounting (staged FP form; A1 × t = 0.90, pooled frame)

This stage's false mass removed at zero ACTIVE cost: **7 INACTIVE filings** on the pooled frame (12 class-frame specimen rows stand behind them as specimens, not as the stage's claim). All 7 spotted filings carry anchored windows in at least one class frame — they are mixed filings whose other classes still proceed. **Recall-first position** (stage runs before the class cascades): the 7 filings' spotted rows never enter cascade reads; the cascades' spend on those filings contracts to their surviving classes. **Precision-first position** (stage runs on cascade survivors): the same 7 rows are removed, but only after the cascades have spent their reads on the full filings — the stage's marginal yield is identical in rows and lower in saved spend. The stage removes false mass; it cures nothing else, and no other FP class's price is stated here.
