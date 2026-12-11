# Lane 12 pass 1 — Item 7A / sensitivity, credit-collateral, CREDITDQ: population account + first prices

Findings first. Basis of this pass: the register at HEAD (3,514 rows,
603 filings) — counts are rows whose deposited **evidence/features text
cites** the form. That prices the form *as cited in gold evidence*,
which is resolver-selected; it is not a body-firing price. The firing
price over held bodies is the named follow-on (venue job, below).
Selection symmetry caveat stands: an evidence-cited form is biased
toward the verdict it was cited for, so ACTIVE-side rates here are
ceilings and INACTIVE-side rates are the load-bearing direction.

## Findings

1. **CREDITDQ is eliminated as cr evidence — 0/29.** Every cr row whose
   evidence cites a CREDITDQ shape (collateral pledged/received,
   margin, netting/ISDA/credit-support, contingent obligation,
   downgrade/ratings trigger) is INACTIVE for cr: collateral 16/16,
   contingent 13/13, ratings 21/21, downgrade 1/1 (overlapping sets;
   union 29 rows, all eras). In gold, the apparatus is uniformly
   **counterparty context over another class's book** (24545 FY2004
   reciprocal collateralization; 2969 FY1999 $107M collateral posted in
   the firm's favour; 92230 FY2003 $62.3M cash collateral received —
   all cr INACTIVE). Disposition: CREDITDQ prices as a **context /
   corroboration feature for the host book's class**, never as cr
   evidence — the two ACTIVE-side corroboration specimens are
   host-class rows (1128361 FY2003 ir: collateral pledged to the swap
   counterparty beside swaps outstanding; 1552797 FY2015 cp: $0.8M
   cash collateral held by brokers beside open swaps). Plugs into
   lane 14's cascade as a context pass on this price.
2. **The standing 7A hypothesis is half right, and the split is the
   form, not the section.** Hypothetical language in evidence:
   36 rows, 24 INACTIVE / 12 ACTIVE — context mass, as hypothesised.
   Sensitivity language: 119 rows, 65 INACTIVE / 52 ACTIVE / 1 EXITED —
   no separation in either direction at any era. **VaR is the
   exception that refutes the blanket form**: 26 rows, 25 ACTIVE_YE /
   1 INACTIVE, concentrated pre-2001 (24/26), where a VaR presentation
   is a book-measurement statement, not an illustration. Named
   sole-surface specimen: **74091 FY2000 cp ACTIVE_YE (Tosco)** — the
   MD&A VaR passage ("measured VAR … at December 31, 2000 … was not
   material", exposure sensitive to "changes in Tosco's holdings of
   derivative instruments") is the surface that states a book exists
   at the anchor; immaterial size does not defeat it (R-D7 form).
   79731 FY1998 cp is the paired form (market-risk note + VaR limits
   over a stated forward book).
3. **Item 7A as a location carries nothing by itself.** 704 rows cite
   Item 7A in location/evidence (287 filings): 455 INACTIVE /
   221 ACTIVE / 14 EXITED / rest UNRESOLVED — the section is where
   non-use statements (NU-1), stated practice (1628280 FY2018 cr,
   R-B8), and genuine sole-carrier positions (26172 FY2016 fx 7A
   sensitivity on outstanding forwards; 1552797 FY2015 cp Item 7A)
   all live. No 7A-section probe prices as a detector in either
   direction; what prices is the sentence shape inside it.
4. **Contingent-features / credit-quality apparatus: no gold specimen
   yet prices it as a feature.** The contingent mass in cr evidence
   is guarantees, recourse obligations, and contingent consideration
   (94344 FY2004, 2310 FY1997, 721693 FY2011) — all rejected at read
   as non-positions. The genuine ASC 815 contingent-feature shape
   (ratings-downgrade trigger → collateral-posting obligation on a
   live book) has **zero cited specimens in gold in either
   direction** — a thin cell, hunted not calibrated (follow-on 3).

## Population account (register at HEAD)

| set | rows citing in evidence | filings | ACTIVE | INACTIVE | EXITED/UNRES |
|---|---|---|---|---|---|
| Item 7A (location/evidence) | 704 | 287 | 221 | 455 | 14 / 14 |
| sensitivity | 119 | ~105* | 52 | 65 | 1 / 1 |
| hypothetical | 36 | 32 | 12 | 24 | 0 |
| VaR | 26 | 17 | 25 | 1 | 0 |
| collateral (all classes) | 23 | 22 | 3 | 19 | 0 / 1 |
| netting/offsetting | 143 | 42 | 85 | 57 | 1 |
| ISDA / master / credit support | 81 | 26 | 41 | 40 | 0 |
| contingent / downgrade / ratings (all classes) | 128 | — | 38 | 87 | 2 / 1 |
| CREDITDQ shapes, cr rows only | 29 | — | **0** | **29** | 0 |

*location+features basis for the 7A row; features-only basis below it.

Netting and ISDA split near-evenly because both are cited as the
host book's documentation wherever a book exists — context in both
directions, confirming finding 1's disposition for the whole
documentation family (acct-cik `contract.py`, inventory G4).

Held bodies/fixtures probes can run on now: `scratch/regbodies.sqlite`
(222 bodies, the lane 11 zero-probe basis), `store/filings/` (46
filing dirs), `store/pre2001/` + the 487-body pre-2001 store, and
lane 13's drain queue (233 packets, `queue/seen-pass1/packets/`).
No new capture is needed for the follow-on firing pass.

## Pass report — kept / eliminated / carried

- **Eliminated as evidence (priced):** CREDITDQ shapes → cr verdict
  (0/29 ACTIVE; error if fired as cr evidence = 29 false-ACTIVE per
  29 fires on this basis). Hypothetical-tier forms (acct-cik
  `hypo.py` tiers 1–2) → any class verdict (24/36 INACTIVE, and the
  12 ACTIVE rows cite the hypothetical language as the *rejected*
  surface, never the grounding one).
- **Kept as context/feature (priced):** collateral / margin /
  netting / CSA sentence shapes, as corroboration on the host
  book's class row only, in combination (SPEC §7 combination
  pricing; FEATURES.md registration owed before any deposit use —
  proposed key `creditdq.context`, lane 12, tri-state).
- **Carried (unpriced, named):** (a) VaR as a pre-2001 spotting
  combination — VaR statement ∧ anchor-dated ∧ book reference
  (25/26 on the cited basis is a ceiling, not a firing price);
  (b) sensitivity-table shapes per era × class (no separation on
  the cited basis; firing price owed); (c) contingent-features
  apparatus (zero gold specimens — thin cell).

Errors per era × class, VaR-in-evidence (the only set with a
direction): pre01 cp 10A/0I, fx 5A/0I, ir 5A/0I, eq 4A/0I, cr 0A/1I;
01-08 cp 1A/0I; all other eras empty. Sensitivity-in-evidence
errors concentrate 19+ ir (0A/7I) and pre01 ir (10A/12I/1E) — a
firing pass on sensitivity language manufactures false-ACTIVE in
the modern era and misses nothing it doesn't also falsely keep
pre-2001.

## Follow-ons (priced next, in order)

1. Venue body-firing pass over the 222 regbodies + held store:
   hypo tiers, VaR combination, collateral/CSA shapes fired over
   bodies (not evidence text) → true firing P/R per era × class.
   Venue form only; routed per the fleet rule.
2. FEATURES.md registration of `creditdq.context` + deposit of the
   corroboration specimens through lane 13's claim form.
3. Contingent-features hunt: ACTIVE cr filings with live books
   (874766 FY2013, 1047469 FY2010, 5272 FY1996–2000) read for
   downgrade-trigger / collateral-posting clauses as specimens —
   the cell is at zero and is hunted, not priced.
