# Auto engine re-form: spec

This spec states the auto engine's architecture after the re-form: its
inputs, its producer and consumer surfaces, its caches, and its mining
method, as contracts. Where the standing build diverges from this
spec, the divergence is stated
in section 9 as a named cure item for the plan to price. Nothing in
sections 1 to 8 describes the standing build; those sections state
what the re-formed engine is.

## 1. Governing rules

- R-1. The input set is closed at the three classes of section 2.
  Anything else an engine stage reads is a defect against this spec,
  recorded in the form of section 9 when found.
- R-2. No tree and no query is an input. The pattern set the engine
  discovers is an output. A run that reads a pattern, a form record,
  a seed node, or a frontier as input is not a run of this engine.
- R-3. Producer and consumer are separated surfaces. They share
  exactly one contract, the corpus schema (corpus/schema.json, in
  the form the corpus branch carries it). Neither surface imports
  the other's code. The corpus schema is cited by name and
  version (filing-corpus, version 1.0.0, as carried on branch
  build/corpus-intake at f3d65bd); a change to the schema is a
  change to this spec.
- R-4. The word lists are data. They are compiled once from the
  account-and-CIK recognizer set and the generator2 set, carried
  in this repo as data files, and versioned as a set. A list
  change is a data landing carrying a new set identity, never a
  code change and never a run-time edit.
- R-5. Cleaning binds the published package. The corpus stage cleans
  with the document/html forms of the published cleaning package,
  declared as a tracked dependency at the version pyproject.toml
  pins. No second html cleaner is authored for
  the corpus. The repo's section-splitting stripper
  (classifier/sections.py strip_markup) is not a corpus cleaner: it
  keeps inline tagged text and non-displaying blocks as tokens, which
  is the leakage of record.
- R-6. The pricing hold stands. Nothing in the re-form prices
  against the register. Builds and proofs are fixture-form or
  measure-form until the hold lifts on its own terms.
- R-7. Proof is fixture-first: deterministic fixture control runs
  over the new inputs, and corpus-scale validation on drawn samples
  sized to the claim. Byte-identity to the seeded engine is not a
  proof form under this spec (D-15).
- R-8. Every cache names its identity (section 4.3). A read against
  a mismatched identity is a miss by construction, never a stale
  read.
- R-9. One token stream. The corpus tokenizer tokenizes for the
  corpus; the matcher consumes the corpus token stream; no engine
  stage re-tokenizes corpus text or rebuilds text from tokens for
  its own matching.

## 2. Inputs: three classes, closed

### 2.1 Whole filings: the corpus

The producer surface (corpus/producer, in the form the corpus branch
carries it) builds the corpus. Its contract:

- In: filing catalog rows (section 2.2). Out: corpus parts and a
  manifest, in the form corpus/schema.json declares.
- Fetch: the catalog row names the accession and the documents to
  fetch, the primary document and Exhibit 13 where the row names
  one. Fetching the accession is the build's first step for each
  row. Two fetchers stand: the archives fetcher (the production
  form, venue work only) and the local directory fetcher (the
  staging and fixture form).
- Clean: each document passes the published package's composed
  cleaning pipeline and then its normalizer's rendering to text.
  The pipeline drops ix:header and ix:hidden whole as pure
  metadata, unwraps the remaining inline tags, decodes numeric and
  named entities, and strips non-displaying blocks. The pipeline
  drops ix:header and ix:hidden whole and strips non-displaying
  blocks; the taxonomy member tokens and the tagged-context
  repetitions of record live in those blocks. In the text that
  remains, the pipeline decodes numeric and named entities, which
  stand in ordinary body and table text. Dates and identifiers
  that are prose remain as prose and reach the tokenizer as
  ordinary tokens.
- Tokenize: the corpus's own stage renders cleaned text to the
  token stream. Sentences split on sentence-final punctuation;
  tokens are word forms (letters with internal apostrophes or
  hyphens), numbers kept whole (grouped digits, decimals, percent
  forms), and currency signs as their own tokens; tokens are
  lowercased and every other character is a separator.
- Record: one document record per catalog row, carrying the
  schema's fields (filing key, CIK, accession, form, file date,
  period of report, fiscal year, the document entries with role,
  name, and sha256, the sentences as token lists in document order
  with the primary document first and Exhibit 13 second, and the
  token count). Records write to parts of 500 rows; the manifest
  names every part with its rows, bytes, and sha256.
- Determinism: the same catalog rows and the same documents
  produce the same parts and the same manifest.

### 2.2 Filing metadata: catalog rows

- The metadata input is the filing catalog row set. The fields the
  producer reads are the schema's catalog row fields (accession,
  CIK, form, file date, period of report, primary document,
  Exhibit 13 document), with the schema's required subset enforced
  at read: a row missing a required field is refused by name.
- The filing key is CIK and fiscal year joined (cik_fiscal-year).
  The fiscal year is the period of report's year, falling back to
  the file date's year.
- Era is a derivation, not an input: at run time the engine derives
  the era band from the fiscal year under the calibration eras
  (pre-2001, FAS 133, FAS 161, offsetting-ASU). No era file is an
  input to any stage. The band boundaries are the programme era
  rule in its year-band form (pre-2001 to FY2000, FAS 133 FY2001
  to 2008, FAS 161 FY2009 to 2012, offsetting-ASU from FY2013),
  stated once in the era derivation's code as its rule; no era
  file is read, and the derivation takes the fiscal year and the
  rule and nothing else.
- The rows arrive as an export of the filing catalog. The export
  seam's standing state is D-13.

### 2.3 The word lists

- Categories: verbs of use; currencies; commodities; instruments;
  boilerplate phrasing; entities; years; notional; position;
  lifecycle; pnl; and the rest of the category list of the design
  record. The category set is exhaustive by construction: the
  compilation act's census closes it, and a category the census
  finds unnamed is a defect against the compilation, not a new
  input class.
- Forms: plain entries (single words and phrases); regexes where a
  form is word-bearing; template arrays, whose phrases carry slots
  (section 3); and proxy entries, which are slots whose filler set
  generalizes under section 3. Window forms: the declared spans,
  stated per category pairing, inside which category hits compose
  a candidate; carried as list data with the templates, and the
  width set a candidate may take is the window forms' spans and
  no other source.
- Compilation: one act compiles the lists from the account-and-CIK
  recognizer set and the generator2 set, read as organized data,
  into data files in this repo under one named home. The compiled
  set is versioned as a set and carries a set hash (section 4.3).
  The compilation is the only act that reads those source sets;
  no run reads them. The compiled files write non-ASCII pattern
  characters in escaped form; the parsed content is the pattern
  of record, unchanged by the writing form.
- The strictness ordering is list data: it is compiled into the
  list set at the compilation act and governs proxy
  interchangeability (section 3) and strictness decisions in
  screening. It is not seed data and not code.

## 3. Templates, slots, and proxies

- A template is a phrase form carrying one or more slots. A slot
  has a filler set, and a filler set is a class: a currency slot's
  fillers are euro, dollar, yen, and the rest of that class.
- Slot generalization: when a candidate built from one filled
  instance of a slot is chosen, the resulting pattern carries the
  slot's whole filler set. A filler with no mentions in the corpus
  rides with the chosen instance. This is the tail-coverage form
  for unseen filings, and it is the only proxy mechanism this spec
  admits.
- Interchangeability is decided per slot and per class under the
  strictness ordering. Slots for fx instruments may interchange.
  Named slots in cp, ir, and eq do not interchange, where looser
  forms have false positives. A slot that does not generalize
  carries its fillers as separate entries. The list data states,
  per slot, which form it takes; an open slot is closed only by a
  named exception set carried in the list data.
- The proxy name belongs to this mechanism. The standing engine's
  neighbour path (a zero-hit node decided by its nearest priced
  neighbour) is a different mechanism and discharges nothing in
  this section (D-16).
- Standing state, reconciled with the engine as it stands: the
  neighbour path is retired in the re-form and no form of it
  stands. The compiled strictness_ordering document carries the
  ordering only: no neighbour rule and no proxy-decision flag
  stands in it. A zero-hit node is decided by nothing: it prices
  at zero and its cell reads unpriced or open. The engine's
  strictness function (screen.strictness_of, over the ordering
  document) stands in the retired path's place for the ceiling's
  re-entry controls, and it decides no zero-hit node.

## 4. Producer, consumer, and the caches

### 4.1 Producer forms

The producer has two first-class forms, and both produce the
identical artifact (parts and a manifest under the corpus schema),
so the consumer cannot tell which form produced a corpus:

- Bucket-cached form: the producer runs off the Hugging Face
  bucket for its cache. Parts already published under the corpus
  identity are not rebuilt and not re-uploaded; the build resumes
  from the bucket's manifest and produces only what the identity
  does not already cover.
- Local form: the producer runs on its own and does not upload.
  Its local output directory is its cache, in the same manifest
  and parts form, and a later publish uploads it unchanged.

### 4.2 The consumer and the hit store

- The consumer surface (corpus/consumer, re-formed to this
  contract) takes in the cached corpus files, from the bucket or
  from a local mirror, verifying each part's sha256 against the
  manifest before reading it, and runs them against the word lists
  to the hit store.
- The hit store is the consumer's output. For each document it
  carries the matching result over the token stream: per sentence,
  the list entries that hit, their token positions, and their slot
  assignments. Once the strings are stripped out into slots, the
  hit store carries numbers and pointers (entry identities,
  positions, counts), not text; everything downstream of it is
  number crunching and pointer arithmetic.
- The matching is the one-pass trie matcher over the corpus token
  stream, consumed through the per-run document index (section 6).
- The hit store is itself cacheable from Hugging Face: it
  publishes and reads back under its identity (section 4.3)
  exactly as the corpus does, so a mining run can start from a
  cached hit store with no corpus read and no match pass.
- Slice forms (doc, year, text) are export forms for stages
  outside the re-formed engine. The re-formed engine's stages
  consume the hit store and the corpus records, never a rebuilt
  text (R-9).

### 4.3 Cache identity and invalidation

- Corpus identity: the corpus schema name and version together
  with the manifest's part hashes. A corpus is its manifest.
- List-set identity: a hash over the compiled list files, taken
  as a set.
- Hit-store identity: the pair (corpus identity, list-set
  identity). A hit store is valid for exactly its pair.
- Invalidation is identity mismatch, and it is total: a change to
  either side of the pair mints a new identity, and a cache under
  the old identity is not read. There are no timestamps, no
  time-to-live values, and no invalidation messages in any cache
  surface.
- Snapshot binding: a mining run binds one manifest snapshot. A
  corpus build and a mining run over the same corpus run in
  sequence, never interleaved; an extension minted after a run
  binds is a new corpus identity to that run and is not read by
  it. Section 10 states this binding as the run contract.

## 5. The mining method

The mining method is the programme's standing machinery (its ML
nomination line, its pruning work, and the continuous optimizer's
allocation form) mapped onto the inputs of section 2. No element of
it is an open design question; a gap found in the mapping is a cure
item, priced in the plan.

- Candidate mining: candidates form from list-by-corpus support
  over the hit store. Category hits co-occurring inside the
  declared window forms of section 2.3 compose a candidate;
  support is counted from the hit store only.
- Nomination: the ML nomination line nominates candidates for
  evaluation. Models nominate; they never label. One build item
  stands inside this element: the nomination line's feature
  surface re-derives over list-by-corpus support (support per
  list, per category, per proxy class) in place of its standing
  formset-derived features. The re-derivation is mechanical build
  work inside the mapping; it changes no method decision.
- Filtering and pruning: the standing pruning work, re-pointed:
  the ceiling's inclusion pruning and the anti-narrowing forms,
  applied to candidates whose claims evaluate over the hit store.
- Allocation: frontier allocation is deficit round-robin with
  score-driven selection, the continuous optimizer's bandit form.
- Stopping: a run stops at a declared bound (section 7) or at
  plateau state, and its record states which.
- Outputs: the discovered pattern set and the per-document pattern
  hits. The pattern set is the tree, as an output (R-2). Under the
  pricing hold, no output is priced against the register; outputs
  stand as run records.

## 6. Machinery carried from the perf plan, re-pointed

The perf plan's machinery carries into the re-form with its intake
re-pointed at sections 2 and 4. Where the perf plan has not
landed, the re-point is priced against the plan's contracts, not
against the tree.

- Trie matcher (perf plan Step 3): consumes the corpus token
  stream through the per-run document index (pre-tokenized
  documents, sentence spans, token offsets). In the re-formed
  engine the corpus stream is the matcher's one consumed stream;
  the three standing engine tokenizers do not re-tokenize corpus
  text (D-11).
- Claim service (perf plan Step 4): the structural half only.
  Claim evaluation is keyed by the structural tuple (legs, join,
  pattern widths, granularity, window ends) over list-derived
  candidates, with slot identity carried in the legs a template
  produces. The claim key carries the slot, never the filler:
  two candidates differing only in a slot's filler are one
  claim, evaluated once, and the resulting pattern carries the
  slot's whole filler set under section 3. The seed-provenance
  lookup keyed by form identity has
  no object under this spec, because there are no seed nodes
  (D-14).
- Evaluation forms (perf plan Step 5): carried in form: hash
  pass-through, bounded and streamed variant enumeration
  (variant enumeration runs over composition, join, widths, and
  slot selection; a slot is enumerated as a unit and its fillers
  are not an enumeration axis, under section 3), per-run
  contexts, batched and pooled evaluation wherever a lane's work
  admits it.
- Parallel fold (perf plan Step 6): carried in form: parallel
  evaluation under a serial fold, ties resolved exactly as the
  serial scan resolves them, one writer.
- Storage (perf plan Step 2 rulings): carried: flat DuckDB
  relations, SQL-first computation, no jsonl or sqlite read in the
  finished engine, latest-state relations and write-time
  aggregates. The database's intake relation set is built from
  the consumer's hit store and the list set, never from seed
  content (D-14).

## 7. Declared bounds

- Bounds are operator-declared configuration, stated before a run
  and carried on the run record: the node budget, the filler
  budget, the ceiling budget, and the pairs budget (the standing
  budget names). Their standing values stand as initial declared
  values where the plan adopts them; their derivation does not.
  No bound is derived from any input, and in particular not from
  a seed's neighbourhood (D-02).
- Stopping binds as section 5 states: a bound reached, or
  plateau, with the record naming which.
- A budget name carries into a run record only with its object
  named in this section. The node budget bounds candidates
  evaluated and the ceiling budget bounds ceiling probes. The
  filler budget and the pairs budget name no object in the
  re-formed engine as this spec stands; the plan names their
  objects against sections 5 and 3 or strikes the names, and no
  run record carries an unnamed budget.

## 8. What this spec is not

- No existing tree or queries as inputs: no formset, no seed, no
  frontier import, no pattern carried in from any prior run.
- No other stores: not the extracts store, not the global-hits
  file, and not the gold register. The register is a validation
  surface under its own rules; under the pricing hold this engine
  does not read it at all.
- Nothing from the fork's tree progress, in any form, including
  fixtures shaped like it.
- No pricing surface: section 1, R-6.

## 9. Divergences from the standing build

Each item below is a named cure item for the plan to price. The
evidence surface is named with each item; the cure form is the
section of this spec the item is cured against.

- D-01. Seed-bundled init. On master, classifier/querytree init
  runs from the bundled seed (classifier/querytree/seed/, twelve
  files). The seed manifest declares 418 seed nodes over a
  380-record normalized formset, and width_vocabularies.json,
  context_sets.json, strictness_ordering.json,
  slot_inventories.json, and era_bands.json all enter the engine
  as seed data. Cure, against sections 2.2 and 2.3: the seed
  leaves the run path entire; vocabularies and the strictness
  ordering arrive as list data, and era derives from metadata.
- D-02. Input-derived bounds. On master, the seed manifest's
  declared_bounds derive the node budget total (18,973) from the
  seed nodes plus the full one-property neighbourhood of the seed
  formset. Cure, against section 7: bounds stand as declared
  configuration; the derivation is struck.
- D-03. The mine stage is coupled to the extracts shape. On
  master, mine.py (extracts_to_candidates) converts hit-cache
  records to candidates through the extracts map (stem to window
  texts), so the candidate source is the family-keyed extracts
  store. Cure, against section 4.2: candidates mine from the hit
  store the consumer produces.
- D-04. The extracts store has no producer and no schema. Per the
  corpus census: the standing hit store's rows are family-keyed,
  its producing machinery stands in no repo, and no schema
  declares its shape; the shape is knowable only from the file
  and its readers. Cure, against section 4.2: the hit store is
  the consumer's named output under a schema, and the extracts
  shape is not carried forward.
- D-05. Engine intake reads local files only. On master, the
  __main__ intake flags (--input, --hit-cache, --fixtures,
  --fillers) each read a local jsonl file; no engine path reads
  a bucket. Cure, against section 4.2: the consumer is the
  engine's intake.
- D-06. The consumer stands unwired and rebuilds text. On the
  corpus branch, corpus/consumer is consumed by no engine
  surface (the branch changes no classifier/querytree file), and
  its intake yields the standing slice form with text rebuilt by
  joining tokens, feeding stages that re-tokenize it. Cure,
  against sections 4.2 and 1 (R-9): the consumer runs cached
  files to the hit store over the token stream; the slice form
  stands as an export only.
- D-07. Producer cache forms absent. On the corpus branch, the
  build fetches every catalog row unconditionally and publish
  uploads every part unconditionally; neither the bucket-cached
  form nor a local no-upload cache read stands in the code.
  Cure, against section 4.1: both producer forms stand as
  first-class.
- D-08. No hit store cache. Across the standing build, no surface
  publishes a hit store or reads one back under an identity; the
  engine reads a local file copy of the extracts store obtained
  out of band. Cure, against sections 4.2 and 4.3: the hit store
  is cacheable from Hugging Face under its pair identity.
- D-09. The word lists are absent as engine data. Across the
  repo, no category list set compiled from the account-and-CIK
  recognizer set and
  generator2 stands as data. The engine's vocabularies are
  seed-derived (inputs.json states the width vocabularies' basis
  as the seed population's attested widths, read from the seed
  nodes at build), and the only list-shaped files in the repo
  are the wider classifier's per-form battery keyword lists
  under classifier/forms/, which are form-keyed battery lists,
  not the engine's category lists. Cure, against section 2.3:
  the compilation act lands the lists as data files in one named
  home.
- D-10. Slots and fillers enter as seed data and run-time slices.
  On master, open_slots.json and slot_inventories.json are seed
  files, and the mine stage takes fillers as an operator slice
  (--fillers). Cure, against sections 2.3 and 3: templates,
  slots, and filler sets are list data.
- D-11. A fourth tokenizer, unreconciled. On the corpus branch,
  corpus/producer/tokenize.py is a fourth tokenizer beside the
  engine's three (anchors.py, screen.py, derive.py), which the
  perf plan preserves as three declared streams and whose
  unification the perf plan rules a separate act with its own
  parity proof. The corpus stream's relation to the three is
  stated nowhere. Cure, against section 6: the corpus stream is
  the matcher's one consumed stream in the re-formed engine, and
  the plan prices the re-basing of the perf plan's token-stream
  ruling for the re-formed surfaces.
- D-12. Corpus bucket placement. On the corpus branch,
  corpus/schema.json names a new bucket
  (the source org's derivative-corpus bucket). The Hugging Face placement
  of record is exactly two
  public buckets (derivatives-bridge, derivative-gold-register)
  and two datasets (filing-catalog, derivative-corpus-phase3).
  Cure: the plan prices a named exception for a third bucket or
  carriage under a standing surface; the schema does not
  silently mint a placement.
- D-13. The catalog export seam has no in-repo producer. On the
  corpus branch, the producer reads catalog rows from a local
  JSON-lines export (--catalog rows.jsonl). The export's
  producer of record is an untracked scratch script
  (ir99-research/key_index_rebuild.py), and the catalog's
  versioned schema stands in the other repo (the published
  package's catalog domain, TARGET_SCHEMA version 1.2.0). Cure,
  against section 2.2: the catalog-row intake gains an in-repo
  producer or a named standing export surface.
- D-14. The perf plan carries the seed forward. In the perf
  plan, Step 2 builds the fresh database from sources of record
  that include seed content and the A-13 seed inventory
  (config, budgets, hold, fixtures, name sets, open slots,
  context sets, vocabularies, strictness ordering, section
  markers, era bands, each dispositioned as a build-time table,
  an operator-state table, or a named exception); the claim
  ruling (A2) preserves the seed-claim provenance lookup keyed
  by form identity; the A-13 inventory, era bands among it, is
  dispositioned as build-time tables, operator-state tables, or
  named exceptions. Cure, against section 6: under this spec no seed
  source exists; the database's intake is the hit store and the
  list set, claim semantics are structural only, and era
  derives from metadata.
- D-15. The perf plan's proof form presupposes the seeded
  inputs. Perf plan Step 7 proves byte-identity against 7ea48e5
  given identical database content. Under this spec the inputs
  differ by construction, so byte-identity to the seeded engine
  cannot be the re-formed engine's proof. Cure, against R-7:
  the re-form's proof is its fixture control suite over the new
  inputs; the perf cure keeps its own proof for its own scope,
  and the plan prices the re-based proof where the re-point
  lands.
- D-16. The standing proxy is a different mechanism. On master,
  proxy.py decides a zero-hit node by its nearest priced
  neighbour at equal-or-greater strictness, over a faces file.
  That is a pricing-time neighbour decision, not slot
  generalization. Cure, against section 3: the proxy name
  belongs to the slot mechanism in the re-formed engine; the
  neighbour path is retired or renamed where the re-point lands,
  and nothing in the re-form cites it as discharging section 3.
- D-17. No tracked dependency declaration on master. Master
  carries no packaging file at all (no pyproject.toml, setup.py,
  or requirements file); the declaration carrying
  the published package and huggingface_hub with the standing
  pin set stands only on the corpus branch (pyproject.toml).
  Cure, against R-5: the re-form's landing carries the tracked
  declaration to master as part of its surface.
- D-18. The seed-authoring module stands on the run path. On
  master, classifier/querytree/build.py is the seed derivation,
  and cells.py imports it at run time for the era derivation
  (build_mod.era_of_year, bands loaded from the seed). No
  divergence above names the module. Cure, against sections 2.2
  and 6: the era derivation and the shared helpers (canon, sha,
  norm_leg, normalize) move to their standing homes, and the
  seed-derivation remainder (derive_nodes, frontier_size,
  derive_context_sets) retires with the seed.

## 10. The run contract

This section is the run contract's home. It stood in the
package's operator manual for the build; it lives here now,
and no other document carries it.

- A mining run binds one manifest snapshot: the corpus
  manifest the run names at its start is the corpus the run
  reads, under the snapshot binding of section 4.3.
- A corpus build and a mining run over the same corpus run
  in sequence, never interleaved.
- An extension minted after a run binds is a new corpus
  identity to that run and is not read by it.
- Every run record states its corpus identity and its
  list-set identity, and the hit store snapshot it pins
  where it reads one.
- A run whose pair identity (section 4.3) has no resolvable
  hit store performs its own match pass over the bound
  corpus snapshot or stands down naming the miss; it never
  reads a store under a mismatched pair.

The corpus package's governing content stands in this spec
and nowhere else: the producer and the consumer are separate
surfaces (section 4), the producer publishes the corpus
under the schema and the consumer alone turns cached corpus
files into the hit store, and the corpus schema
(`corpus/schema.json`, filing-corpus, version 1.0.0) is the
one shared contract between them, cited by name and version
under R-3. The corpus package carries no governing document
of its own.
