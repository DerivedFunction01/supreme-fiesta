# Filer self-reference forms — tracked list (lane 13 register)

Opened 2026-11-29 (owner direction). **Purpose: subject attribution is
register infrastructure.** The register's stance tests all turn on who a
sentence's subject is — the CP futures stance test (the filer as a party
to the instrument vs the CFTC frame), the non-use forms (who is stating
the absence), the participation family (who sold the protection) — and a
filer names itself in many forms. This list tracks those forms, grown by
specimen like any other register artefact: a form enters with the
specimen that priced it, and a form no source exposes is a named gap,
not an assumption.

Lane 02 prices the acct-cik exposure claim against this list; forms it
does not expose come back as named gaps for the list to grow by.

| Form | Specimen(s) where priced in the register's evidence |
|---|---|
| **we / our / us** | Lane 11's mined non-use form — "to date **we** have not [entered into …]" — the first-person absence statement the NU forms price (pricing/nonuse-pass1.md, pass 2). |
| **the Company** | The generic corporate self-name across the register's reads — e.g. Cabot 16040's notes (the KNE warrants specimen), Heinz 46640 Note 12 (the R-B1 v2 specimen). |
| **the registrant** | The formal filing voice in pre-2001 era prose (lane 03's mining population, mining/pre2001-pass1.md). |
| **the partnership** | Partnership filers speaking as the partnership — Indiantown Cogeneration, L.P. 927632 (the R-B9 NPNS specimen). |
| **the Bank** | Bank-form filers in the participation family — Regions 1193125 FY2010, NBT 1140361 FY2017, BankUnited 1504008 FY2023, WSFS 828944 FY2010, FNB 37808 FY2019: the bank as seller of participations / protection is the stance the family prices. |
| **the Fund** | Dean Witter Cornerstone Fund III 737000 FY1998 — the fund-form filer whose whole position set is stated in fund voice (the VaR-table specimen). |
| **the Trust** | Tracked per the owner's list; no register specimen priced yet — first specimen enters when a read names one. |
| **the Corporation** | Tracked per the owner's list; no register specimen priced yet — first specimen enters when a read names one. |

Growth rule: a new form (or a new specimen for a standing form) is added
in the commit that deposits the row or prices the pass that surfaced it,
named with its CIK and year. Forms are never added from intuition —
only from a specimen in hand.

## Convergence and the growth queue (owner direction, 2026-11-29)

The programme's tracked lists **converge on what acct-cik lists for its
modules** — acct-cik's module lists are the reference inventory this
list reconciles against (the same convergence governs the draw
specification's specifics lists and EQ seeds). Lane 02 produces the
reconciliation in both directions — listed-not-carried and
carried-not-listed, per list — and the named gaps enter this file as
the list's **growth queue**. A gap closes **by specimen or by the priced
exposure check, never by inheriting the module list wholesale**:
convergence sources the list; the promotion discipline (a form enters
only with the specimen that priced it) is unchanged.

Growth queue — first intake (lane 02's priced self-reference check,
2026-11-29). The check, against acct-cik's subject inventory
(`defs/shared_context.py` SUBJECTS): **6 of the 8 tracked forms are
exposed** — we/us, the Company, the registrant, the partnership
(+ general/limited partner), the Trust, the Corporation. The
expectation does not hold in full; the named gaps:

- **the Bank — no subject form anywhere in acct-cik** (banks appear
  only as counterparty name lists and noise tests). The gap is in the
  lists, not the filings: over the 487 held bodies the Bank occurs in
  97 bodies / 935 mentions. Disposition per the rule: the register's
  Bank entry **stands as carried, grown by specimen** (the participation
  family's five bank filers) and is never inherited from the module
  list; the acct-cik-side absence is lane 02's inventory fact.
  *Owner: lane 02 (inventory side); register side closed by specimen.*
- **the Fund — no subject form anywhere in acct-cik** (funds appear
  only as exclusion context). In prose over the 487 bodies: 29 bodies /
  217 mentions. Same disposition: the register's Fund entry stands as
  carried, grown by specimen (Dean Witter Cornerstone Fund III).
  *Owner: lane 02 (inventory side); register side closed by specimen.*
- **our — partial exposure in acct-cik; CLOSED by specimen at this
  seat (2026-11-29)**: present only inside the optional determiner
  DET_OPT, not a listed pronoun beside we/us — but the register's
  reads attribute positions through it in both directions. Specimen
  of record: **906345 FY2011 ir ACTIVE_YE** — "The fair value of
  **our interest rate swap** totaled approximately $16.6 million as of
  December 31, 2011": the position's attribution to the filer rides
  on the possessive form. Second ACTIVE specimen: 906553 FY2003 ir
  ("If we had terminated **our swaps** as of December 31, 2003…").
  INACTIVE-side specimens stand too (75288 FY2005 ir, 1529377 FY2012
  ir — "our hedging strategy/activities" programme prose read and
  priced as non-use context). The form stands in the tracked list as
  a priced subject form in its own right; the acct-cik-side partial
  exposure remains lane 02's inventory fact. *Owner: lane 13 — closed.*

Scoping fact carried with the intake: the prose capture the inventory
reports against is web_data.db (sqlite), **not present in this
checkout** — the inventory reports its schema and expected shape from
the code, and its absence stands as lane 02's named gap, bounding what
the exposure check can price until the capture is present.

**Cadence (standing form, 2026-11-29).** The convergence look is
**periodic**: every lane re-looks against lane 02's acct-cik module-list
inventory on its own pass cycle, and **each pass report carries a
reconciliation line** — the inventory date checked, and the gaps found
or none — for its own lists and vocabulary. A lane's reconciliation
line is part of its pass record; a stale line (passes landing without
one) is visible from this register's seat and is named when seen.

**Form of the look (owner direction, 2026-11-29).** The first pass is
**scoping**: each lane names which set of acct-cik modules or files will
become relevant to its work, recorded in its lane file. The look is
then **due every hour** against that scoped set, and it is **actuated
upon** — gaps the hourly scripted check finds land in the growth queues
as entries to be worked (closed by specimen or by the priced exposure
check, as the rule stands), **with the owning lane named** on each
entry. The queue's hourly intake is part of this accounting: an entry
that sits unworked is visible the same way a stale reconciliation line
is, and is named the same way.
