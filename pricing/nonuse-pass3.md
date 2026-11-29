# Lane 11 — Pass 3: the INACTIVE / EXITED_YE boundary, from the non-use side

All prices are specimen readings under the thin-cell rule: the positive
side is the register's 13 EXITED_YE chain heads, the negative side its 58
NU-2 (none-outstanding) INACTIVE chain heads. Nothing here is a verdict
at the SPEC §4 floor, and the report names the boundary's priced limit
where it does not separate.

**Basis correction first.** Pass-1's chain-head filter was wrong: it
dropped every row whose (cik, year, class) key was named in any
`supersedes` pointer, which removes the head of a chain alongside its
predecessor (both share the key). Corrected basis — last row in file
order per key, the register being append-only — gives 1,115 heads (was
1,014), 818 INACTIVE (was 743), 13 EXITED (was 12 in the filtered set;
the census's 14 counts raw rows). `pricing/nonuse_pass1.py` is patched
and its data re-issued: NU-1 92 rows (was 84), NU-2 INACTIVE 58 (55),
NU-2 on EXITED 3 (2), NU-0 469 (466), NU-4 18, NU-5 35 — no pass-1
conclusion changes, and the audit spec's population moves 415 → ~418
NU-0 whole rows (the spec's quotas stand as drawn).

## What separates, priced on the evidence strings

| feature | EXITED (of 13) | NU-2 INACTIVE (of 58) |
|---|---|---|
| S1 in-year transaction statement | 9 | 6 |
| S2 closure-event vocabulary | 12 | 7 |
| S1 **or** S2 | 13 | 13 |
| S1 **and** S2 (same class row) | **8** | **0** |
| S3 comparative disappearance (prior amount vs current none/zero/$-) | 3 | 0 |
| S4 prior-book / past-tense programme reference | 1 | 0 |
| S5 explicit no-in-year-use statement | 1* | 3 |

*S5's EXITED hit is a pattern artifact (42888 fx's "no such transactions
outstanding" phrasing); S5 is not a separator in either direction at this
volume.

**The separating form is a conjunction at class scope:** an in-year
transaction statement *and* a closure event, both attaching to the same
class's instruments, separate 8 of 13 EXITED heads with zero false fires
on the 58 NU-2 INACTIVE carriers. Either leg alone is worthless — S2
fires on 7 INACTIVE carriers (closures of other classes, other periods,
debt maturities) and S1 on 6 — and the disjunction fires on 13 INACTIVE
carriers, as many as it catches EXITED. S3 is a clean but sparse second
form (3/13, 0 false): the comparative-column disappearance is real
evidence where a prior-year amount stands against a current none, and it
is the only form that is machine-shaped without a read.

## What does not separate, priced on the bodies

The venue probe (run `derivative-nonuse-boundary-20261129-20261129T125335Z`,
local-main, caller `derivative-user:lane-11`, exit 0; readback
`…T125618Z`; data `pricing/nonuse-pass3-probe-data.json`) counted
closure/in-year vocabulary at sentence scope over the held bodies of all
61 population filings (11 EXITED filings, 50 NU-2 INACTIVE filings):

| body count | EXITED filings | NU-2 INACTIVE filings |
|---|---|---|
| any closure sentence | 8 / 11 | 19 / 50 |
| any in-year sentence | 9 / 11 | 26 / 50 |
| both in one sentence | 2 / 11 | 5 / 50 |
| ≥3 closure sentences | 2 / 11 | 7 / 50 |

Raw vocabulary separates nothing — it is *denser* in the INACTIVE
population (boilerplate termination language, other-class closures, debt
maturities, programme descriptions). **The boundary's priced limit is
therefore exact: the separation exists only at the conjunction's class
scope with dates read against the anchor — that is, in a read, not in a
count or a form.** This is A1 stated from the other side, with the
mechanism priced: none-outstanding carriers separate into INACTIVE vs
EXITED only when in-year use and its closure are tied to the same
instrument and the same fiscal year. Any EFTS-side hunt for EXITED that
keys on termination vocabulary alone will draw mostly INACTIVE carriers;
the hunt form below is shaped accordingly.

## Residue, named by shape (the 5 EXITED heads S1&S2 misses)

- **Pre-year closure with in-year residue** — 916540 FY2012 ir: swaps
  settled Dec 2010, before the fiscal year; the EXITED reading rests on
  the original swap term ending in-year (Apr 2012) with AOCI still
  reclassifying. Closure dated before the year + in-year residue runoff
  is a judgment form, not a vocabulary form.
- **Entered-and-settled in-year, table-stated** — 26172 FY2016 eq and
  60667 FY2024 eq (ASRs): entry and completion stated in terms tables
  and completion sentences ("completed in Q2", "finalized in January");
  the closure vocabulary is *completed/finalized*, which S2's verb set
  does not carry.
- **Closure by causation, no derivatives note** — 1474903 FY2023 ir: the
  swap lives in the debt note and its exit is stated as causation ("paid
  down the Term Loan, which cancelled the swap"); the FY2022 row of the
  same filing carries S1&S2, the FY2023 row is its residue echo.
- **Lapse without an event** — 75288 FY2005 fx: contracts "outstanding at
  times during" the year, none at year-end, no closure verb anywhere.
  Separation here is S1 + none-at-anchor alone; there is no event to find.

## Hunt draws named for lane 13's specification

For the EXITED hunt stratum, in the form the pricing supports:

1. **Conjunction leaves over the EFTS store**: filings carrying both a
   none-outstanding phrase and a closure-verb NEAR instrument phrase —
   drawn unseen-unverified per the thin-cell rule. Vocabulary-only leaves
   are priced above as INACTIVE-majority draws and are not a hunt form.
2. **Completion-vocabulary leaves for equity**: ASR/own-share forms with
   *completed / finalized / settled* in-year (the residue's verb set),
   which the current S2 vocabulary misses by construction.
3. **Debt-note causation closures**: swap/instrument mentions inside debt
   notes with payoff/cancellation causation (1474903's shape) — a
   location form, invisible to derivatives-note-targeted draws.
4. **Panel-disagreement band**: panel user/class = 1 where the era's
   adjudicated peers read INACTIVE — the EXITED state's natural habitat,
   since the panel counts in-year use it cannot date.

No conflicts were met on this pass beyond those already queued at
`pricing/nonuse-conflicts.md`; the corrected basis added one NU-2-on-EXITED
carrier (42888 fx, already A1's type specimen and already gold).
