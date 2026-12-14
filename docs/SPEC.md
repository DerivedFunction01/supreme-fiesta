# SPEC: phrase dispositions, combination pricing, exhaustion claims

This spec states the rules once. CHECKLIST.md carries the entries;
nothing in the checklist restates a rule from here, and nothing here
restates an entry's measured face.

## 1. Disposition vocabulary

Every phrase, term, form, or construction on the checklist carries
exactly one disposition:

- **separates-at-bar**: a measured price at or above the standing
  bar on the frame the price was struck on (the bar is per era: FP
  ≤ TP/9 at TP ≥ ⌈.9 × scored ACTIVE_YE⌉ on the drawn proof face;
  candidate-grade prices carry their own stated cut where one was
  used, named on the entry).
- **separates-below-bar**: a measured price below the bar: the form
  carries real signal and does not earn admission, a lock, or a
  detector role at that price.
- **separates-on-nothing**: measured and separates nothing in the
  role priced: presence, absence, or combination prices at or near
  the base rate, or fires on both sides at the same rate.
- **unpriced**: no price stands on this program's frame. Unpriced
  means no price stands here, not that none was attempted anywhere;
  a form priced only on another program's frame (the fork's
  scorecards, a delta's own basis) is unpriced here until it prices
  here.

A disposition is read with its role: the same form can separate as a
fence and separate-on-nothing as a positive; the checklist entry
states the role priced. A disposition struck on one basis (drawn
face, full frame, register bodies, span panel) does not transfer to
another basis without a price on that basis.

## 2. Combination-pricing doctrine

- A form's price is the price of the form as it would fire: a
  candidate composed of legs prices as the composition, and a leg's
  standalone price never stands in for the composition's.
- Fences price in both signs. A fenced form's unfiltered face is
  named on its entry as a false-positive cause where it is one; a
  fence that has only been priced in one sign is unpriced as a
  fenced form.
- Absence claims price net of contamination in every class the
  absence would decide, including EXITED_YE contamination against
  ACTIVE_YE claims; no carve-outs.
- Conjunction is not assumed to earn: a conjunction of priced forms
  is itself unpriced until priced. Combination over existing
  features is a measurement, not a rescue: the checklist's priced
  conjunction faces (§1.5, §1.17) are the standing evidence.
- Prices strike on the drawn proof face (a fixed 2,000 documents,
  stratified by class × era, independent of corpus size) or on a
  named register/body basis stated on the entry. A price's basis is
  part of the price.

## 3. Exhaustion-claim standard

An exhaustion claim: that a surface, family, or feature space is
worked out: stands only if it prices combinations over the
checklist's entries for that surface, or names the entries it does
not price and carries them as open. A claim over features alone does
not reach phrase content (checklist §2.13 is the precedent: feature
algebra over the then-current leaves was priced and closed in its
exact scope, and new content, not combination, was what the surface
needed). An exhaustion claim that does not meet this standard does
not stand, whatever instrument produced it.

## 4. Hard shapes (ruled out by steering, not by measurement)

These shapes are hard by rule. They are not checklist combinations
and are not priced as candidates in any sign; a future candidate in
one of these shapes enters only through the conformance audit's
filter, priced fresh (audit record: the steering-conformance
audit, held in the program's research area).

- **S1/S2: quantity-operand NEAR without an anchor, and the
  notional ENear family as a system.** A NEAR leg pairing a quantity
  operand (amt.*) with a bare token, carrying the form's claim, is
  the ruled shape (specimens: swaption NEAR(20) notional; rate lock
  NEAR(20) commitment; currency NEAR(20) notional). A quantity leg
  subordinate to an anchored head chain, or inside an amount phrase
  (width 1), is not the ruled shape. One credited-stack form carries
  the defect on its face: D1-F12 (checklist §1.9) may not fire or
  price as a clean leaf, only ever as a fenced form.
- **S3: scale operands** (million/billion as NEAR operands): the
  same class as S1.
- **S5: decision-layer vetoes**: a global sent_neg apparatus and
  lone-ACTIVE suppression are rejected devices. Negation on this
  program lives in derived nonuse forms and priced fences, never as
  a per-rule attachment.
- **The mh=1/nq=0 single-hit broad rule form** (min_hits=1 with zero
  negative exclusions) is a named rejection on the register.
- **Loose forms carry their justification or stand as fences.** A
  loose (unanchored or wide) form stands as a positive only with a
  priced justification on this program's frame; otherwise it is a
  fence candidate, priced in both signs (S4).
- Year binding is reference-year-relative (window [reference year
  − 15, reference year + 20]); fixed calendar locks and {fy}
  co-occurrence legs are not admissible axes. Era branches and as-of
  chains carry year binding.

## 5. Mechanism traps of the EFTS surface

Measured properties of the search surface; a count taken against
one of these is unmeasured, not zero (checklist §3 carries the
faces):

- A quoted phrase as an operand inside NEAR returns zero, always.
  Quoted phrases stand alone or as AND legs only.
- A parenthesized NEAR group is an empty term; a parenthesized
  (A OR B) group inside NEAR counts only at disjunct count ≤ 2.
- Bare NEAR with no width is a literal-word AND trap.
- Apostrophes (both glyph forms) and non-ASCII letters break phrase
  matches; hyphens and slashes separate tokens; digit commas and
  decimals are token-internal.
- EX-13 is a document type (file_type), not a form: a forms=EX-13
  query is a null by construction.
- Chained NEARs compose independently on EFTS; a shared-occurrence
  mirror of a chained form overstates its precision.

## 6. The join with the carry-over census

The census inventories features (what can be expressed); the
checklist inventories phrase dispositions (what has been measured).
A phrase whose disposition is separates-on-nothing or
separates-below-bar at every priced combination is the checklist's
contribution to an exhaustion account; a feature with no phrase on
the checklist is unpriced surface, not exhausted surface. The two
are read together, and neither stands in for the other.

## 7. Reconciliation method

This set was built by reading every markdown document on the repo's
finalized and master lines entire, and dispositioning every open
question, owed item, or unresolved flag standing in them:

- **answered**: a later verdict in the read set answers it; the
  answering verdict is the record, and the item does not ride into
  the checklist as live.
- **closed**: events overtook it (a landing, a cure, a superseding
  record); the closing record is named in §9 of the checklist.
- **live**: genuinely still open; carried into CHECKLIST.md §8 as a
  live entry, with what it waits on.

Nothing stale rides in as if live, and nothing genuinely open is
silently dropped. A source document whose standing claims a later
record contradicts is superseded by this set as a finding surface,
with the supersession named in §9; the source's own prices and
verdicts stand as recorded in it.
- **Query procedure is checklist-bound** (2026-12-14). Testing a new query, modifying one before writing it off, and retrospective inspection follow the binding procedures at CHECKLIST §11 (testing T1–T6, the modification ladder M1–M6, retrospective R1–R7), with the register of record at ir99-research/query-procedure-rules-register-20261214.md. A price struck outside §11's testing gate, a write-off taken before the M2 ladder is priced through, or an exhaustion claim made without R3's never-tried inventory does not stand.
