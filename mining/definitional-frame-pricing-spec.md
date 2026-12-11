# Definitional frame — pricing spec (lane 03, 2026-12-02)

Commission: price defs/refer.py's DEFINITION_INDICATORS as an
EFTS-expressible signal, two forms. This seat states the leaf
forms (counted by lane 02) and the specimen test (priced on
lane 13's gold). Nothing is priced in this spec.

## Reconciliation

- **Checklist item 6:** every form below is bounded by a class
  term or a named instrument; no indicator stands alone.
- **Checklist item 1's family:** the definitional frame is a
  manner/context signal, never usage evidence — a filing that
  defines an instrument has said what the word means, not that
  it holds the position. Form (2) prices exactly that
  distinction. No novelty is claimed over the priced
  boilerplate families: the boil families already carry a thin
  "shall mean" pattern post-harvest; what is new here is only
  the frame's EFTS counting form and its gold-priced
  conjunction.
- **Source of record:** acct-cik-scout2/main/database_filter/
  defs/refer.py, build_definition_regex (DEFINITION_INDICATORS).

## The detector, as acct-cik runs it

A definitional sentence = a typed subject joined to a
definition verb, in two safety grades:

- **Legal grade** (verb safe on its own): "shall mean /
  shall refer / shall represent"; "(is/are) considered as";
  copula + definition-noun constructions ("is defined as",
  "are the definition of").
- **Common grade** (verbs means / refers to / represents,
  safe only with a typed subject): quoted subjects
  ("… " refers to); "the term/caption/account …" subjects;
  instrument subjects (the class instrument names);
  corporate definers ("The Company defines … as");
  SAFE_ACCT subjects (notional value, fair value, market
  value, hedge effectiveness, credit risk, contractual
  interest) with a common verb or "is the"; and the strict
  copula anchor — instrument subject + is/are + the/a +
  a generic object noun (agreement, contract, exchange,
  obligation, instrument, transaction, commitment,
  arrangement): "A swap is a contract that …".

Negative controls in its own tests: bare "means" with a
generic subject fails ("This means that we lost money");
"represents" with an untyped subject fails; "Management
considers the swap to be effective" fails (no definition
shape).

## What does not translate

EFTS has no subject typing, no quoted-subject pattern, and
quoted phrases inside NEAR return empty (proven in the
commodity attestation cure leg). The detector's safety
logic — which subjects license the common verbs — is
therefore not EFTS-expressible. What translates is the
frame's proximity core: a class/instrument term standing
next to a definition indicator. Form (1) prices that
population; the discrimination the safety logic carries is
priced instead on gold by form (2), where the prose-side
detector itself runs on held text.

## Form (1) — bounded population/context leaves (lane 02 counts)

Per class (ir, fx, cp, cr, eq), per era band (pre-2001,
fas133 2001–2008, fas161 2009–2010, offsetting 2011–2018,
asu 2019+ — by filing date, lane 02's counting form):

- **Leaf shape:** `<class term> NEAR(6) <indicator token>`,
  counted on EFTS over 10-K/10-Q, hits + distinct-CIK counts
  where the machinery carries them. Width 6 prices the
  detector's subject→verb gap (0–2 tokens) plus the
  instrument's own multiword span, with slack; width is a
  stated parameter, not a tuned one.
- **Class terms:** the class battery's anchor set (the
  slidex anchor sets, long_phrase_miner.class_anchor_tokens),
  counted per term and rolled up per class; plus the generic
  bound `derivative NEAR(6) <indicator>` as the cross-class
  population row.
- **Indicator tokens, two grades mirroring the detector:**
  legal grade — `defined`, `definition` (the copula
  constructions' countable core); common grade — `means`,
  `represents`, `refers`. "shall mean" is not separately
  countable (phrase-in-NEAR); its mass rides the `means`
  row, stated as such.
- **Reading:** population/context only. The deliverable is
  the per-class, per-era table of how much definitional
  instrument prose the filing population carries at all —
  the denominator form (2)'s signal is read against.

## Form (2) — the definition-only conjunction (lane 13 prices on gold)

**Signal:** a specimen (CIK × fiscal year × class) whose
instrument evidence stands ONLY in definitional frames —
the filing defines the instrument and never positions it —
read as a negative/context signal against usage.

**Specimen test, stated exactly:**

1. Population: gold specimens in lane 13's register for the
   class, bodies held (fixture stores / held specimens).
2. For each specimen, take every sentence containing a
   class instrument term (the battery anchor set, prose
   form). A specimen with no such sentence is out of scope
   (no instrument appearance to classify).
3. Classify each instrument sentence with the prose-side
   detector itself — acct-cik's DEFINITION_INDICATORS,
   unmodified. (The detector runs on held text here; this
   form is a gold price, not an EFTS count.)
4. A specimen is **definition-only** iff it has ≥1
   instrument sentence and every instrument sentence is
   definitional under the detector.
5. Price, per class, era-split where cells allow (thin
   cells named, not pooled silently): among definition-only
   specimens, the gold-state distribution; the signal's
   price is its precision against ACTIVE_YE (definition-only
   specimens that are nonetheless ACTIVE_YE are its false
   negatives, named with specimens). Control: the ACTIVE_YE
   rate among specimens with ≥1 non-definitional instrument
   sentence, so the conjunction's discrimination is stated
   against its base rate.
6. The signal earns only as a conjunction: definitional
   framing alone (form 1's population) prices nothing
   against usage; the claim is solely about specimens where
   the frame is the instrument's sole appearance.

**Known boundary, stated in advance:** a user filing can
carry a glossary or policy definition beside its position
prose — those specimens fail step 4 (a non-definitional
instrument sentence exists) and sit in the control, which is
where the price will show whether the conjunction's
strictness is what earns.

## Addendum — filing-level flag emit (lane 14 join)

The step-3 classification emits, as a by-product of the
same run, a join file for lane 14's instrument-menu
(boilerplate-gradient stratum, defined by definitional-frame
presence — this pricing is its frame source; one detector,
no second build). Shape: one row per (accession, class)
classified, as JSONL or CSV, fields:

- `accession`, `risk_class`
- `n_instrument_sentences` — sentences carrying a class
  instrument term (step 2)
- `n_definitional_sentences` — of those, definitional under
  the detector (step 3)
- `definitional_share` — n_definitional / n_instrument
  (null where n_instrument = 0; such specimens are out of
  the test's scope but may stand in the emit for coverage,
  flagged by the null)
- `definition_only` — boolean, step 4's verdict

Lane 14 joins on (accession, class). If the stratum needs
flags over bodies beyond the gold population (all
fixture-held bodies), that is a separate detector run over
the stores at lane 03 under commission — the emit shape is
the same.

**Span-level emit (lane 14's designed form, added at their
coordination):** the detector's unit is the sentence, so the
classification also emits one row per instrument sentence:
`accession`, `risk_class`, `sent_start`, `sent_end`
(character offsets into the fixture-store `body_text` for
the accession), `is_definitional`, `instrument_term`
(the anchor term matched). Lane 14's stratum — frame
PRESENT when a definitional sentence's span intersects a
menu window where the clique's pairs fire — intersects
these spans with its window spans. Two coordination facts:
(1) offsets are into the store body_text; if lane 14's
window spans are computed over a different text basis, the
basis is aligned before the run, not after. (2) A
definitional hit is an instrument-anchored definitional
sentence; the frame measures the prose manner in the
window, not the pair's own term, which matches the
stratum's boilerplate-gradient intent.

**Detector identity, for citation:** acct-cik
`database_filter/defs/refer.py`, `build_definition_regex`,
compiled as `DEFINITION_INDICATORS`, run unmodified in
form (2); form (1) counts its EFTS projection, the tokens
{defined, definition, means, represents, refers} at
NEAR(6) from a class term.
