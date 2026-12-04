# Plan — hit cache + query compiler over cached postings

Executor: derivative-user — structural / finalized seat
(`f81c1410-1ea8-4f43-839c-c20a0747362a`) — claimed at adoption.
Adopted: 2026-12-04, owner's word ("make that happen") — result-preserving
performance work; the equivalence gate at step 4 is the proof burden.
Commissioned: coordinator, 2026-12-04, on the owner's question. Home: the
finalized module on main (`families/`), downstream of the cutover landing
(`954f5de8a`).

## Findings first — what caches, per operator

Measured against the harvest form of record (hits rows are document-grain:
leaf, form, cell, document id, adsh, ciks, form_doc, file_type, file_date —
**no positions**) and the local body stores (fixture/processed/regbodies,
where a regex match carries exact spans by construction):

| Operator | EFTS-harvest postings | Local regex postings (spans) |
|---|---|---|
| AND / OR | **fully cacheable** — set algebra over per-leaf document sets | fully cacheable |
| NOT | **fully cacheable** — difference against the snapshot universe set | fully cacheable |
| NEAR(width) | **not reconstructible** — postings prove co-occurrence only; a cached NEAR would silently degrade to AND (an overcount, forbidden) | **fully cacheable, exact** — two-pointer positional merge over span lists |

Consequences:

- Every AND/OR/NOT combination over already-harvested leaves — the bulk of
  the pricing traffic (Item 1's 127-leaf fires, Item 2's 3,855 conjunction
  candidates are ANDs of pairs) — never needs another EFTS fire once the
  leaves' document sets are in the cache. Item 2's composition is the
  standing specimen: 3,855 live fires reduce to merges over ≤1,801 leaf
  sets, most already harvested.
- NEAR splits by provenance. Over the locally held corpus (the read
  population's bodies), regex postings with token spans evaluate NEAR
  exactly, at any width, with no EFTS involvement — and without the EFTS
  route's quoted-phrase-NEAR defect (standing closure: quoted operands
  inside NEAR return 0 on the API; the local leg has no such hole). Over
  the open EFTS corpus, NEAR still fires live, or runs two-stage: cached
  AND narrows candidates, positions resolve only where bodies are held.
- Two-pointer form throughout: postings stored sorted by (document,
  position); AND = intersection merge, OR = union merge, NOT = difference
  merge, NEAR = positional merge testing token distance ≤ width. Every
  operator is a linear merge over the postings it touches; a compiled
  expression's cost is O(postings touched), never O(corpus).

## What cannot cache (named, not smoothed)

- A leaf never harvested: one harvest per (leaf × snapshot) — an EFTS fire
  or a local regex scan — then it joins the cache permanently.
- Corpus growth past the snapshot: postings are valid for their catalog
  snapshot (catalog_id on every posting set); a republication appends
  incrementally, it does not re-harvest.
- Provenance mixing: an EFTS posting and a regex posting for the "same"
  leaf are different instruments (EFTS tokenization vs local regex; the
  grain test's form/file_type semantics already bite once). Postings carry
  `source ∈ {efts, regex}` and the compiler refuses to mix sources inside
  one expression unless the expression states the mix — a stated, priced
  decision, never a default.
- Form/cell filters are NOT separate harvests: postings sit at the finest
  grain (one row per leaf × document, document attributes joined from the
  catalog), and form / date-cell / file_type restrictions compile to
  predicates over the posting rows.

## Shape

- **Store** (one home, finalized module): DuckDB database `hitcache` —
  `postings(leaf_id, source, snapshot_id, doc_id, adsh, cik, file_date,
  form_doc, file_type)` at document grain; `spans(leaf_id, source,
  snapshot_id, doc_id, start_tok, end_tok)` for position-carrying
  postings (regex source; EFTS rows never enter `spans`);
  `leaves(leaf_id, expression, source, snapshot_id, harvested_at,
  hit_count)`; `universe(snapshot_id, doc_id)` for NOT.
  Size price: document-grain postings across the full leaf census
  (~4,680 register leaves; per-leaf hits 50..~10^5) land at 10^7–10^8
  rows ≈ 0.3–4 GB compressed — storage does not bind; the one-time
  harvest does.
- **Compiler** (`families/hitcache.py`, new finalized home; span
  machinery extends `families/spans.py`, harvest ingest extends
  `families/harvest.py`): parse the register's boolean expression form
  (AND/OR/NOT/NEAR, the query-register grammar) → per-leaf posting
  fetches with filter pushdown → merge tree (two-pointer evaluators) →
  document set out, or (cik, fiscal_year) key set via the accession→key
  map. Cache-miss on a leaf is a named result (the leaf's harvest is
  commissioned), never a silent live fire.
- **Ingest legs**: (a) EFTS — lane 02's standing harvest form, appended
  per snapshot, document grain; (b) local regex — one scan per leaf over
  the body stores, spans recorded in token offsets (the bodyread
  canonical text, `collapse` form stated per leaf set), reusing lane
  11's local leaf evaluator as the reference implementation.

## Steps

1. **Census & schema** (lane 02 with lane 13): enumerate every existing
   hit artifact (harvest/ counts + hits shards, scratch/efts-hits/*,
   register/counts.csv, the v3.0 store form as a specimen) into the
   `leaves` table's backlog — which (leaf, source, snapshot) sets
   already exist, at what grain, with what coverage. Output: the ingest
   backlog priced per leaf set. Est: one pass.
2. **Store + ingest** (finalized seat builds, lane 02 operates): the
   DuckDB store and both ingest legs; existing shards load first
   (no re-fire for anything already harvested); the Item 2 leaf sets
   (1,801 rows across lanes 07/08/12/14) load as the first full family.
3. **Compiler** (finalized seat): expression parser + merge evaluators +
   key-set projection; provenance rule enforced in the parser.
4. **Equivalence proof** (lane 14 with lane 02 — the gate): a specimen
   set of expressions spanning all four operators and both sources,
   compiled-over-cache vs live-fired (EFTS counts/hits and local scans),
   document sets compared exact. Result preservation is the proof
   burden; any divergence names its cause (grain, tokenization,
   snapshot skew) before the compiler serves traffic. NEAR specimens
   price the local leg only; EFTS-source NEAR specimens must refuse,
   not degrade.
5. **Cutover of pricing traffic** (lanes 14/13/03 in that order): Item 1
   augment pricing and Item 2 conjunction pricing compile over the
   cache; live fires remain for new leaves and open-corpus NEAR only.
   The counts instrument's fire form stays as the harvest leg, demoted
   from the pricing path.

## Open items the plan does not decide

- Snapshot cadence: postings refresh on catalog republication, or on
  demand per pricing campaign — priced at step 1's census.
- Whether span postings extend beyond the held corpus by harvesting
  bodies for high-traffic NEAR leaves' hit documents (a capture
  programme in miniature) — stands as a follow-up, not a step here.
