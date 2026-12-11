# Lane 12 — NEAR tranche 1: generation record (from body-firing results)

Generated under the standing fill (owner via coordinator, 2026-11-30)
from lane 12's own body-firing measurements (pricing/bodyfiring-
account.md, run derivative-bodyfiring-lane12-20261130T075924Z). Every
leaf is NEAR over bare tokens only — no quoted operands, no
parenthesized groups (the mechanism of harvest/NEAR-COUNTS-REPORT.md:
quoted-operand NEAR counts zero by construction, so those forms are
unmeasured, not zero; this tranche carries none). Widths: NEAR20 is
the priced width for notional/fair-value anchors pre-133, NEAR8 where
the CP accounts priced it; a width not yet priced for a form is
undesignated and both widths are counted, per the standing derivation.
Counts requested in lane 02's standing form (leaf × form × year);
survivors stage at lane 13 on the counts' return. Yield is reported
per tranche at this seat.

## Source A — the VaR combination's legs (account finding 2)

The kept spotting form is a sentence-level conjunction (VaR statement
∧ anchor-dated ∧ book reference); its NEAR translations over bare
tokens have never been counted.

| leaf | width basis |
|---|---|
| value NEAR2 risk | tight pair (the phrase's own tokens) |
| value NEAR5 risk | tight pair, wider |
| var NEAR8 notional | undesignated — both widths |
| var NEAR20 notional | undesignated — both widths |
| value NEAR20 notional | NEAR20 anchor width |
| risk NEAR8 notional | undesignated — both widths |
| risk NEAR20 notional | undesignated — both widths |
| risk NEAR8 portfolio | undesignated — both widths |
| risk NEAR20 portfolio | undesignated — both widths |
| risk NEAR20 positions | NEAR20 anchor width |
| risk NEAR20 december | anchor leg (year-end month token), NEAR20 |

## Source B — the CREDITDQ object split (account findings 3–4)

The composed reason's surface is counterparty apparatus ∧ quant; the
apparatus pairs below are its token-level decomposition. The context
mass is priced (fires on 81–100% of bodies); what the counts measure
is whether the pairs recover a discriminating sub-mass on the
population side.

| leaf | width basis |
|---|---|
| collateral NEAR8 posted | NEAR8 |
| collateral NEAR20 posted | undesignated — both widths |
| collateral NEAR8 pledged | NEAR8 |
| collateral NEAR8 received | NEAR8 |
| margin NEAR8 posted | NEAR8 |
| margin NEAR8 collateral | NEAR8 |
| netting NEAR8 agreement | NEAR8 |
| master NEAR8 netting | NEAR8 |
| isda NEAR8 master | NEAR8 |
| credit NEAR8 support | NEAR8 (credit support annex pair) |
| collateral NEAR20 notional | quant leg, NEAR20 anchor width |
| downgrade NEAR8 collateral | contingent apparatus, NEAR8 |
| downgrade NEAR8 trigger | contingent apparatus, NEAR8 |
| ratings NEAR8 trigger | contingent apparatus, NEAR8 |

## Source C — the hypo apparatus's context mass (account finding 1)

The tiers price at zero as discriminators over bodies; their phrase
forms exist in the battery's world as phrases. These NEAR
translations test whether the bare-token forms recover the same mass
or scatter it — the uncounted side of a priced elimination.

| leaf | width basis |
|---|---|
| hypothetical NEAR5 derivatives | tier-1 pair, tight |
| hypothetical NEAR5 positions | tier-1 pair, tight |
| hypothetical NEAR5 increase | tier-2 pair, tight |
| hypothetical NEAR5 decrease | tier-2 pair, tight |
| sensitivity NEAR5 analysis | tier-2 pair, tight |
| stress NEAR5 testing | tier-2 pair, tight |
| simulation NEAR8 model | tier-2 pair |
| statistical NEAR5 measure | tier-2 pair, tight |
| basis NEAR5 points | tier-2 basis-point pair, tight |

Tranche size: 34 leaves. Disposition on counts: a leaf counting zero
in valid form is a true zero and closes its pair; a leaf counting
mass stages at lane 13 as a survivor for specimen pricing against the
body-firing prices above (the combination legs price jointly, never
singly, per the combination-pricing rule).

## Anchor audit (owner rule, SPEC §7, retroactive — audited 2026-11-30)

Rule: an EFTS search term must anchor to a derivative or hedging
term (instrument noun, class/underlying term, "derivative(s)",
hedging form, "notional"); a query with no anchored term is a
generic search and measures nothing about usage or non-usage.
Audited leaf by leaf against that list:

- **Standing (7):** every leaf carrying "notional" or "derivatives"
  — var NEAR8/20 notional, value NEAR20 notional, risk NEAR8/20
  notional, collateral NEAR20 notional, hypothetical NEAR5
  derivatives. The already-counted collision leaf (risk NEAR20
  notional, counted under lane 04's ir.cand_risk_notional_w20) is in
  this set; its count stands.
- **Unmarked (27):** the remaining leaves carry no anchored term —
  the VaR phrase/portfolio/positions/december legs (value/risk,
  risk/portfolio, risk/positions, risk/december), the CREDITDQ
  apparatus pairs entire (collateral/margin/netting/ISDA/downgrade/
  ratings pairs — counterparty-apparatus vocabulary, not derivative
  terms; the credit NEAR8 support pair is unmarked in substance, its
  "credit" token functioning as credit-support-annex vocabulary,
  not as the cr underlying), and the hypo-mass pairs without
  "derivatives" (positions/increase/decrease, sensitivity/analysis,
  stress/testing, simulation/model, statistical/measure,
  basis/points). Their standing as candidates is struck; no counts
  had returned on any of them (the fire had not started), so no
  measurement is voided — the candidacy is what is unmarked.

Re-issued in anchored form at pricing/near-tranche1r-lane12.json
(27 leaves, source lane12-bodyfiring-t1r): each successor pairs its
struck leaf's apparatus token with a "derivatives" or "notional"
anchor at the struck leaf's width, measuring apparatus-in-
derivative-context — the rule-compliant quantity nearest the
original intent. The queued fire's leaf set is therefore 33 as
before: the 6 standing originals not already counted, plus the 27
successors. Lane 02 was notified to amend job
derivative-efts-counts-l12t1 to that set before firing.

Amendment applied (owner, 2026-11-30): the anchor set widens to
include a risk class phrase ("equity risk", "commodity prices",
and kin across the five classes). The 27 unmarked leaves were
re-tested under the widened set: none is reinstated — no struck
pair's two tokens constitute a risk class phrase (the nearest,
credit NEAR8 support, is the credit-support annex, not "credit
risk"). The unmarked set and the tranche-1r re-issue stand
unchanged; the widened set governs tranche 2 generation.

## Staging classification (owner rule, SPEC §7: cascade leaves anchor for usage and activity)

A cascade leaf returns the filer's own position/activity
population; a mention-finding query is a context/population leaf,
never a cascade leaf, whatever term it carries. Applied to this
tranche's full leaf set (standing originals + tranche-1r
successors) ahead of the counts, so staging inherits it:

- **CREDITDQ group (14, incl. collateral NEAR20 notional):**
  context leaves by construction — they measure the
  creditdq.context apparatus in derivative context and feed the
  context feature; never cr cascade leaves, at any count.
- **Hypo-mass group (9):** phrase-existence leaves measuring 7A
  apparatus mass; context/population only.
- **VaR group (11):** population legs of the priced spotting
  combination. The combination itself (VaR statement ∧
  anchor-dated ∧ book reference, priced jointly on bodies) is the
  usage-anchored unit; no single leg stages as a cascade leaf.

Net: no leaf in this tranche stages singly as a cascade
candidate; survivors stage at lane 13 as context/population
leaves (and the VaR legs as legs of the combination), whatever
their counts. Every leaf record in both JSON files carries its
literal EFTS query expression in its `query` field, per the
companion rule.

## Phrase-form test (owner rule, SPEC §7: phrase form first; NEAR is the list fallback)

Applied to every live leaf (7 standing originals + 27 tranche-1r
successors): a NEAR leaf whose construction is contiguous in its
specimens re-expresses as an exact phrase leaf; NEAR is spent
only on interrupted constructions, its width pricing the
interruption. Result: **no live leaf re-expresses.** Every leaf
in the fire set measures an interrupted construction — VaR
statement fields separated by methodology text, apparatus tokens
separated from their derivative anchors by sentence and list
material (the instrument-list case the rule names), 7A table
apparatus separated from "derivatives" by the table's own text.
None encodes a zero-distance frame+instrument phrase; the
successors were generated as anchor-pair re-forms, not as
translations of a contiguous specimen phrase, and their widths
(incl. NEAR2 on the VaR tight pair) price tight interruptions.
The fire set at lane 02 is unchanged. Forward application:
tranche 2 expresses any contiguous construction as a phrase leaf
first, NEAR reserved for its interrupted variants.

## Present-usage lock (owner rule, SPEC §7)

The high-precision phrase form is the contiguous phrase composed
with a present-usage lock — the filing's own year in the
assertion's date position, or a present-usage word (now,
currently, presently, and kin) — separating the present position
assertion from undated mention prose. A phrase candidate without
its lock is a population leaf, not the locked form. No phrase
candidates are staged at this seat (the live set is NEAR entire),
so nothing retrofits; tranche 2 phrase candidates are generated
with the lock slot carried in the leaf record, the lock's EFTS
realization as lane 02 settles it, and an unlocked candidate
stages as population under the classification above.
