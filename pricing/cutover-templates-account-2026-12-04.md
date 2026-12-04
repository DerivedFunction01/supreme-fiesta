# Cutover Phase B — templates family landing account (lane 11)

Branch lane-11/cutover-templates off master 8a2445bf2.
Family home: families/ vendored from finalized at 2dc623eb.

## Census and mapping judgments

Census of record (structural seat, reproduced): pattern
`sliding|template|INSTRUMENT` over harvest/*.py + pricing/*.py
on origin/master → 17 files. Judged per file, as commissioned
(a file is a consumer where its references invoke or replicate
the engine's form):

**Consumers — re-pointed (11):** pricing/cp_pass1.py through
cp_pass11.py. Each carried byte-identical private copies of
the token-window core — TOKEN_RE, the COMMODITY set (34), the
INSTRUMENT set (11), phrase_positions (identity verified by
hash over all 11 files before the move). Those definitions
are deleted; each pass now imports them from
families.token_templates (CP_COMMODITY / CP_INSTRUMENT /
TOKEN_RE / phrase_positions; pass1 also near_fire, its sole
definer). cp_traps.py, which imports COMMODITY / INSTRUMENT /
phrase_positions from cp_pass1, is a consumer through that
re-export and works unchanged.

**Judged not consumers (5), named with reasons:**
- pricing/cp_traps.py — consumer only through cp_pass1 (above);
  no private copy of its own.
- pricing/nonuse_near_smoke.py — its near() defines distance
  as the gap between tokens (abs(i-j)-1 <= n, self-match
  excluded), a different measure from the engine's window
  radius; re-pointing would change its results. Its template
  references are to filled-template data files.
- pricing/lane07_prose_pass1_templates.py — prices template
  firings from data rows; carries no matching machinery.
- pricing/author_ir_level1_seed.py — reads the sliding-window
  inventory as data (mining/sliding-window-ir.json); no
  machinery.
- harvest/build_draw_queue.py — "sliding-window rule" names a
  queue-stratification rule in prose; no template machinery.
- harvest/build_leaves.py — "tag-template" is a leaf-source
  label in its leaf table (data), not the engine.

**Deliberately not moved (per-pass priced semantics):**
PHRASES tables (4 variants across the generations), NEARS
(pass1's differs from passes 2-11), and the near/qualifying
helpers (any_near has four evolved forms across passes 2-11;
qualifying two). These are each pass's own priced data and
semantics, of record per pass — re-homing them to one
implementation would rewrite priced artifacts, which a
re-point may not do.

## The home's master-side form

- families/ vendored verbatim from finalized 2dc623eb
  (battery, bodyread, bootstrap, claim, deposit, harvest,
  spans, templates), with two master-side divergences, both
  named for the tree merge:
  1. families/__init__.py is lazy (PEP 562): the finalized
     form imports every family eagerly, and on master that
     drags finalized-only seams (register.store, pyarrow)
     into any families.* import. A consumer of one family
     now loads only its own; a module whose seam has not
     landed fails only when itself imported.
  2. families/token_templates.py (new): the templates
     family's token-window form — the shared core above plus
     near_fire — since finalized's templates.py carries the
     span form only. Carried back to finalized at the merge.
- Note for the bootstrap lane (lane 08): families.bootstrap
  .package_root requires both pyproject.toml and check.py
  markers; master has no check.py, so ensure_on_path raises
  on master as vendored. The cp passes therefore insert the
  tree root directly (one line each) rather than riding the
  bootstrap; the marker question is the bootstrap family's
  to cure at its landing.
- Run-form note: the cp passes now import from the tree, so
  they run from the tree; the historical form (script copied
  to a venue run dir with uploads) would need the families
  package alongside. Under the debt rule new passes start on
  the finalized systems in any case.

## Gate (scoped to this landing's files)

- py_compile clean on all 11 passes + cp_traps.
- Home imports clean from the tree root (token_templates,
  templates, spans).
- Behaviour equivalence: home phrase_positions and near_fire
  produce identical outputs to cp_pass1's originals on 300
  seeded random token streams (positions, phrases of length
  1-3, window widths 5/10/25).
- Definition census after the move: no definition of
  TOKEN_RE / COMMODITY / INSTRUMENT / phrase_positions
  remains in any of the 11 passes; the token-window core's
  one home is families/token_templates.py.
- Not run: the passes end-to-end (their fixture stores and
  zstandard sit in the repo venv / venue run form, outside
  this landing's scoped gate); ruff is not installed in this
  environment.
