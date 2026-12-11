# Step 4 — hit-cache query compiler: equivalence-gate specimen set

Lane 14 (gate designer, with lane 02 holding the live-fired side).
Compiler as landed: finalized `1ea44a14d` — `families/hitcache.py` (511
lines), store `stores/hitcache.py`, ingest `families/harvest.py`. Plan:
`.plans/2026-12-04-hit-cache-query-compiler.md`, step 4. Every behaviour
below was read in the landed code and, where marked ◆, executed against
it at this seat (in-memory cache, synthetic leaves) on 2026-12-04.

## Findings first

- **28 specimens** cover every required cell: AND/OR/NOT/NEAR ×
  {efts, regex}, the three refusal forms, cache-miss in three forms,
  the three filter kinds, and key-set projection. Census by class in
  the table below; the machine form is the companion JSON.
- **The four coordinator-named behaviours stand as landed**, with the
  code's own citations: ProvenanceError (`families/hitcache.py:57`,
  raised :426), AmbiguityError (:61, raised :415), NearRefusedError
  (:65, raised :437), named cache-miss (EvalResult documents=None,
  missing computed :442–446, returned :448–449).
- **One divergence from the coordinator's forms (D1) — CURED, and
  EQ-23b re-pinned on the cured form:** as landed, the named-miss form
  held on the non-MIX path only. Under MIX, a leaf registered under
  *no* source never entered the resolver's map (:412–420 adds it only
  `if sources:`), and the miss computation indexed that map (:445) —
  so `MIX known_efts AND never_registered_leaf` raised **KeyError**,
  not a named-miss EvalResult. ◆ verified; EQ-23b pinned that
  as-landed behaviour at 7d280f013 so the cure would be measured, not
  asserted. The cure stands on finalized at `bc27c3ff` (gate green,
  80 tests): the miss computation short-circuits on
  `leaf_id not in resolved`, so the leaf falls into the missing set
  and evaluation returns the named-miss EvalResult, uniform with the
  non-MIX path; the finalized regression test
  `ProvenanceTest.test_mix_unregistered_leaf_is_named_miss`
  (`tests/test_hitcache.py`) pins the cured form. ◆ verified at this
  seat by execution against `bc27c3ff` (in-memory cache, synthetic
  leaves): `MIX known_efts AND never_registered_leaf` →
  EvalResult(documents=None, missing=('never_registered_leaf',),
  source='mix'); `MIX a AND ghost` → EvalResult(documents=None,
  missing=('ghost',), source='mix'); the non-MIX form returns the
  same named miss with source='efts'; the as-landed control at
  `1ea44a14d` reproduced the KeyError on both MIX forms. EQ-23b's
  expected outcome is now the cured named-miss form.
- **Three as-landed rules the specimens pin, because pricing traffic
  will meet them:** (i) provenance is *registration-based, not
  argument-based* — an unstated expression whose leaves are registered
  under one source raises nothing even when `source=` names the other;
  the leaves resolve to the passed source and surface as named misses
  (:422–431; EQ-24 ◆). A single dual-registered leaf alone trips
  ProvenanceError unstated, since its own registrations span both
  sources. (ii) NEAR refusal is checked *before* the miss computation
  (:434–441 precedes :442) — an EFTS NEAR over an unharvested leaf
  refuses rather than missing (EQ-17 note ◆). (iii) NEAR gap is
  `max(0, max(start_a, start_b) − min(end_a, end_b))` in token offsets
  (:325 `_within_width`; docstring :40–45): adjacent tokens and
  overlapping spans are gap 0. The boundary specimens are built on
  that definition, not on an intervening-token count.
- **Chained NEAR does not parse as landed** ◆: `a NEAR(5) b NEAR(5) c`
  raises ParseError (:231, "NEAR operands must be leaf references").
  The v3.0 chained-NEAR forms therefore enter the cache only as
  harvested leaf atoms (chain evaluated by the harvest/reference
  evaluator), never as compiler-level chains. EQ-15 pins this.
- **Filters as landed** are `form_doc`, `file_type`, and the inclusive
  `file_date_min`/`file_date_max` range (`stores/hitcache.py:203–240`
  `fetch_postings`). There is no literal cell key: a date-cell
  restriction compiles to a form_doc predicate + inclusive file_date
  range (EQ-26 states the mapping).
- **First served traffic:** on this gate's pass, the compiler's first
  served traffic is this seat's Item 1 augment pricing (coordinator's
  commission); lane 02 holds the live-fired side as commissioned.
  Until the gate passes entire, no pricing traffic compiles over the
  cache.

## The pass rule and the divergence taxonomy

A specimen **passes** only on exact document-set equality against the
live side, or on the exact named refusal (error class, and the leaf it
names where the form names one). A set where a refusal is expected, a
refusal where a set is expected, a partial set, or a miss naming the
wrong leaves is a failure. Any divergence names its cause from this
taxonomy before the compiler serves traffic:

| Cause | Signature | Distinguishing evidence |
|---|---|---|
| grain | Divergent documents' leaf presence agrees under re-scan, but their posting-row attributes (form_doc, file_type, cik, adsh) differ from the live rows — amendment-form attribution, multi-cik rows (the store writes the first cik) | Re-scan of the divergent documents + a row-attribute diff on exactly those documents |
| tokenization | Divergent documents are exactly those where the two tokenizers place a span boundary differently (hyphenation, entity decode, collapse form); for NEAR, documents whose minimum gap is w under one tokenization and w±1 under the other | Re-tokenize the divergent documents under the other tokenizer; the membership flips |
| snapshot skew | The divergence set is one-directional in file_date against the snapshot's catalog vintage (live side carries documents the snapshot's catalog did not, or a republication append is missing) | file_date distribution of the divergence set vs the snapshot's catalog cutoff; a re-run at matched catalog_id empties the divergence |

Pre-registered causes per specimen class are in the companion JSON
(`divergence_causes` per specimen).

## Conventions every specimen carries

- **Snapshot:** the gate snapshot — the `snapshot_id` of the step-2
  store load whose first full family is the Item 2 leaf sets. Unless a
  specimen states otherwise, its leaves stand harvested under that
  snapshot, and both sides price against the same catalog vintage.
- **Live side:** lane 02 fires the leaf's register query live (EFTS
  counts/hits form) or runs the local reference scan (lane 11's local
  leaf evaluator over the bodyread canonical text, the plan's regex
  reference implementation), then applies the same boolean form by
  hand over the live leaf sets. The compiled side never fires.
- **Universe (NOT specimens):** `universe(snapshot_id)` as loaded at
  step 2 — the snapshot catalog's full document set, whether or not
  any leaf hits it (`stores/hitcache.py:175` `set_universe`, :255
  `universe`). Live side: lane 02 derives the same set from the
  catalog for the identical catalog_id. For the regex universe
  (EQ-11) it is the held body corpus's document set — the documents
  the regex ingest scanned.
- Leaf expressions are quoted from the records of record:
  `pricing/lane14-leaf-set-20261204.json` (this seat's Item 2 leaf
  set) and `pricing/s01-reaudit-population-20261204.json` (register
  leaves) — never re-typed from memory.

## Specimen census by class

| Class | Count | Specimens |
|---|---|---|
| 1. AND over efts leaves | 3 | EQ-01, EQ-02, EQ-03 |
| 2. OR over efts leaves | 2 | EQ-04, EQ-05 |
| 3. NOT over efts leaves | 2 | EQ-06, EQ-07 |
| 4. AND/OR/NOT over regex leaves | 4 | EQ-08, EQ-09, EQ-10, EQ-11 |
| 5. NEAR over regex leaves | 4 | EQ-12, EQ-13, EQ-14, EQ-15 |
| 6. NEAR over efts leaves — refusal | 3 | EQ-16, EQ-17, EQ-18 |
| 7. Provenance | 3 | EQ-19, EQ-20, EQ-21 |
| 8. Cache miss | 4 | EQ-22, EQ-23, EQ-23b, EQ-24 |
| 9. Filters | 3 | EQ-25, EQ-26, EQ-27 |
| 10. Key-set projection | 1 | EQ-28 |
| **Total** | **29** | |

## The specimens

### Class 1 — AND over efts-source leaves

- **EQ-01 — Item 2-form pair conjunction.** `ev_anchor_past AND
  ev_pair_swap`, source=efts. Leaves: `"entered into"` and the leaf
  atom `entered NEAR(4) swap` (entryverb family) — the atom treatment
  is part of the specimen: the leaf's internal NEAR was priced at
  harvest; the compiler composes document sets only. Live: lane 02
  fires both leaf queries, intersects by hand. Exact equality.
- **EQ-02 — 3-leaf conjunction.** `ev_anchor_past AND ev_pair_swap
  AND ev_pair_interest`, source=efts (left-associative chain of
  two-pointer intersections). Live: three fires, triple intersection.
- **EQ-03 — Parenthesized precedence.** `(ev_anchor_past OR
  ev_anchor_present) AND ev_pair_swap`, source=efts — pins the
  grammar's precedence (NEAR > NOT > AND > OR, :14–31) against the
  live side's hand-applied same form.

### Class 2 — OR over efts-source leaves

- **EQ-04 — Overlapping union (dedupe is compared).** `eq_warr_liab_v22
  OR eq_warr_liabs_v22`, source=efts — `"warrant liability"` /
  `"warrant liabil
...[truncated 10348 chars]