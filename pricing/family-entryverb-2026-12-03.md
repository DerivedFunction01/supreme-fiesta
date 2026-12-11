# Family 1 — entry-verb construction (phrase decomposition, lane 11)

Owner method, first application: leaf manufacturing by phrase
decomposition. Seeds are gold-attested high-precision sentences
from the register's ACTIVE specimens (evidence text — blind-read
filing text as quoted by adjudicators; no invented strings).
Basis: register-evidence over chain heads (23,225 at probe;
probe pricing/family_entryverb_probe.py, data
pricing/family-entryverb-data.json). The evidence basis's named
limits apply (adjudicator paraphrase; NEAR understated; fences
price on bodies, not summaries — see (d)).

## Seeds (ACTIVE specimens of record)

The owner's worked example ("We entered into an interest rate
put option") is the method's illustration; the register's own
attested seeds for this family are the interest-rate entry
sentences, e.g.:

- 1039399 FY2021 ir — "entered into an interest rate swap
  agreement with Union Bank to hedge the interest payments on…"
- 277925 FY1999 ir — "entered into an interest rate swap
  agreement with Wells Fargo Bank (dated March 9, 1999…"
- 1069258 FY2023 ir — "entered into an interest rate swap
  contract with an initial notional amount of $195…"
- 1070985 FY2003 ir — "entered into an interest rate cap
  agreement"
- 72909 FY1996 ir — "entered into an interest rate swap
  agreement extending through March 1, 1998 for $20 million…"
- 29646 FY1997 ir — "entered into an interest rate swap
  transaction to convert such floating rate notes into fixed…"
- 835324 FY2009 ir — "enters into an interest rate swap
  agreement with a correspondent bank whereby the Company pay…"

(The put-option shape itself fires once on this basis, in an
INACTIVE eq row — 1400810 FY2012, quoted as a non-grounding
surface; the slot carries put/call options as variants, priced
with the family, not as a seed.)

## Decomposition and prices (INACTIVE / ACTIVE_YE / EXITED_YE rows)

**(a) Anchor construction, exact text.** The anchor alone is
context, not signal — and its tense split is itself priced:
- entered into (past, realized): 420 / 473 / 79
- enter into (infinitive): 436 / 67 / 18 — **skews INACTIVE**:
  infinitive entry language is capability/policy prose ("may
  enter into", "does not enter into"); it belongs to the
  potential and non-use chains' surfaces, not the usage anchor.
- entering into: 57 / 32 / 2
- enters into (present, programme): 73 / 251 / 22 — ACTIVE-skewed.
Disposition: the usage anchor is the **past + present forms**;
the infinitive form is fenced out of the usage family (it is
priced separately as a potential-chain surface).

**(b) Pairwise NEAR legs** (the seed's content-token pairs,
width 4): verb NEAR interest 152 / 210 / 23 — ir-concentrated
on both sides (ACTIVE ir 192 of 210; INACTIVE ir 132 of 152):
a class leg, no state separation, exactly the K-hop two-price
shape priced in the v2.7 test. verb NEAR swap 113 / 277 / 22,
broader (cr 30 ACTIVE via credit-default compositions).
Disposition: pairwise legs enter as **class legs** under the
slot, never as state evidence.

**(c) Instrument slot, alternation per class** (verb NEAR(6)
slot): any-class 355 / 547 / 68. Per class, in-class ACTIVE vs
the variant's ACTIVE total: ir slot 336 ACT (ir 209, plus
cross-class 127 — swap/cap forms quoted in other classes'
evidence); fx slot 210 (fx 159 — the cleanest big slot);
cr slot 36 (cr 31 — near-pure, "credit default swap" is
unambiguous); cp slot 118 (cp 45, fx 59 — "forward contract"
is an fx form wearing a cp slot entry; the cp slot must be
split: futures forms to cp, forward forms shared with fx);
eq slot 19 (eq 6 — diffuse: warrants/options are *issued*,
rarely "entered into"; the eq slot is weak by construction
and stays a minor variant). Disposition: slot variants enter
per class with the cp split named; a slot fire is a usage
**candidate** whose class is the slot's, subject to the
chain's L1/L2 legs — the slot does not ground alone
(in-class INACTIVE mass is real: ir slot fires on 118
INACTIVE ir rows, where entry language describes terminated
or other-class positions).

**(d) NOT fences.** On the evidence basis the fences price
~zero (entered-into-force 0/0/0; merger 2/2/6 — EXITED-heavy,
merger-agreement entry clusters where positions exited in an
acquisition; credit-facility 1/1/0; lease/employment 3/0/0) —
adjudicators do not quote fenced prose, so **the fences'
prices are owed on bodies at lane 02's fire**, and they enter
the queue as fence leaves regardless: their absence on this
basis is a basis artefact, not a price. One fence is priced
negatively here and is **rejected as cut**: NOT bare
"agreement" — the bare-agreement leg fires 171 ACTIVE
(ir 116: "entered into an interest rate swap agreement" is
the seed form itself). The fence form is agreement **without
an instrument in the window** (the slot-negative form), which
is how it enters the queue.

**(e) Exact legs (the seed's precision, retained).**
- "entered into an interest rate" exact: 20 / 90 / 11, ir 87
  of 90 ACTIVE.
- verb + a/an + slot-word exact (the seed shape generalized):
  **3 / 73 / 8** — 96% ACTIVE among decided, the family's
  precision leg. This is the form the family carries into the
  cascade as its high-precision variant; recall is bought by
  (b)/(c) above it, per the owner's method.

## Family disposition

The family enters the firing queue at lane 02 as one register
(pricing/family-entryverb-queue.json): exact legs first
(precision), slot variants per class (cp split named),
pairwise legs as class legs, infinitive anchor routed to the
potential surface, fences as slot-negative leaves with body
prices owed. Lane 03's rating matrix and lane 14's pricing
take the family like any other. Chain placement: the family
is a **usage-side L2 realization family** (entry = the
activity anchor of the owner's method note: a good contiguous
phrase locked by a present-usage anchor — here the anchor is
the entry act itself, past/present tense the lock).
