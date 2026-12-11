# Lane 07 — ITEM 2 leaf set (co-occurrence pass, lane 13 call)

Assembled verbatim from this lane's pricing files of record. No expression
has been invented, normalized, re-expressed, or completed: each leaf's
expression is copied exactly as carried in its source. Where a priced shape
is carried only as a prose description (no boolean/NEAR/phrase expression
form in the pricing files), its expression field reads "carried as prose
only — see source" and points at the source.

## Findings first

- **Total leaf count: 63.**
- By family:
  - NEAR tranche 1 (`pricing/lane07-near-tranche1.md`): **16**
  - NEAR tranche 1b (`pricing/lane07-near-tranche1b.md`): **16**
  - Prose shapes / NU forms / S-features (`pricing/lane07-prose-pass1.md`,
    `pricing/lane07-prose-pass1-data.json`): **22**
    (shape 4 phrase candidates 8, NU forms 7, S-features 7)
  - Dated-position / future-maturity templates
    (`pricing/lane07-prose-pass1-templates-data.json`): **9**
  - Tier-1 fallback (`pricing/lane07-tier1-fallback.md`,
    `pricing/lane07-tier1-fallback-data.json`): **0**
- **Source carrying no expression-form leaves:** the tier-1 fallback data
  file carries per-filing records (475 records: cik, fiscal_year, class,
  era, gold state, tier1, table_any, prose) and an era|class|form tally —
  no leaf expressions. Its priced outcome is era × class fallback decisions
  (pre2001 fx and fas133 ir ship tier 1), not leaves; nothing is invented
  for it here.
- **Expressions not carried verbatim (prose only):** NU-1–NU-6 and NU-0
  (7), S1–S5 and the S1|S2 / S1&S2 combination keys (7), and all 9 template
  leaves — the pricing files name and price these shapes but carry their
  definitions as prose (the templates' definitions are acct-cik's sentence
  checkers in `prefilter_evidence.py`, outside the pricing files). The 8
  shape-4 phrases and all 32 NEAR-tranche tuples ARE carried verbatim in
  expression form.
- Anchor-audit and lock-rule dispositions from the tranche records are
  preserved below as classifications, unaltered.

## Family 1 — NEAR tranche 1 (16 leaves)

Source: `pricing/lane07-near-tranche1.md`. Era scope as carried: counted
over the era stock, both prose eras, FY1996–2008 (pre-133 / FAS 133).
Anchor audit of record (owner rule, retroactive, 2026-11-30; SPEC §7): 13
of the 16 tuples are UNMARKED — neither operand is an anchored term — and
are owed re-expression in anchored form as tranche 1b; the 3 anchored
tuples stand. Staging classification of record (owner rule, 2026-11-30 —
cascade leaves anchor for usage and activity): pos-entered-swap and
pos-entered-swaps are cascade candidates; pos-notional-amount is
context/population only, never a cascade leaf. Form rule of record (owner,
2026-11-30 — phrase form first; NEAR is the list fallback):
pos-notional-amount's pair is contiguous and re-issues as a phrase leaf —
`("pos-notional-amount", "gen", "phrase", "notional amount", "lane07-near-t1", "control")`
— while its NEAR count prices the interrupted form only;
pos-entered-swap/swaps stand as NEAR (the interrupted construction). Lock
rule of record (owner, 2026-11-30): the re-issued pos-notional-amount
phrase is unlocked — a population leaf.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| nil-no-contracts | gen | both prose eras (FY1996–2008) | `no NEAR(5) contracts` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| nil-agreements-place | gen | both prose eras (FY1996–2008) | `agreements NEAR(3) place` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| nil-instruments-outstanding | gen | both prose eras (FY1996–2008) | `instruments NEAR(4) outstanding` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| nil-no-longer | gen | both prose eras (FY1996–2008) | `no NEAR(4) longer` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| pos-contracts-outstanding | gen | both prose eras (FY1996–2008) | `contracts NEAR(2) outstanding` | unmarked — owed re-expression (tranche 1b); role control | lane07-near-tranche1.md |
| pos-contracts-purchase | cp | both prose eras (FY1996–2008) | `contracts NEAR(4) purchase` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| pos-entered-swap | ir | both prose eras (FY1996–2008) | `entered NEAR(5) swap` | cascade candidate (anchored; stands as NEAR — interrupted construction); role spot | lane07-near-tranche1.md |
| pos-entered-swaps | ir | both prose eras (FY1996–2008) | `entered NEAR(5) swaps` | cascade candidate (anchored; stands as NEAR — interrupted construction); role spot | lane07-near-tranche1.md |
| pos-remains-effect | gen | both prose eras (FY1996–2008) | `remains NEAR(3) effect` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| pos-notional-amount | gen | both prose eras (FY1996–2008) | NEAR form as carried: `notional NEAR(2) amount`; re-issued phrase leaf as carried: `("pos-notional-amount", "gen", "phrase", "notional amount", "lane07-near-t1", "control")` | population/control only — never a cascade leaf; re-issued phrase is unlocked (population leaf); role control | lane07-near-tranche1.md |
| exit-terminated-during | gen | both prose eras (FY1996–2008) | `terminated NEAR(4) during` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| exit-settled-during | gen | both prose eras (FY1996–2008) | `settled NEAR(4) during` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| exit-matured-year | gen | both prose eras (FY1996–2008) | `matured NEAR(4) year` | unmarked — owed re-expression (tranche 1b); role spot | lane07-near-tranche1.md |
| practice-time-time | gen | both prose eras (FY1996–2008) | `time NEAR(2) time` | unmarked — owed re-expression (tranche 1b); role false_friend | lane07-near-tranche1.md |
| practice-periodically-enter | gen | both prose eras (FY1996–2008) | `periodically NEAR(4) enter` | unmarked — owed re-expression (tranche 1b); role false_friend | lane07-near-tranche1.md |
| practice-may-enter | gen | both prose eras (FY1996–2008) | `may NEAR(4) enter` | unmarked — owed re-expression (tranche 1b); role false_friend | lane07-near-tranche1.md |

## Family 2 — NEAR tranche 1b, anchored re-expressions (16 leaves)

Source: `pricing/lane07-near-tranche1b.md`. Era scope as carried: era stock
FY1996–2008, era split pre-133 (FY<2001) / FAS 133 (FY2001–2008). Form rule
of record (owner, 2026-11-30 — phrase form first; NEAR is the list
fallback): a grammatically zero-distance construction issues as an exact
phrase leaf; NEAR is spent only on the interrupted construction. Staging
classification of record (owner rule, 2026-11-30; SPEC §7): cascade
candidates are pos-purchase-grain, pos-swap-effect, exit-swaps-terminated,
exit-swaps-settled, exit-swap-matured; pos-swaps-outstanding and
pos-forwards-outstanding are cascade candidates only in locked form — as
staged, unlocked, they are population leaves (lock rule of record: a good
contiguous phrase is locked in by a present-usage anchor — the filing's own
year in the assertion's date position, or a present-usage word; the nil
family's phrases nil-no-irs-agreements and nil-list-contracts-outstanding
are likewise unlocked); context/population only (never cascade leaves):
the nil family entire and the practice family entire.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| nil-no-irs-agreements | gen | FY1996–2008 (pre-133 / FAS 133) | phrase: `no interest rate swap agreements` | context/population only — never a cascade leaf; unlocked; role spot | lane07-near-tranche1b.md |
| nil-no-swaps-closedbook | gen | FY1996–2008 (pre-133 / FAS 133) | `no NEAR(4) swaps` | context/population only — never a cascade leaf; carries tranche 1's nil-no-longer shape; role spot | lane07-near-tranche1b.md |
| nil-list-contracts-outstanding | gen | FY1996–2008 (pre-133 / FAS 133) | phrase: `no forward and option purchase contracts outstanding` | context/population only — never a cascade leaf; unlocked; role spot | lane07-near-tranche1b.md |
| nil-no-options | gen | FY1996–2008 (pre-133 / FAS 133) | `no NEAR(4) options` | context/population only — never a cascade leaf; role spot | lane07-near-tranche1b.md |
| nil-derivative-outstanding | gen | FY1996–2008 (pre-133 / FAS 133) | `derivative NEAR(4) outstanding` | context/population only — never a cascade leaf; role spot | lane07-near-tranche1b.md |
| pos-swaps-outstanding | gen | FY1996–2008 (pre-133 / FAS 133) | phrase: `swaps outstanding` | cascade candidate only in locked form; as staged unlocked — population leaf; role control | lane07-near-tranche1b.md |
| pos-forwards-outstanding | gen | FY1996–2008 (pre-133 / FAS 133) | phrase: `forwards outstanding` | cascade candidate only in locked form; as staged unlocked — population leaf; role control | lane07-near-tranche1b.md |
| pos-purchase-grain | cp | FY1996–2008 (pre-133 / FAS 133) | `purchase NEAR(4) grain` | cascade candidate; role spot | lane07-near-tranche1b.md |
| pos-swap-effect | ir | FY1996–2008 (pre-133 / FAS 133) | `swap NEAR(4) effect` | cascade candidate; role spot | lane07-near-tranche1b.md |
| exit-swaps-terminated | gen | FY1996–2008 (pre-133 / FAS 133) | `swaps NEAR(4) terminated` | cascade candidate; role spot | lane07-near-tranche1b.md |
| exit-swaps-settled | gen | FY1996–2008 (pre-133 / FAS 133) | `swaps NEAR(4) settled` | cascade candidate; role spot | lane07-near-tranche1b.md |
| exit-swap-matured | ir | FY1996–2008 (pre-133 / FAS 133) | `swap NEAR(4) matured` | cascade candidate; role spot | lane07-near-tranche1b.md |
| practice-time-swaps | gen | FY1996–2008 (pre-133 / FAS 133) | `time NEAR(8) swaps` | context/population only — never a cascade leaf (false-friend population); role false_friend | lane07-near-tranche1b.md |
| practice-time-forwards | gen | FY1996–2008 (pre-133 / FAS 133) | `time NEAR(8) forwards` | context/population only — never a cascade leaf (false-friend population); role false_friend | lane07-near-tranche1b.md |
| practice-periodically-forward | fx | FY1996–2008 (pre-133 / FAS 133) | `periodically NEAR(5) forward` | context/population only — never a cascade leaf (false-friend population); role false_friend | lane07-near-tranche1b.md |
| practice-may-swaps | gen | FY1996–2008 (pre-133 / FAS 133) | `may NEAR(5) swaps` | context/population only — never a cascade leaf (false-friend population); role false_friend | lane07-near-tranche1b.md |

Superseded forms named in tranche 1b's counting request (not leaves, not
counted): nil-no-swaps `no NEAR(6) swaps`, nil-no-forwards
`no NEAR(5) forwards`, and the two NEAR controls; nil-no-options' width
dropped 5 → 4 in the issued form above.

## Family 3 — Prose shapes, NU forms, S-features (22 leaves)

Sources: `pricing/lane07-prose-pass1.md` and
`pricing/lane07-prose-pass1-data.json`.

### Shape 4 — bare comparison phrases (8 leaves) — ELIMINATED

Shape 4 standalone is **ELIMINATED as a standalone shape, both eras** (the
phrase names no disappearance; nothing in the phrase leg separates a
vanished position from ordinary comparative prose). Its surviving form is
the S3 compound below. The 8 candidate phrases below are the shape's leaves
as carried in the data file's `shape4_bare_comparison_pre133_panel` (priced
on the pre-133 panel, `mining/pre2001-pass1/2.json`); class scope as
carried: ir/fx/cp (the fixture panel join carries no cr/eq); era scope as
carried: pre-133 panel.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| compared with | ir/fx/cp (panel basis as carried) | pre-133 panel | `compared with` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| compared to | ir/fx/cp (panel basis as carried) | pre-133 panel | `compared to` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| relative to | ir/fx/cp (panel basis as carried) | pre-133 panel | `relative to` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| in comparison with | ir/fx/cp (panel basis as carried) | pre-133 panel | `in comparison with` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| when compared with | ir/fx/cp (panel basis as carried) | pre-133 panel | `when compared with` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| in the prior year | ir/fx/cp (panel basis as carried) | pre-133 panel | `in the prior year` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| in contrast to | ir/fx/cp (panel basis as carried) | pre-133 panel | `in contrast to` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |
| as opposed to | ir/fx/cp (panel basis as carried) | pre-133 panel | `as opposed to` | eliminated (shape 4 standalone) | lane07-prose-pass1-data.json |

### Shape 3 — strategic-non-use compounds, NU forms (7 leaves)

Priced per form in `lane07-prose-pass1.md` (basis
`pricing/nonuse-pass1-data.json`, 1,115 heads; era and class are separate
marginals in that artefact, the era × class cross-tab is not held). Class
scope as carried: cross-class (class marginals span all five classes). Era
scope as carried: both eras (in-era pre-133 / FAS 133 counts named in the
source; the artefact's era marginals also carry other-era buckets). No NU
form is carried in boolean/NEAR/phrase expression form in the pricing
files — each expression field is marked accordingly.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| NU-1 express non-use | cross-class | both eras | carried as prose only — see source | kept | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-2 none-outstanding at anchor | cross-class | both eras | carried as prose only — see source | carried only in combination (the S-features carry the INACTIVE/EXITED separation) | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-3 NPNS election (true) | cross-class (priced rows cp as carried) | both eras | carried as prose only — see source | kept, thin | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-4 POT potential-only compound | cross-class | both eras | carried as prose only — see source | kept in-era | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-5 programme/permission/practice (R-B5/R-B8) | cross-class | both eras | carried as prose only — see source | carried with priced error | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-6 strategic alternative | cross-class | both eras | carried as prose only — see source | kept, thin | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |
| NU-0 looked-and-absent (no explicit form) | cross-class | both eras | carried as prose only — see source | not a shape (the absence bulk, as carried) | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape3_nu_forms`) |

### Shape 3/4 compound side — S-features (7 leaves)

Basis as carried: `pricing/nonuse-pass3-data.json` (13 EXITED heads, 58
NU-2 INACTIVE heads). Class scope as carried: cross-class (the keyed
cik/fy/class lists span classes). Era scope as carried: both eras
(era-stratified pre133 / fas133 in the source, with other-era keys also
carried). The S-features are joint features beside NU-2, never separators
alone (as carried for S1/S2); S3 is shape 4's surviving form, carried as
the S3 compound only. No S-feature is carried in boolean/NEAR/phrase
expression form in the pricing files, except S2's closure-verb list, which
its identifier carries verbatim.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| S1 in-year transaction statement | cross-class | both eras | carried as prose only — see source | joint feature beside NU-2, never a separator alone | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape34_s_features`) |
| S2 closure event (settled/terminated/matured/expired/cancelled/discontinued) | cross-class | both eras | carried as prose only — see source (closure-verb list carried verbatim in the identifier) | joint feature beside NU-2, never a separator alone | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape34_s_features`) |
| S3 comparative disappearance (prior amount vs current none/zero) | cross-class | both eras | carried as prose only — see source | shape 4's surviving form — carried as the S3 compound only; the cleanest separator as carried | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape34_s_features`) |
| S4 prior-book / past-tense programme reference | cross-class | both eras (priced key pre-133 only, as carried) | carried as prose only — see source | carried (compound side of shapes 3/4) | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape34_s_features`) |
| S5 explicit no-in-year-use statement | cross-class | both eras | carried as prose only — see source | carried — supports INACTIVE only beside S1/S2 absence | lane07-prose-pass1.md; lane07-prose-pass1-data.json (`shape34_s_features`) |
| S1\|S2 | cross-class | both eras | carried as prose only — see source | combination key carried in the data file; zero keys on both sides as carried | lane07-prose-pass1-data.json (`shape34_s_features`) |
| S1&S2 | cross-class | both eras | carried as prose only — see source | combination key carried in the data file; zero keys on both sides as carried | lane07-prose-pass1-data.json (`shape34_s_features`) |

## Family 4 — Dated-position / future-maturity templates (9 leaves)

Source: `pricing/lane07-prose-pass1-templates-data.json` (identifiers and
prices as carried there), with `pricing/lane07-prose-pass1.md`, shapes 1–2.
These templates are shapes 1–2's leaves: shape 1 = dated position sentences
(templates NVY/NVNY, ACT_NV_YEAR, ACT_FV_YEAR), shape 2 = future-maturity
sentences (MAT_FUT_NV, MAT_FUT_FV); DATED, MATURITY and ALL are the union
forms as carried in the data file. The lane file names the template
families FVY/NVY/AS_YEAR (dated position) and MAT_FUT (future maturity)
from `prefilter_evidence.py`; the templates' definitions are acct-cik's
sentence checkers, carried in the pricing files as identifiers and prose
only — no boolean/NEAR/phrase expression form is carried for any of them.
Class scope as carried: cross-class (priced per era × class in the data
file's `by_era_class`). Era scope as carried: both eras (pre133 / fas133).
Disposition as carried: shapes 1–2 CLOSED on run 1's price as the price of
record (the templates3v targeted variant reproduced run 1's instrument
exactly, 480/480); the DATED union is a recall instrument, not a spotter
(R 1.000 both eras at P .314/.205, run 1 basis "96-body"). NVNY carries
zero firings in fas133 on run 1's basis, as carried. The data file's second
basis ("130-body-rederived", run 2) is a divergent instrument's reading,
unused for the close, as carried.

| identifier | class | era scope | exact expression (verbatim) | staging classification (as carried) | source |
|---|---|---|---|---|---|
| NVY | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); dated-position template (shape 1) | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| NVNY | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); dated-position template (shape 1); zero firings in fas133 as carried | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| ACT_NV_YEAR | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); dated-position template (shape 1) | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| ACT_FV_YEAR | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); dated-position template (shape 1); run 1's pre-133 precision leg as carried | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| MAT_FUT_NV | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); future-maturity template (shape 2) | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| MAT_FUT_FV | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); future-maturity template (shape 2) | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| DATED | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); union form as carried — a recall instrument, not a spotter | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| MATURITY | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); union form as carried | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |
| ALL | cross-class | both eras (pre133 / fas133) | carried as prose only — see source | closed on run 1's price (price of record); union form as carried | lane07-prose-pass1-templates-data.json; lane07-prose-pass1.md (shapes 1–2) |

## Family 5 — Tier-1 fallback (0 leaves)

Sources: `pricing/lane07-tier1-fallback.md` and
`pricing/lane07-tier1-fallback-data.json`. **This source carries no
expression-form leaves.** The data file carries 475 per-filing records
(cik, fiscal_year, class, era, gold state, tier1, table_any, prose), a
tally keyed era|class|form, and the population line — records, not leaf
expressions; the tier-1 form itself is the table ∪ prose union boolean as
described in prose in the fallback record ("Tier-1 (table ∪ prose
union)"), with no leaf identifier or cascade expression carried. The
pass's priced dispositions are era × class fallback decisions (pre2001 fx
ships tier 1; fas133 ir ships tier 1; all other cells ship nothing on this
price), recorded in the source — they are not leaves and none are entered
here.
