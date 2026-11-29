# CP cascade — first pricing pass (lane 06)

Pass of record: venue run `derivative-cp-pass1-20261128-20261129T015852Z` on
local-main (msi-hx18), caller `derivative-user`, exit 0, all 1,000 fixture
bodies read, 0 decompression failures. Script: `pricing/cp_pass1.py` (the
venue-executed form). An earlier local form of this pass was stopped ~6
minutes in under the venue rule and produced no priced output; it is not
part of this record. Readbacks: runs `...T021035Z` and `...T021216Z`.

Population and references (neither is truth):

- 1,000 10-K fixture bodies (renderer fixture store), read as prose text
  (HTML stripped, tables linearised in reading order).
- Oracle panel cp flag joined CIK × fiscal year (report_date year):
  **196 of 1,000 docs joined; 24 panel cp=1 among them.** Panel precision /
  recall below are on that joined base only.
- Gold register CP rows joined by accession: **37 docs in the store —
  11 ACTIVE_YE positives, 26 INACTIVE.** Register columns below are counts
  over those 37 (fire-on-positive of 11; fire-on-INACTIVE of 26).

Candidate forms derive from the battery's CP generated families
(commodity × instrument-suffix): exact phrases, commodity-specific phrases,
and two-operand NEAR forms with anchor lemmas at pilot-informed widths
(fair value / outstanding were the pilot's closest anchors; designated and
notional priced alongside).

## Per-form pricing

| form | docs fired | panel P | panel R | reg + (of 11) | reg INACT fired | non-use occ |
|---|---|---|---|---|---|---|
| commod* NEAR20 designated | 53 | .889 | .667 | 6 | 0 | 14/2486 |
| commod* NEAR20 notional | 36 | .818 | .375 | 6 | 0 | 6/2433 |
| commod* NEAR20 fair value | 84 | .654 | .708 | 7 | 0 | 23/3988 |
| commod* NEAR20 outstanding | 44 | .667 | .333 | 5 | 2 | 24/2411 |
| derivative NEAR15 commod* | 142 | .524 | .917 | 8 | 2 | 131/6581 |
| commod* NEAR10 contract | 114 | .647 | .917 | 8 | 2 | 43/4885 |
| instr NEAR10 commodityword | 231 | .412 | .875 | 11 | 3 | 64/9486 |
| instr NEAR25 commodityword | 265 | .333 | .875 | 11 | 4 | 71/10450 |
| commodity contracts | 43 | .778 | .583 | 6 | 1 | 4/264 |
| commodity derivatives | 25 | .857 | .250 | 1 | 0 | 4/136 |
| commodity swaps | 14 | .800 | .167 | 2 | 0 | 0/39 |
| commodity swap | 9 | .800 | .167 | 1 | 0 | 1/37 |
| commodity derivative instruments | 18 | .667 | .167 | 1 | 0 | 3/37 |
| derivative commodity instruments | 12 | .750 | .250 | 1 | 1 | **7/21** |
| commodity futures | 101 | .571 | .333 | 3 | 2 | 2/531 |
| commodity price risk | 86 | .462 | .500 | 7 | 0 | 3/188 |
| natural gas swaps | 12 | .500 | .083 | 1 | 0 | 0/42 |
| natural gas futures | 12 | .667 | .083 | 2 | 0 | 0/34 |
| natural gas contracts | 9 | 1.000 | .042 | 0 | 0 | 0/18 |
| crude oil swaps | 2 | 1.000 | .042 | 0 | 0 | 0/4 |
| zero-cost collars | 2 | .000 | .000 | 1 | 0 | 0/5 |
| zero-cost collar | 3 | .000 | .000 | 1 | 1 | 0/13 |
| commodity hedging | 9 | 1.000 | .042 | 0 | 0 | 2/14 |
| commodity options | 4 | — | .000 | 0 | 0 | 0/7 |
| natural gas forward | 5 | .000 | .000 | 0 | 0 | 0/16 |
| crude oil futures | 2 | — | .000 | 0 | 0 | 0/11 |
| commodity notional | 1 | — | .000 | 0 | 0 | 0/1 |
| instr NEAR25 fair value | 353 | .210 | .875 | 10 | 14 | 122/15331 |
| commodityword alone (any) | 943 | .124 | .958 | 11 | 26 | 87/42237 |

"Non-use occ" = audited occurrences whose ±30-word context matches an
explicit non-use pattern ("does not use / enter into", "no … contracts
outstanding", …), over occurrences audited (cap 200/doc).

## Priced errors by mechanism

**Negation-blindness (the Titan mechanism).** No phrase form is
negation-safe. On Titan FY2011 (register INACTIVE; the panel cp=1 came from
inside the explicit non-use sentence) the firing forms are: `commodity
contracts`, `derivative commodity instruments`, `derivative NEAR15
commod*`, `commod* NEAR10 contract`. The designated / notional /
fair-value anchor NEARs stay silent on Titan. Occurrence-level exposure:
`derivative commodity instruments` puts 7 of its 21 occurrences (33%) in
non-use contexts — the worst rate measured; `commodity contracts` 4/264
(1.5%); `derivative NEAR15 commod*` 131/6581 (2.0%). Conclusion: negation
is a separate filter stage (non-use sentence detection), not a phrase
choice; any build from these forms carries that filter as a required
companion, and `derivative commodity instruments` is rejected outright on
its non-use rate.

**De minimis positions (Rayonier).** No exact instrument phrase except
`commodity contracts` fires on Rayonier's 38K-barrel recorded position.
The anchor NEARs catch it: notional, outstanding, fair value (all NEAR20),
plus `commod* NEAR10 contract` and both instr-NEARs. De minimis recall
lives in the anchor NEARs, not in phrases.

**Out-of-vocabulary instrument names (Cummins zero-cost collars).**
`zero-cost collar(s)` is the only instrument phrase family that names the
position; Cummins is also caught by all three priced anchor NEARs and by
`commodity price risk`. But `zero-cost collar` (singular) also fires on
Hasbro FY2019 (register INACTIVE) — the name alone is not CP-specific
(it appears for non-commodity / hypothetical structures), so it is kept
only in combination with a commodity anchor, never standalone.

**Business-description commodity prose (Caterpillar, Sanmina, Hasbro,
Hallador — all register INACTIVE).** The anchor NEARs (designated,
notional, fair value) and every exact phrase stay silent on all four,
except: Hasbro fires `zero-cost collar` (above) and Hallador fires both
instr-NEARs (coal-futures market commentary sits within 10 words of an
instrument token). `commodity futures` is the leakiest phrase here by
signature: 26 of its 101 fired docs have ≤2 derivative/hedging subject
mentions in the whole document (sparse-subject), vs 0–1 for the other
exact phrases — futures commentary is a genre, not a position marker.
`instr NEAR25 fair value` is the worst form overall (panel P .210; fires
on 14 of 26 register INACTIVE): fair value is a generic accounting
anchor and does not discriminate CP.

**Standing programme, none outstanding at year-end (A.O. Smith,
INACTIVE).** Fires `commodity futures`, both instr-NEARs, `derivative
NEAR15 commod*`, `commod* NEAR10 contract`, `commod* NEAR20 outstanding`.
The three position anchors (designated, notional, fair value) stay
silent — consistent with there being no position to anchor to. This is
the priced separation between "programme described" and "position held":
anchor NEARs separate them; recall NEARs and phrases do not.

**Register positives no anchor form catches.** Cheniere (gas swaps
tabled in Item 7A only) is missed by designated / notional / fair-value
NEARs; it is caught by `natural gas swaps`, `natural gas futures`,
`derivative NEAR15 commod*` and `commodity price risk`. Accession
0000060714-05-000014 (ACTIVE_YE) is missed by every form except the two
broad instr-NEARs and `commodityword alone` — its CP disclosure uses
none of the priced anchors or phrases; specimen for pass 2 vocabulary
work. 0000023194-02-000012 is missed by all three anchor NEARs (caught
by instr-NEARs / derivative-NEAR15 / contract NEAR).

## Table-transfer test

Caption-like compounds behave two ways in prose:

- `commodity price risk` fires in **86 docs** of running prose (panel
  P .462, register 7/11 positives, 0 INACTIVE) — it is a risk-prose
  compound (Item 1A / 7A narrative), not table-bound. It carries recall
  but at prose precision; usable only as a supporting form.
- `commodity notional` fires in **1 doc**. The exact caption compound
  essentially never occurs in prose — in linearised tables "notional"
  sits in a header/column cell, separated from the commodity word. But
  its NEAR20 form fires in 36 docs at panel P .818: **table content is
  reachable after linearisation by NEAR, not by the caption phrase.**
  Table-shaped compounds should therefore be transferred as NEAR forms,
  not as phrases.

EFTS expressibility of the NEAR forms: every priced NEAR here is a
two-operand NEAR with a single-token anchor (designated, notional,
outstanding, contract) or a single commodity token — expressible in the
flat EFTS grammar as-is. Two exceptions: (a) `commod* NEAR20 fair value`
has a two-word anchor — whether a quoted phrase can serve as a NEAR
operand is unverified against EFTS and is priced here only locally;
(b) the instr-NEARs have set-valued operands (12 instrument × 32
commodity tokens = 384 token pairs) — expressible only as a large
disjunction of pair queries, i.e. a battery, not a query.

One instrument defect, named: the digit-density table-context proxy
returned ~0 everywhere (e.g. `commodity futures` 8/531 occurrences) —
numerals are not tokens in this tokenisation, so the proxy measured
nothing. The table-transfer verdict above rests on the phrase/NEAR
behaviour and the sparse-subject signature, not on digit density.

## "Other"-class specimens (deposit only — no set built)

Explicitly stated derivative usage outside IR/FX/CP/CR/EQ vocabulary,
found by the specimen scan:

- **Forward freight agreements / freight derivatives** (freight-rate
  risk; dry-bulk shipping): 0000746838-25-000008, 0000950123-09-003185,
  0001083220-19-000007, 0001144204-05-007953, 0001193125-11-050252,
  0001193125-12-304472, 0001213900-22-010057, 0001596961-24-000021,
  0001628280-17-001423, 0001628280-17-001869, 0001628280-23-005236,
  and 0000823277-16-000065 (CHS — a CP user that also runs freight
  derivatives).
- **Weather derivatives**: 0001193125-06-043961.
- **Emission / carbon derivatives**: 0001628280-23-005839.

## Candidate build-ready CP set (pass 1)

Kept, as the phrase layer (all subject to the negation filter, which is
a required companion stage, and to combination pricing before build —
§8: this pass priced forms singly; the union's joint counts are not yet
priced):

1. `commod* NEAR20 designated` — best precision anchor (.889 panel,
   0 register false fires).
2. `commod* NEAR20 notional` — precision anchor (.818, 0 false fires);
   catches de minimis.
3. `commod* NEAR20 fair value` — recall anchor (.708 panel R, 7/11
   register, 0 false fires); EFTS operand question open (above).
4. `derivative NEAR15 commod*` and `commod* NEAR10 contract` — recall
   pair (panel R .917 each; 8/11 register) at prose precision (.52/.65);
   both fire on Titan and A.O. Smith, so they stand behind the negation
   filter and the anchor forms in any cascade order.
5. Exact phrases as high-precision seeds: `commodity contracts`,
   `commodity derivatives`, `commodity swaps` — small counts, panel
   P .78–.86, ≤1 register false fire (Titan, via `commodity contracts`).
6. Commodity-specific phrases: `natural gas swaps`, `natural gas
   futures` — the only forms that catch the table-only Cheniere
   position.
7. `zero-cost collar(s)` — kept only conjoined with a commodity anchor
   (Hasbro false fire standalone).
8. `commodity price risk` — supporting/recall form only (prose
   precision .462).

Rejected, with reason:

- `commodityword alone` — panel P .124; fires on 943/1,000 docs and all
  26 register INACTIVE. A subject gate, never a form.
- `instr NEAR25 fair value` — panel P .210, 14 register false fires;
  fair value does not discriminate class.
- `instr NEAR25 / NEAR10 commodityword` — catch-all recall (11/11
  register positives) but panel P .33/.41 and they fire on the
  business-description and standing-programme traps; usable only as a
  harvest-stage recall net, not as a priced form.
- `derivative commodity instruments` — 33% of occurrences in non-use
  contexts.
- `commod* NEAR20 outstanding` — dominated by designated/notional
  (fires on A.O. Smith's none-outstanding programme; 2 register false
  fires, 24/2411 non-use occurrences).
- `commodity futures` as a standalone form — sparse-subject signature
  (26/101) shows genre commentary, not positions.
- `natural gas forward`, `crude oil futures`, `commodity options`,
  `commodity notional` (phrase) — zero or near-zero yield at any
  precision on both references.

## What this pass could not price

- **Combination pricing of the kept set.** Forms are priced singly;
  union/intersection joint counts (the §8 exhaustion requirement) need
  a second pass over per-doc fire sets. The kept set is therefore a
  candidate, not a build verdict.
- **Panel precision/recall beyond the 196 joined docs** — the fixture
  store's CIK×year coverage of the panel is partial, and panel cp=1
  itself is a ≥3-hit keyword reading, so panel disagreement is priced
  as disagreement, not error.
- **The fair-value NEAR's EFTS expressibility** (phrase operand) —
  unverified against the live grammar.
- **Digit-density table context** — the proxy was void by construction
  (numerals are not tokens); a character-level density measure is pass
  2 work.
- **Pre-2001 and EX-13 documents** — the fixture store is the renderer
  10-K population (primary documents); nothing here prices the
  pre-FAS 133 era or exhibit-routed evidence.
