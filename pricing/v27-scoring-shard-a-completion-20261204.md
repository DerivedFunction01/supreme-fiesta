# v2.7 delta candidate pricing — shard A completion (lane 14, 2026-12-04)

Completes `pricing/v27-scoring-20261203.md` (725e5412), which priced
shard A on the FAILED rd2 partial bank and left seven leaves
hold-by-gap. Data companion: `pricing/v27-scoring-shard-a-completion-20261204.json`.

**Findings first.** (1) The one price the rd3 landing was owed for the
checklist — eq_gl_warr_asc815_v27, SHELVED at V27-6 — **discharges**:
its 16 unwalked cells are proven zero by the completed counts phase,
so the landed set is the full frame, and on the current register the
leaf still prices majority-usage — **the rejection re-enters as a
priced full-frame verdict** (below). (2) For five of the seven
hold-by-gap leaves the walk now stands complete, but **their hit rows
stand unbanked**: the rd3 collection pulled counts, progress, log and
result only, so no register price can be computed from the banked set —
their verdicts stand as hold-by-gap with the gap transformed (a hits
pull is owed, not a re-walk). This is a delivery finding, not five new
prices. (3) Two leaves (sh_dr_7a_no_enter, sh_lc_no_longer_prob) were
never walked in either drive; their gaps stand in original form.
(4) sh_gl_had_no_deriv's completed-walk price is owed on the same pull;
its banked era-slice price, re-stated on the current register, **does
not reproduce 725e5412's slice numbers** — named on its line below.

**The rd3 landing, as it stands.** Run
`derivative-efts-counts-v27-a-rd3-20261204T011227Z` (local-main, exit 0,
output tail "HITS SHARD COMPLETE") is a **resume**, not a fresh walk:
its uploads carried rd2's banked counts.json and it inherited rd2's
progress. The banked counts.json is byte-identical in the two run
directories (md5 e07a8d31…) — the counts phase stands complete for all
35 leaves and rd3 changed no count, the four error-gap leaves included
(their query_error cells stand as recorded; not retried, per the
standing disposition). Progress: 1,186 → 1,436 harvested cells,
804,336 → 1,109,998 hits stored — an increment of **250 cells and
305,662 hit rows over exactly five leaves** (cp_jet_diesel 0→50,
sh_boil_cap_ftt 0→52, sh_gl_had_no_deriv 2→50, sh_not_caps_near10
0→50, sh_not_floors_near10 0→50). The collection on record pulled
counts.json, efts-progress.json, efts-harvest-log.txt and
efts-result.json (run-record closure note); **no hits.jsonl stands
banked for rd3**, and the pulled harvest log is itself truncated
mid-hits-list (it ends at cp_jet_diesel, cumulative 892,970 of
1,109,998). Progress and the terminal result are the walk-complete
evidence; the increment's rows stand session-side.

**Specimen frame:** register current heads, decided states only,
fiscal_year 2001–2025 — the menu/beacon frame, on the register as it
stands (heads basis 7,030 decided keys, catch-up 1526 face). **Join:
accession-exact, with dash normalization on both sides**, run on the
store's `current_state` view; every price below reproduces exactly
under an independent `register/knowns.csv` head reconstruction.
**Case: EFTS is case insensitive — case is not a retrieval
distinction anywhere the cascade touches EFTS, so case variants of a
leaf are one leaf and pool under its canonical form, priced once.**
The census for this fragment's eight leaves finds no variants to
pool: the firing register carries each leaf once, in canonical
lowercase; both runs' counts files key them identically; rd2's
banked hits carry only the canonical spellings (eq_gl_warr_asc815
14,220 rows, sh_gl_had_no_deriv 6,328 rows — the exact rows priced);
rd3's progress likewise. No price in this fragment is a case-split
price. Frame
per class: ir 5,263 (ACTIVE 1,297; EXITED 137), fx 5,263 (1,103; 108),
cp 5,262 (577; 42), eq 5,264 (725; 108), cr 5,259 (320; 19). Hit rows
deduped on (leaf, accession) before joining, as in 725e5412.

## The revival — eq_gl_warr_asc815_v27 (checklist V27-6)

The shelved line's revival condition was the full-frame price on this
landing, and the landing supplies it without the missing rows: the
leaf's 16 unwalked cells (10-K and 10-Q, 2001–2008) carry **counts
total 0 in every cell** of the completed counts.json, and the 34
walked cells carry its entire population (counts-phase total 14,220 =
14,220 banked raw rows; 14,196 deduped pairs). The partial-walk caveat
dissolves — what was priced on the landed set was the full frame all
along, the unpriced remainder being provably empty.

On the current register: **64 ACTIVE / 7 EXITED / 44 INACTIVE of 115
on-frame — P(usage) .617, P(INACTIVE) .383, R(INACTIVE) .010** (the
725e5412 partial price on the register of its day: 61 / 7 / 43 of 111,
.613 / .387). Per the revival condition's own terms — the completed
population still prices the hits majority-usage — **the REJECT as an
eq guard / burden stratum re-enters as a priced verdict**, no longer a
verdict of its day. As an EXITED stratum the leaf stays empty (EXITED
share .061). The ASC 815-40 warrant phrase lands on this programme's
own warrant-liability ACTIVE population (the R-B2 specimens); as a
guard it would demote real positions, not boilerplate.

## The seven hold-by-gap leaves

- **cp_jet_diesel_v27 — HOLD-BY-GAP (stands; gap transformed).** Walk
  completed session-side in rd3 (0→50 cells); counts stand entire
  (876 rows over the grid). Its hit rows stand in the unbanked rd3
  increment. Price owed on the hits pull; no re-walk owed.
- **sh_boil_cap_ftt_v27 — HOLD-BY-GAP (stands; gap transformed).**
  Walk completed (0→52 cells against the 50-cell grid); counts entire
  (399,776 — the family's largest boilerplate population). Rows
  unbanked with the increment; price owed on the pull. This is the
  leaf whose FN heads recur in the s1 forensics' every-class lists
  (the A2 population carries the cross-reference); its price is the
  one the pull most owes.
- **sh_not_caps_near10_v27 / sh_not_floors_near10_v27 — HOLD-BY-GAP
  (stand; gap transformed).** Walks completed (0→50 cells each);
  counts entire (7,160 / 1,637). The delta's S1_LOCK claim for the
  pair (1 Gold FP on its N=2,692-era corpus) remains untested
  locally. Prices owed on the pull.
- **sh_gl_had_no_deriv_v27 — HOLD-BY-GAP (stands).** Walk completed
  in rd3 (2→50 cells); counts entire (83,989). See its own section
  below: the completed price is owed on the pull, and the banked
  slice re-prices lower on the current register.
- **sh_dr_7a_no_enter_v27 — HOLD-BY-GAP (stands, original form).**
  Never walked in either drive — rd3's remainder walk did not reach
  it (0 cells in both progress files). Counts stand entire (10,546).
  A hits walk is owed, not merely a pull.
- **sh_lc_no_longer_prob_v27 — HOLD-BY-GAP (stands, original form).**
  Never walked in either drive. Counts entire (14,300); its
  EXITED-detector price is unmeasurable until a walk lands.

## sh_gl_had_no_deriv_v27 — the slice, re-stated

Tasked as a re-statement of this leaf's price on the completed walk:
the completed price cannot stand — the walk's rows are the unbanked
increment — so what is re-stated is the banked era slice (10-K 2001–
2002 complete + 2003 partial; 6,328 raw rows, 6,098 deduped pairs) on
the current register, and the re-statement carries a non-reproduction
that must be named: **725e5412's slice price (P(INACTIVE) ir .584 /
fx .722 / cp .789 / eq .907 / cr .932 on n ≈ 161 per class) does not
reproduce on the current register.** The identical banked universe
(6,098 pairs) yields **75 on-frame per class** under the
`current_state` head join and 76 under an any-entry join; the loss
concentrates in the early-era keys the slice inhabits and is a
register-side accession-of-record drift since 725e5412, not a change
in the leaf's rows. The re-stated slice price supersedes the earlier
one:

| class | n | A / E / I | P(INACTIVE) |
|---|---|---|---|
| ir | 75 | 33 / 4 / 38 | .507 |
| fx | 75 | 22 / 4 / 49 | .653 |
| cp | 75 | 19 / 1 / 55 | .733 |
| eq | 75 | 10 / 1 / 64 | .853 |
| cr | 75 | 9 / 0 / 66 | .880 |

The finding of 725e5412 survives the re-statement and strengthens on
the rate/currency classes: the delta's claim (89% INACTIVE ir, 85%
fx) **still does not reproduce** — on the slice as it now joins, ir
prices barely majority-INACTIVE at all (.507). And the slice is a
minority of the leaf: its cells carry 16,719 of 83,989 counts rows,
while the leaf's mass peaks in eras the slice never touched (2008:
10,433; 2009: 11,795). The full-frame verdict waits on the hits pull;
nothing about the completed walk's counts distribution suggests the
delta's shares are waiting there either.

## Updated shard-A census (35 leaves)

- **Priced, full-walk or full-frame: 24** — the 23 full-walk leaves of
  725e5412, plus eq_gl_warr_asc815_v27 with its partial-walk caveat
  discharged (verdict unchanged: reject).
- **Hold-by-gap, walk complete / rows unbanked (pull-gap): 5** —
  cp_jet_diesel, sh_boil_cap_ftt, sh_gl_had_no_deriv,
  sh_not_caps_near10, sh_not_floors_near10.
- **Hold-by-gap, never walked (walk-gap): 2** — sh_dr_7a_no_enter,
  sh_lc_no_longer_prob.
- **Hold-by-error-gap: 4** — unchanged (ir_dr_bps_7a_swap,
  sh_dr_curr_no_deriv, sh_dr_fwd_opt_not, sh_dr_opt_grant_stk).

Register-wide v27 totals (70 leaves, both shards) are unchanged in
count — adopt 14 / reject 16 / hold 22 / hold-by-gap 7 /
hold-by-error-gap 11: eq_gl's reject already stood inside the 16, and
the seven hold-by-gap leaves remain seven. What this completion moves
is the gap anatomy (five of the seven gaps are now a pull, not a
walk), the discharge of the V27-6 shelving, and the sh_gl slice
price's basis.

**The closing act, named once for all five pull-gap leaves:** a hits
pull of the rd3 session store (the 305,662-row increment) from lane
02's runner seat — on its landing the five leaves price in this form
without a further walk, and sh_gl_had_no_deriv takes its completed
price. The two walk-gap leaves ride the next hits walk commissioned
for shard A residue.

## Checklist lines for lane 13

- **V27-6 (revival discharge)** — eq_gl_warr_asc815_v27 — SHELVED →
  REJECT as eq guard, priced full-frame. What shelved it: the
  rejection rested on a partial walk (34/50 cells banked at rd2's
  death; verdict carried the fragment's own caveat). Revival
  condition: the full-frame price on the v27-a rd3 landing. Outcome:
  the unwalked 16 cells are counts-zero in the completed counts
  phase, so the landed set is the full frame; on the current register
  (basis 7,030 decided) the leaf prices 64 / 7 / 44 of 115,
  P(usage) .617 — majority-usage stands, and per the condition's own
  terms the rejection re-enters as priced. [This fragment;
  supersedes the shelved entry in 77cbceff.]
- **V27-AC-1** — cp_jet_diesel_v27 — HOLD-BY-GAP (gap transformed):
  walk complete in rd3 (50/50 cells), counts 876 entire, hit rows in
  the unbanked rd3 increment; price owed on the hits pull. Basis:
  counts phase complete; no register price stands.
- **V27-AC-2** — sh_boil_cap_ftt_v27 — HOLD-BY-GAP (gap transformed):
  walk complete (52 cells), counts 399,776 entire, rows unbanked;
  price owed on the pull. The A2 population's standing cross-reference
  leaf (FN heads in every class of the s1 forensics).
- **V27-AC-3** — sh_not_caps_near10_v27 — HOLD-BY-GAP (gap
  transformed): walk complete (50/50), counts 7,160, rows unbanked;
  the delta's S1_LOCK claim untested locally; price owed on the pull.
- **V27-AC-4** — sh_not_floors_near10_v27 — HOLD-BY-GAP (gap
  transformed): walk complete (50/50), counts 1,637, rows unbanked;
  price owed on the pull.
- **V27-AC-5** — sh_gl_had_no_deriv_v27 — HOLD-BY-GAP: walk complete
  (50/50), counts 83,989 entire, completed price owed on the pull.
  Banked era slice re-stated on the current register (basis 7,030):
  P(INACTIVE) ir .507 / fx .653 / cp .733 / eq .853 / cr .880,
  n = 75 per class — superseding 725e5412's slice price, which does
  not reproduce on the current store (n ≈ 161 then; accession-of-
  record drift in the early-era heads). The delta's 89% / 85%
  INACTIVE claim does not reproduce on either basis.
- **V27-AC-6** — sh_dr_7a_no_enter_v27 — HOLD-BY-GAP (original form):
  never walked in rd2 or rd3; counts 10,546 entire; a hits walk is
  owed.
- **V27-AC-7** — sh_lc_no_longer_prob_v27 — HOLD-BY-GAP (original
  form): never walked in either drive; counts 14,300 entire; a hits
  walk is owed; EXITED price unmeasurable until it lands.
