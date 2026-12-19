# Detection Registry — Tranche 1b Verification

Date: 2026-12-18. Desk work only; no EFTS; consumers unmodified.

## Set-equality (entry registry vs pooled source)

`python3 -m detection.registry verify` — exit 0, VERIFY: PASS.

- pooled_total 1748, assembled_total 1748
- candidate_id sets equal: true
- full records equal: true
- per class: cp 872, fx 508, general 204, ir 68, eq 56, cr 40

The assembled view (detection.registry.catalog(), built from the
class modules) is set-equal to the pooled source file
cascade-catalog-20261217.json, which stage_next_batch.py and
queue_price3.py still read unchanged.

## Coverage / asymmetry (python3 -m detection.coverage_report)

```
class     candidates   share  anchor_families
cp               872  49.9%  completion:8, core:80, specific:784
fx               508  29.1%  completion:16, core:172, specific:320
general          204  11.7%  core:140, extension:64
ir                68   3.9%  completion:8, core:56, extension:4
eq                56   3.2%  extension:56
cr                40   2.3%  extension:40
TOTAL           1748
IMBALANCE: largest class cp=872 vs smallest non-general class
cr=40 (ratio 21.8x)
```

Measured asymmetries beyond the totals: eq and cr candidates are
100% extension anchor_family (no core, no specific, no completion);
cp is dominated by specific (784 of 872). Acceptance and family
coverage questions are now registry queries (registry.coverage()),
not bespoke harnesses.

## Import independence

Each class module loaded alone in a fresh interpreter
(`from detection.classes.<name> import candidates`): candidate
counts ir 68, fx 508, cp 872, cr 40, eq 56, general 204; in every
run, zero modules of any other class were loaded.

## Consumer smoke

AST parse green for stage_next_batch.py and queue_price3.py
(unmodified in this tranche). The tranche-1 stage_next_batch
dry-run result (stages 0 on the exhausted catalog) stands.

## Gate 10 cure — slice-internal verify (2026-12-18)

Defect: the archived mirror's registry verify failed in isolation —
registry.py reached for research/cascade-catalog-20261217.json,
excluded from the sync as regenerable data, while
regenerate_catalog_slices.py rebuilt slices from that same pooled
file. A fresh clone could not run registry verify.

Cure (F5, partially landed): each class module now carries its own
slice at classes/<class>/catalog.json; each sub-registry loads its
slice from inside its own package. detection/catalog-manifest.json
records per-class counts (cp 872 / fx 508 / general 204 / ir 68 /
eq 56 / cr 40, total 1748) and a sha256 per slice over the
canonical form (candidates sorted by candidate_id, JSON sorted
keys, compact separators). registry.verify() is slice-internal:
assembled counts and slice hashes against the manifest,
candidate_id uniqueness across classes, total 1748; it reads no
pooled file. verify_against_pooled() remains as the optional
live-home cross-check (verify-pooled). regenerate_catalog_slices.py
is now a live-home-only source-refresh tool that rewrites the
class-module slices and the manifest from the pooled catalog.

Live result: slice-internal verify PASS at 1748 (all six slice
hashes match); verify-pooled PASS. Archive-isolation proof is
recorded with the sync commit for this cure.
