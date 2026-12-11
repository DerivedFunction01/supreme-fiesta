# Lane 10 — Pass 1: the termination set (term.* v1), priced on the current register basis

**Findings first.** Lane 11's pass-3 boundary of record **holds exactly on
the grown basis**: the class-scoped conjunction S1∧S2 separates **8/15
EXITED_YE at 0/73 false** on NU-2 INACTIVE (pass 3: 8/13 at 0/58 — the
register grew, the conjunction did not move). This lane's v1 combination
adds three clean legs to it — S3 comparative disappearance, the
**completion** leg (completed/finalized), and the **causation** leg
(debt-payoff closure) — and separates **12/15 EXITED at 0/73 NU-2 false**.
The priced errors are on the other sides: the combination fires on
**5/264 ACTIVE_YE** heads (partial-closure books — correct exit-*event*
spots, not EXITED verdicts; the verdict still needs the read's
none-at-anchor leg, and bolting the NU-2 pattern onto the combination as
a form leg collapses it to 3/15, priced below) and on 4/906 INACTIVE
heads outside the NU-2 population. Three EXITED heads stand as named
residue, each with its shape stated (§Residue). Two candidate legs are
**eliminated on price**: dated closure (14/15 at 13/73 false, 45/264
ACTIVE — a fiscal-year mention in an evidence string is not an anchor)
and the lapse form as a *form* (1/15 at 3/73 false — it stands as a
read-level shape only). The **de-designation language form is
eliminated as a detector**: it fires on 40/264 ACTIVE and 32/906
INACTIVE evidence strings, and the register's 6 dedesignated-flag heads
are **all ACTIVE_YE** — the flag is an event read (R-B6), orthogonal to
state, exactly as SPEC §1 states; no language form spots it.

All prices are specimen readings under the thin-cell rule (EXITED_YE:
15 current keys, no era × class cell above 3 — RECONCILIATION §2).
Nothing here is a verdict at the SPEC §4 floor, and the trigger-(b)
EXITED floor question is **not settled by this pass**: it settles on
the hunt draw's blind-read return (lane 11's 300-row ledger,
`pricing/nonuse-exited-draw.csv`) or on this set's body price, both
owed. Basis: corrected chain heads (last row per key) of
`register/knowns.csv` — 1,230 heads; EXITED 15, NU-2 INACTIVE 73,
ACTIVE 264, INACTIVE 906. Script `pricing/term_pass1.py`, data
`pricing/term-pass1-data.json`. Evidence-string pricing over the
register is the local form; body-level pricing is venue work, owed
below.

## The term.* set, v1 (each form class-scoped, per SPEC §7 detectors-spot)

| form | definition (legs) | EXITED /15 | NU-2 false /73 | ACTIVE /264 |
|---|---|---|---|---|
| `term.s1` in-year transaction | lane 11's S1, verbatim | 9 | 6 | 9 |
| `term.closure_core` | lane 11's S2, verbatim (settled/terminated/matured/expired/cancelled/discontinued/unwound/exercised) | 14 | 16 | 53 |
| `term.closure` (expanded) | core + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated | 14 | 16 | 53 |
| `term.s3` comparative disappearance | lane 11's S3, verbatim | 3 | 0 | 1 |
| `term.completion` | completed/finalized/finalised only | 2 | 0 | 0 |
| `term.causation` | debt-payoff ⇄ closure/swap causation pair | 3 | 0 | 0 |
| `term.dedesig_lang` | dedesignat*/de-designat*/discontinued-hedge-accounting | 3 | 3 | 40 |
| `term.aoci_residue_lang` | reclassif/amortis ⇄ closed/discontinued/settled | 1 | 2 | 18 |
| `term.none_at_anchor` | NU-2 pattern in evidence | 5 | 73 (by construction) | 7 |

Single forms spot and propose; none carries a verdict (FEATURES.md
combination principle, R-B12). The expansion of the closure verb set
adds **zero** evidence-string recall over the core — its value is in
the two specimens it names: `term.completion` alone catches both ASR
EXITED heads (26172/2016/eq, 60667/2024/eq) at zero false on every side,
which is why completion survives as its own leg rather than inside the
closure set, and why the EQ completion *leaves* are a hunt ask (§Leaf
asks).

## The priced combination (the unit that carries the EXITED spot)

**(S1 ∧ term.closure) ∨ S3 ∨ term.completion ∨ term.causation =
12/15 EXITED, 0/73 NU-2 false, 5/264 ACTIVE, 4/906 INACTIVE-all.**

- Kept: S1∧S2's 8 (1474903/2022/ir, 30697/2008/ir, 42888/2002/fx,
  16040/1997/eq, 19704/2000/ir, 16040/2000/ir, 16040/2000/cp,
  3000/1999/cp); S3 adds 1474903/2023/ir; completion adds the two ASR
  eq heads; causation adds 916540/2012/ir.
- The 5 ACTIVE fires (1552797/2015/ir, 19704/2000/cp, 7536/2007/ir,
  923120/2003/ir, 761648/2004/ir) are books that closed *some*
  positions in-year and held others at the anchor. They price the
  standing rule of this set: **term.* spots an exit event for its
  class; EXITED_YE the state additionally requires none of that class
  held at the anchor, which is a read attestation, not a form leg** —
  the combination ∧ NU-2-pattern form prices at 3/15 (0 false
  everywhere), i.e. the none-at-anchor evidence is usually *not
  stated in the NU-2 surface* on true EXITED rows, so a chained form
  version destroys the spot. This is lane 11's pass-3 limit restated
  from the termination side, with the mechanism priced.
- Longitudinal readout (lane 03's owed item): this combination is the
  boundary its EXITED readout prices against — the per-firm t−1/t
  form inherits the same legs; a panel-only version (flag 1 at t−1,
  0 at t) is lane 11's Band A, already drawn.

## Eliminated on price (not carried)

- `term.dated_closure` — closure verb ∧ fiscal-year/month mention in
  the evidence string: 14/15 EXITED but 13/73 NU-2 false and 45/264
  ACTIVE. Evidence strings are saturated with the filing's own year;
  a date *mention* is not a date *read against the anchor* (R-A1).
  The 3673/1999/ir specimen it exists for stays residue (below).
- `term.lapse` as a form — positive in-year presence ∧ none-at-anchor
  ∧ no closure verb: catches its one specimen (75288/2005/fx) at
  3/73 NU-2 false (59527/2018/cp, 769520/2005/fx, 1407704/2012/eq —
  programme-presence phrasing on INACTIVE rows). Carried as a
  **read-level shape only**: in a whole read, "outstanding at times
  during the year, none at year-end, no closure event anywhere" is
  EXITED evidence; as a leaf/form it is not separable.
- `term.dedesig_lang` and `term.aoci_residue_lang` as detectors —
  priced in the table above; both survive only as *candidate
  vocabulary* for the leaf asks and the AOCI mechanical form (§AOCI),
  never as spots.

## The DEDESIGNATED flag — the set's account

6 current heads carry dedesignated=true — 823277/2016/ir,
940944/2018/eq, 1136893/2024/fx, 737468/2009/ir, 1481792/2022/ir,
1032033/2002/ir — **all ACTIVE_YE, none EXITED**. The flag population
is therefore disjoint from the EXITED population on current gold,
which is the specimen form of SPEC §1's orthogonality (and of the
reverse ordering: 916540/2012/ir is EXITED with a still-amortising
AOCI balance and dedesignated=false on its head — the event there was
settlement on repayment, recorded in the row's note). The flag's
detector is the event read: hedge accounting *discontinued for a
named position* (event + position + AOCI treatment), never the
never-designated surface (R-B6). This lane's deposit rule for its own
reads: a dedesignation event found on any class's look is recorded on
that class's row in the same deposit (CORE.md whole-core rule), with
the AOCI tail stated in the evidence string.

## Residue — the 3 EXITED heads the v1 combination misses, by shape

- **Lapse without an event** — 75288/2005/fx: in-year presence, none
  at anchor, no closure verb in the filing. Read-level shape above;
  no form separates it (priced).
- **Settlement by exercise of a held right, entry pre-year** —
  1179929/2010/ir: auction-rate-securities rights entered 2008,
  exercised/settled at par in-year; the closure attaches to the
  *underlying securities'* sale, and the in-year leg is an exercise,
  not an entry. A candidate form (held-right ∧ exercised/settled
  in-year) has this one specimen; it enters the leaf asks as
  vocabulary, priced on the hunt's return, not adopted on n=1.
- **Terse dated closure** — 3673/1999/ir: "The swap and option were
  terminated in June 1999" is the whole evidence string; the
  termination *is* the in-year transaction, dated in-year. The form
  version (dated closure) is eliminated above; at read level the
  shape is unambiguous. Named as the evidence-string form's limit,
  not as a classification undecidability.

## AOCI mechanical signature — lane 10's half of the joint form (lanes 08/09)

Lane 09 priced the phrase forms inseparable (live-hedge AOCI
mechanics fire in the same windows as residue). The separating
signature is mechanical, per R-D2 v2, and its termination-side
statement is this lane's contribution; the table-side statement is
lane 08's, the share/boilerplate side lane 09's. Over linearized
table text (SPEC §2: no geometry — period columns read in linearized
order, captions kept), the residue signature for a class is the
conjunction:

- **A1** a reclassification-out-of-AOCI row naming the class's
  instrument/hedge, with a **nonzero** amount in the current-period
  column;
- **A2** **zero** current-period OCI recognition for that class's
  hedges (the recognition row zero/dashed, or no recognition row
  where the reclassification row stands);
- **A3** **no position** for that instrument in the filing's
  current-period fair-value/location table (row absent or zero
  across the current column), or no such table at all;
- **A4 (tail marker, optional)** a still-amortising balance with a
  stated runoff end (916540/2012/ir: original term ending Apr 2012,
  in-year — the pre-year-closure-with-in-year-residue shape).

A live hedge fails A2 and A3 by construction; a settled-this-year
position fails A1's *residue* reading only in combination with A2/A3
(its recognition row is nonzero). Price status: **specified, not yet
priced** — evidence strings do not carry column values, so no honest
price exists on this pass's basis. The discharging price is a venue
body pass over the R-D2 specimen set (916540/2012/ir positive;
Darling FY2012 live-AOCI negative, per lane 09 pass 1; the enlarged
panel's AOCI rows), run jointly with lanes 08/09 and recorded in the
joint report named in lane 09's owed items. Until that price lands,
the signature is a read-level rule (it is R-D2 v2, already binding on
readers), not a form.

## Leaf asks — hunt forms (1)–(3), specified for lane 02 / lane 13's draw specification

The leaf set carries none of this lane's legs (lane 11's
sized-by-absence finding, confirmed for the dedesignation and
completion families). Asks, each per class (ir/fx/cp/cr/eq) unless
stated, NEAR widths provisional at 20 (lane 03's priced pre-133
anchor width) until the pipeline's width sweep prices them per class:

1. **`term.none_outstanding.<class>`** — none-outstanding phrase
   leaves: (no | none | not | did not have any | had no | no unsettled)
   within NEAR of a class instrument term, ∧ an outstanding/at-anchor
   surface (outstanding | in place | unsettled | held). Class
   instrument terms are the battery's per-class lists; generic
   instrument terms do not build this leaf (R-B12 — the leaf is the
   class term's leaf).
2. **`term.closure_near.<class>`** — closure-verb stems (the expanded
   set in the table, verbs and nouns split as acct-cik splits them)
   NEAR a class instrument term. This is form (1)'s second leg; the
   hunt conjunction is leaf (1) ∩ leaf (2) at filing level, drawn
   with its symmetry pairing.
3. **`term.completion.eq`** — (completed | finalized | finalised |
   settled) NEAR (accelerated share repurchase | ASR | share
   repurchase forward | forward stock purchase). Form (2); eq only.
4. **`term.dedesig.<class>`** — (dedesignat* | de-designat* |
   discontinu* NEAR hedge accounting/designation) leaves: the flag's
   hunt vocabulary; draws from it enter as flag candidates, read for
   the event, never as state evidence.
5. **`term.causation.ir`** (form (3)'s leaf-able half) — (paid down |
   repaid | payoff | paid in full) NEAR (swap | cancelled |
   terminated) — plus the location construction lane 11 named
   (Band A ir cells whose t filing's derivatives note is absent),
   which rides capture, not leaves.
6. **`term.rights_settled`** (residue vocabulary, n=1, priced on
   return) — (rights | put option) NEAR (exercised | settled at par)
   per class where the battery carries the instrument term.

## Reconciliation line (convergence look, SPEC §7)

Inventory checked: `harvest/acct-cik-inventory-2026-11-29.md` (lane
02, first edition). This lane's relevant set is named in
`lanes/10-termination.md`. Gaps found, both directions: **acct-cik
carries no dedesignation vocabulary at all** (no dedesignat* /
de-designat* form in any module — the flag's vocabulary is
programme-grown, specimen-first) and **no completion vocabulary**
(completed/finalized as closure verbs are absent from
TERMINATION_VERBS — the ASR shape is programme-grown likewise); both
enter lane 13's growth queue as programme-only forms. In the other
direction, acct-cik's safeguarded settlement apparatus
(SETTLEMENT_MODIFIERS restrictions on settl*) and its strict-
termination instrument anchoring are carried into this set's
definitions (the settlement leg prices only with its modifiers /
instrument anchor, never as a bare stem) — convergence as source,
promotion only on this pass's prices.

## Owed, named

- **Body price of term v1** — venue pass over held bodies (the
  pass-3 probe's population form, extended to the v1 legs), kept /
  eliminated / carried per era × class. Discharging record: a
  term-pass-2 report under `pricing/` with its venue run IDs.
- **AOCI mechanical price** — joint with lanes 08/09, as above.
- **Blind reads** — lane 13's queues as they stand in the repo: the
  EXITED draw ledger (`pricing/nonuse-exited-draw.csv`, 300 rows,
  unseen-unverified), lane 13's unseen ledger
  (`scratch/stream/enlarged/unseen-ledger.csv`), and the seen-pass
  reader residue (`scratch/stream/seen/residue.jsonl`). This lane's
  reads staff from them on lane 13's assignment, EXITED stratum
  first, deposits through lane 13 under CORE.md.
