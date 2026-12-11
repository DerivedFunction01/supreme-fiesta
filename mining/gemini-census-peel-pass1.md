# Gemini explorations A — defs census + verb-peel, pass 1

Run `derivative-mining-gemx-a-20261201T030459Z` on
local-main. Data: `mining/defs-census.json`,
`mining/verb-peel.json`, `mining/verb-peel-candidates
.json`. Instruments: `mining/defs_census.py`,
`mining/verb_peel.py`. Candidates route to lane 13 for
pricing; nothing is adopted from mining alone.

## Item 4 — the defs census

The battery's literal inventory is 260 token forms
(quoted phrases and NEAR operands of the 433 counted
leaves). Against it, the twelve unlisted modules'
extracted literal forms are mostly NOT battery forms —
but the missing mass is single-token vocabulary, not
phrases: a missing single token means the token never
appears as a battery operand, which is a vocabulary
note, not a phrase gap. The phrase-level yield
(multi-token missing forms) concentrates in five
modules:

| module | forms | missing | multi-token missing | specimens the battery lacks |
|---|---:|---:|---:|---|
| old/derivative_regex.py | 933 | 871 | 138 | credit swaps; weighted-average exercise price; the legacy pre-133 inventory entire |
| gen_regex.py | 74 | 57 | 37 | fair value hedge; derivative asset; derivative liability; embedded derivative; stock options and warrants |
| misc_regex.py | 43 | 39 | 28 | volatility index; economic hedge; longevity risk; inflation option; volatility option; property option |
| trading_regex.py | 27 | 26 | 15 | asian option; barrier option; binary option; naked option; call spread; market making |
| refer.py | 45 | 40 | 8 | for a complete discussion of; for further details (reference structure, consistent with G7's structure pricing) |

The remaining census modules carry no phrase-level
gap: contract.py (41 missing, 0 multi-token),
derivative_lib.py (14, 0), derivatives_core.py (74, 4 —
its multi-token forms are test-harness strings),
regul.py (28, 2), table_definitions.py (7, 1 — its
content is table-structure tokens, which the table-
token leg prices separately), regex_lib.py (0),
old/derivatives_core_old.py (46, 4, the same harness
strings). The checklist modules show the same shape
(verb_regex 92 missing, prefiltered_lib 193,
exclusion_regex 145) — the battery is a counted EFTS
leaf set, not the apparatus, so module vocabulary
outside leaf form is expected, not a defect.

Bounds named: extraction is literal-only (AST string
constants, alternations split); forms built by
concatenation or computation in the modules are
outside the census, and single-character fragments
ride the raw counts (the multi-token column is the
phrase-level reading). Class tags in the data are by
instrument-token overlap with the class anchor sets;
untagged forms are general vocabulary.

## Item 1 — verb-peel

Stock: 403 credited phrases across the five classes
(sliding-window candidates, long-phrase emissions, the
package's ir ladders); 1,246 rungs priced per era ×
class over the fixture gold panel (both stores).

**The package's specimen does not reproduce on this
panel.** "entered into interest rate" (peeled from
"company has entered into interest rate swap") prices
TP 3/5/2/3/2 and FP 0/1/1/1/2 across the five eras —
pooled 15 TP / 5 FP, precision .75 — against the
package's 57 TP / 2 FP (.966) on its seen-pass1 packet
population. The bases differ (packet population vs the
fixture gold panel) and the number does not transfer;
on this panel the unpeeled "entered into interest
rate swap" prices cleaner (FP 0 in pre2001, fas133
and fas161). Peeling down is not free here: in asu
the full phrase itself takes FP 2 at TP 0.

**The negated-prefix audit is not vacuous**: 1,375
priced rung-era rows carry at least one firing under
a negation prefix (no / not / never / none / neither /
nor / without / nt within three tokens before the
match), and 25 of the 352 staged candidates carry
negated firings — each candidate's count rides its
record, so a rung that starts matching under negation
is visible at pricing, not hidden.

**Candidate character, stated plainly**: 352 rungs
pass the staging cut (shorter than their parent,
precision ≥ .80 on an era basis, TP ≥ 3). Many are
list-interior fragments ("and currency swaps and",
TP 8 / FP 0 pre2001 ir) — their precision on this
panel is real and their form is not a usage
construction; they stage with the parent named, as
recall-side candidates for lane 13's pricing under
the bare-instrument rule, not as constructions. The
peel operation's yield is the ladder tables
themselves: for each credited phrase, the rung where
precision breaks is now a measured fact per era.
