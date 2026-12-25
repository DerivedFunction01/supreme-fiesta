# Per-filing classifier — schema

This doc is the apparatus's contract: the record forms every later
step consumes. The rules that govern the records stand in
`classifier/RULES.md`. The state semantics the records carry are
`docs/STRATEGY-SPEC.md` §1 (the states, the INACTIVE split, the
boundary table, the prefix-less carriage table, the basis taxonomy),
its era branches §3, and its document-set scope §5; this schema
names those records' forms and points at the semantics, never
restates them.

One canonical home carries identity, result form, and destination:
this doc. No second face of the apparatus exists to drift from it.

No count, size, roster, or tally stands as a literal in the
apparatus. Every such value is read at fire time from its source of
record, named at its read in §10.

## 1. Filing identity and document set

A filing is identified by:

- `key` — the register key, `{cik}_{fiscal_year}`.
- `accession` — the filing's accession in the register bridge's
  stored form, read for the key from the register's published face
  through `register/gold_catalog.py` (its standing is described in
  `register/PUBLISHED.md`).

The document set is the candidate unit of `docs/STRATEGY-SPEC.md`
§5: the primary filing plus its EX-13 exhibit where the submission
carries one, evidence unioned over the set, each decision's
evidence naming its document. Amendments are out of scope.

## 2. The per-filing index record

One index per filing, built over that filing's document set alone.
An index record carries:

- `key`, `accession` — the filing identity of §1.
- `documents` — the document set as built: each document's role
  (primary, ex13), its stored name, and its token count as built.
- `builder_version` — the version of the restored builder that
  produced the record; an index built by another version is a
  different record and is rebuilt, never read across versions.
- `postings` — per token, its positions in the filing's token
  stream, positions being token ordinals over the whole document
  set in document order.
- `sentence_ends` — the token positions at which sentences end,
  over the same stream; the last entry is the stream's token
  count.
- `section_spans` — the section partition of the stream: each
  span carries its `section_key`, its start and end token
  positions, and the document it stands in. The section key is
  the span's identity in every evidence record that cites it.

Indexes are stored content-addressed under the run's home (§7):
the address is the hash of the index record's canonical form, so
an index is retrieved by the filing and builder version that
produced it, and two runs over the same filing and builder share
the record.

## 3. The form record

Forms stand as records under `classifier/forms/`, one record per
form, and compile to one form-set artifact whose header carries
the form-set version every decision cites. A form record carries:

- `id` — the form's stable name.
- `class` — one of the five register classes, or `gen` for a form
  whose claim stands on the gen record.
- `era_branches` — the era branches the form is admitted in, from
  the register's five (pre133, fas133, fas161, offsetting,
  asu2017, per `docs/STRATEGY-SPEC.md` §3); a form admitted in no
  branch is not a form.
- `state_claim` — the state the form's decision supports, from the
  register's states: `ACTIVE_YE`, `EXITED_YE`, `INACTIVE`, and the
  split states `NON_MENTION`, `EXPLICIT_NONE`, `UNSPLIT_MENTION`.
  A form claiming `NON_MENTION` is not a form: that state
  certifies index-side only, and no form record carries it.
- `pattern` — the pattern form over the leaf classes: token and
  phrase operands, NEAR composition with its width, sentence
  scope over the index's sentence ends, section scope over its
  section spans, span-scoped negation bounded by sentence or
  section scope. Flat whole-document negation is not a pattern
  form.
- `tags` — the tag set the form's matches emit (§5). A match
  surfaces as (span, form id, tags); a form with no tag set emits
  nothing and decides nothing.
- `dictionary` — where the form carries instrument names as a
  dictionary trie: the dictionary's source (the standing
  instrument lexicon, or the filing's own defined terms harvested
  from that filing at index time). A defined term is that filing's
  instrument name for its class, under the strict carriage rule
  of `classifier/RULES.md`.
- `slots` — where the form carries typed slots inside its pattern
  path: each slot's type (year, number, defined-term) and its
  binding rule. The year slot resolves per filing from the
  filing's own fiscal year under the one-owner year rule (§6 of
  `classifier/RULES.md`). The number slot carries the
  normalization grammar of §4.
- `specimens` — fixture specimens by register id: the register
  keys whose decided cells ground the form, each with the state
  its cell carries.
- `source` — where the form came from: the battery extraction,
  a generator2 family cited by family id, the `defs/` residue, or
  the register's read evidence, named on the record.
- `price` — the form's price record: per era branch, its DEV and
  OOS precision and recall on the drawn face at its last pricing,
  the pricing run's id, and its fold-in disposition. An unpriced
  form's price record stands empty.
- `status` — `loose` on entry, `adopted` only on its adoption
  price under the gate in `classifier/RULES.md`.
- `caveats` — optional: the source's caveats carried in
  substance (an inventory caveat, a partial family's unbuilt
  pieces, a direction note), so a record never reads cleaner
  than its source stands.
- `class_flag` — optional: a source-taxonomy flag on the
  record (for example `cp.crypto`), naming the source's own
  subdivision; it is never a register class and carries no
  carriage.

## 4. The number slot's normalization grammar

A number slot binds a bounded token run at its pattern position,
and normalization types the bound run under a small closed
grammar — never a regular expression over the filing's text, and
decisions read the typed value, never the raw string. The grammar
admits:

- digit forms, with separator characters inside the digit run;
- scale words — thousand, million, billion — multiplying the
  digit form they follow;
- currency markers standing against the digit form;
- accounting parentheses around the digit form, typing the value
  negative;
- percents, typed as percents rather than amounts;
- spelled-out number words, as a dictionary leg, for the early
  eras whose prose spells its numbers.

A bound run the grammar cannot type does not match the slot.

Normalization enforces the stated-zero distinction: a stated 0,
or a dash standing in a value position (the table form of stated
nil), normalizes to a stated-zero value — a typed value distinct
from no number present. The number slot's role (notional, fair
value, contract count) rides the form's semantic tag for the
slot, never the digits: the same digits under different role tags
are different decisions.

## 5. The tag vocabulary

The tag vocabulary is closed and owned by this schema. A tag is a
(kind, value) pair from exactly five kinds:

- `carriage` — the classes a match credits or defeats, per the
  prefix-less carriage table of `docs/STRATEGY-SPEC.md` §1: a
  single class, an apportioned set, or withheld.
- `state` — the state claim the match supports, from the form
  record's `state_claim` domain.
- `instrument` — the instrument the match names, from the form's
  dictionary or the filing's defined terms.
- `negation` — the negation scope a match carries or stands
  under: sentence scope, section scope, or none.
- `era` — the era branch the match was priced in.

Tags are authored on the form record and priced with it; no tag
is computed freely at match time. Composition aggregates tags per
(filing, class) cell, and the decision layer reads the aggregated
tag set, not raw firings.

## 6. The decision record

One decision record per (filing, class) cell, plus the gen record
where one applies — the gen record stands beside the five class
cells and is never a sixth cell. A decision record carries:

- `key`, `accession` — the filing identity of §1.
- `class` — the cell's class, or `gen` on the gen record.
- `state` — the decided state, from the register's states, with
  the `DEDESIGNATED` flag carried orthogonally where the evidence
  carries it.
- `basis` — the basis under the taxonomy of
  `docs/STRATEGY-SPEC.md` §1: `index-certified`, `pattern-priced`,
  or `read-decided`. A decision whose basis cannot be named is
  not written.
- `evidence` — the deciding spans: for each, its section key, its
  sentence text, and the form id that took it. An index-certified
  absence carries instead the lexicon identity it certified over:
  the class's full mention lexicon as compiled in the form-set
  artifact, cited by the artifact's version. Every decision that
  is not an index-certified absence carries at least one span.
- `resolver` — the run id and the form-set version that decided
  the cell.

A decision without its evidence does not fold, in the
classifier's own output exactly as in an external leg's.

## 7. Result-file form and destination

A run's result is one file per shard, named `result-<shard>.json`
under the run's home, each file holding a single JSON array of
decision records and no wrapper — no other top-level content. The
run's home is `classifier/runs/<run-id>/` in this repo, carrying:

- `frame.json` — the run's frame declaration (§8);
- `indexes/` — the run's per-filing index records (§2);
- the shard result files;
- the run's own accounting, reconciling its result files against
  its frame.

The register is written only through the adoption act (the
plan's Step 8). No run writes the register, the published face,
or any doc outside its own home.

## 8. The frame declaration

Every run and every round writes its frame declaration at its
start, before any filing is fetched. It carries:

- `run_id` — the run's stable name;
- `source` — the source of record the frame is drawn from;
- `selection` — the selection rule over that source, stated so
  the frame can be re-drawn from it;
- `counts` — the frame's counts as read at fire time from the
  source, each count named with the read that produced it;
- `form_set` — the form-set artifact's version the run prices or
  applies.

A frame whose counts cannot be re-read from its source does not
run.

## 9. The control set and its floors

The control set is a set of already-decided filings drawn from
the published split's read-decided cells; its membership is read
at fire time from the published relations, never carried in the
apparatus. The control set runs blind in the same pass as the
frame it controls — the core does not know which filings are
controls — and its agreement is priced with the round's own
numbers.

- Control agreement floor: per class, agreement at or above the
  bar's precision leg, and zero disagreements in the certifying
  direction — a control cell the run certifies `NON_MENTION` or
  `EXPLICIT_NONE` against its decided state fails the round at
  any agreement rate. A round below the floor folds nothing.
- Adoption floor: the blind verification sample of the adoption
  act prices agreement under the same form — per class at or
  above the bar's precision leg, zero certifying-direction
  disagreements — before any staged write fires.

## 10. Fire-time reads

Every count the apparatus consumes is read at fire time from one
of these sources of record, and each read is named where it is
consumed:

- The register's published face, through
  `register/gold_catalog.py` — frames, drawn-face membership,
  decided cells, control membership, per-class state tallies.
- The compiled form-set artifact's own header — the form roster,
  the form-set version, each form's price record as compiled.
- The frame declaration the run itself writes at its start —
  the run's own counts, as read under the two reads above.

A number found standing as a literal in the apparatus, where one
of these reads owns it, is a defect of the apparatus.

## 11. The rounds ledger

The ledger stands at `classifier/rounds/ledger.jsonl`, one entry
per round, appended by the round itself. A round's entry carries:

- `round_id`, and the round's `frame` declaration (§8);
- `prices` — per class × era branch: precision stated before
  recall, on the drawn face, under campaign counting, with the
  DEV/OOS split in its standing md5 form (the campaign split key
  over the doc id, DEV on the even half);
- `controls` — the control set's agreement per class, read
  against §9's floor;
- `errors` — the round's error census, per class × era branch,
  in the named buckets: false positives by boundary family
  (boilerplate and context prose; false-friend prose; residue
  shapes; carriage error; scope error) and false negatives by
  miss family (vocabulary gap; scope miss; section miss;
  table-form miss; unpromoted seed). A miss the round cannot
  classify stands in the census's unclassified bucket, never
  dropped. Each family's bucket counts reconcile with the
  round's prices at the grain the census carries — per class
  and era branch where it carries them, and in total — and an
  entry whose buckets do not reconcile does not stand;
- `fold_ins` — each change folded on the round, with its adoption
  price; each change recorded reverted or priced-not-adopted,
  with its price;
- `dispositions` — the round's priced dispositions over any probe
  space it closed.

The ledger reconciles: a round's decisions equal its frame's
filings × classes, its gen records counted beside, never inside.
