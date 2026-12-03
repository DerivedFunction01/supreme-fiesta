# N1c sibling branch priced — the physical-contract family at J-N1

Lane 11 (non-use), successor 2, 2026-12-02. Discharges the open
item named in `pricing/nonuse-chains-beacon-2026-12-02.md`:
the physical-contract family carried at J-N1 as a named unpriced
sibling branch pending lane 14's split. The split is in the repo:
`pricing/instrument-reconciliation.md` (lane 14, commit 035cf051)
routes the physical-sense family to lane 11 by sense, with the
machine form in `pricing/instrument-intake-queue.json`
(`physical_sense_to_lane11`, class cp, 10 forms: commodity fixed
price contract(s), commodity price contract(s), fixed-price
contract(s), electricity forward purchase contract(s), physical
delivery contract(s), physical forward agreement(s), physical
forward contract(s)).

## Basis and method

Evidence-string basis over chain heads of `register/knowns.csv`
(head = last row per CIK × fiscal year × class; 23,225 heads at
this pass) — every priced row rests on a whole-document read
already in the register; no filing body was re-read and no
SEC/EFTS work ran at this seat. Script:
`pricing/nonuse_n1c_boilchain_probe.py`; data:
`pricing/nonuse-n1c-boilchain-data.json`. All 23 leg-A hits were
then read in their evidence context at this seat (specimen read
below), because the evidence basis is adjudicator prose and a
regex count over it is a component price, never a derivation
(SPEC §7 combination rule).

## Prices

Leg A — a physical-sense form in the class evidence (cp scope;
the family is cp-only in the split and every hit is a cp row):

| state | rows / filings |
|---|---|
| INACTIVE | 8 / 8 |
| ACTIVE_YE | 15 / 15 |
| EXITED_YE | 0 |
| UNRESOLVED | 0 |

The form alone separates nothing: it fires on ACTIVE books
nearly twice as often as on INACTIVE rows. The specimen read
shows why — the same surface carries three different senses:

- **INACTIVE side (8):** ordinary physical business, or its
  absence. Physical delivery as the sales form itself (61398
  FY2010); fixed-price supply procurement (16099 FY2011, 789356
  FY2009); executory supply contracts kept outside the derivative
  population entire (1877322 FY2022); and absence mentions where
  the adjudicator records that no such contracts exist (891014
  FY2007, 4977 FY2025, 917273 FY2008, 1309141 FY2011). No INACTIVE
  specimen carries a derivative position through the form, and
  none grounds its row on an NPNS election stated in the
  evidence.
- **ACTIVE side, the form is the book (10):** the contracts are
  carried / fair-valued derivative positions described in
  physical or fixed-price terms — forward fixed-price contracts
  with fair-value tables (1323468 FY2007, 811596 FY2014, 717423
  FY2021), commodity price contracts defined as the desk's
  derivative instruments (70040 FY1996/FY1997), fair-valued
  commodity price contracts in the Note 13 table (55785 FY2015),
  firm-priced supply contracts grounded as cp positions (65632
  FY2000, 918944 FY2000), fixed-price inventories hedged as a
  standing book (34616 FY1997, 823277 FY2005).
- **ACTIVE side, election inside an active filing (5):**
  1376986 FY2009, 1528356 FY2012, 1506307 FY2019, 49648 FY2011
  and FY2017 — a genuine NPNS election retires the elected
  physical forwards under R-B9, and other instruments ground
  ACTIVE_YE. In both 49648 specimens the election's own stated
  scope excludes part of the book (natural-gas purchase forwards
  in FY2011; the same exclusion plus a nominal power population
  in FY2017), and the excluded part is what carries the row.

Combination — leg A ∧ an NPNS-election realization in the same
evidence: the regex form counts 3 INACTIVE / 8 ACTIVE, and the
specimen read reverses the INACTIVE side entire: all three
(1877322 FY2022, 4977 FY2025, 789356 FY2009) are negated or
absent elections — the evidence states there is no election, or
no book for one to retire. **True filer-stated elections
grounding an INACTIVE row through this family: 0.** The two NPNS
specimens of record (1481792 FY2022 cp, 927632 FY2000 cp, NU-3
proper) do not fire leg A at all — the family's forms are not
the election's surface. On the ACTIVE side the combination's 8
hits are the election-inside-active-filing sense above (5) and
book-description contexts (3).

Wide variant (the chains account's routing description priced
as a form: generic "commodity contract(s)", fixed-price purchase
contracts, supply contracts, purchase obligations): 1,875
INACTIVE rows / 163 ACTIVE_YE / 9 EXITED_YE — adjudicator
looked-and-absent prose is saturated with obligation language,
so the wide form is a population leaf only. It confirms the
split's discipline: the family prices by sense, never by the
generic word (checklist item 2).

## Verdict at J-N1

The physical-contract family is **not an absence realization**
and does not enter J-N1 as a sibling realization branch. Its
priced form at the junction is a routing branch:

- A physical-sense form in evidence routes the cp row to the
  read with no state weight in either direction (8 INACTIVE /
  15 ACTIVE_YE on gold).
- An explicit NPNS exception stated for identified contracts
  (NU-3 / R-B9) excludes **those contracts** from the position
  population — contract-scoped non-usage inside the filing,
  exactly as the chains account conditioned it — and the
  remainder of the book decides the class row. An election
  never realizes class INACTIVE; INACTIVE still closes only
  at L4, the whole read.
- The branch's one discriminating use is negative at span
  level: a physical form carrying a fair-value / carrying
  surface in the same evidence is position language, not
  non-use language (the 10 book specimens), and is routed out
  of the non-use chain at the junction.

This closes the N1c open item in the chains account. NU-3
proper (2 specimens) stands unchanged as J-N1's election branch.
