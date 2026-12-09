# G-17 growth III landing gate

TREE_SHA 7cd620a146f1ddb8241c18af77f233c63adbc74c
CHECK_EXIT 0
REPROOF_EXIT none
VERDICT GREEN

## check leg tail
```
171 files already formatted
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.1.1, pluggy-1.7.0
rootdir: /content/deriv-gen2-g17growth3-landing-gate-20261209-out-deriv-gen2-g17growth3-landing-gate-20261209-20261209T212748Z/work/tree
configfile: pyproject.toml
plugins: anyio-4.16.0, xdist-3.8.0, timeout-2.4.0
timeout: 60.0s
timeout method: signal
timeout func_only: False
created: 8/8 workers
8 workers [143 items]

........................................................................ [ 50%]
.......................................................................  [100%]
============================= 143 passed in 10.24s =============================
==> ruff format check
==> ruff lint check
==> policy scanners
==> infra-paths: 0 finding(s)
==> denylist-literals: 0 finding(s)
==> live-specifics: 0 finding(s)
==> scratch-residue: 0 finding(s)
==> csv-loader: 0 finding(s)
==> whole-store-read: 0 finding(s)
==> fire-materialization: 0 finding(s)
notice fire-materialization/sanctioned: derivative_user/engine/families/harvest.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/hitcache.py:0
notice fire-materialization/sanctioned: derivative_user/engine/hitcontext.py:0
==> one-home: 0 finding(s)
==> in-place-binary: 0 finding(s)
==> layers: 0 finding(s)
==> file-length: 0 finding(s)
notice file-length/creep-band: derivative_user/apps/generator2/composer.py:0
notice file-length/creep-band: derivative_user/apps/generator2/engine.py:0
==> folder-density: 0 finding(s)
==> legacy-shims: 0 finding(s)
==> no-reexport: 0 finding(s)
==> path-discipline: 0 finding(s)
notice path-discipline/file-chain: check.py:15
notice path-discipline/file-chain: derivative_user/domain/spec/data.py:10
notice path-discipline/slash-literal: derivative_user/infra/stores/resources.py:15
==> tests-tracked-only: 0 finding(s)
==> living-dates: 0 finding(s)
==> portability: 0 finding(s)
==> literal: 0 finding(s)
==> prose-length: 0 finding(s)
==> restatement: 0 finding(s)
==> skill-form: 0 finding(s)
==> tracking: 0 finding(s)
notice tracking/var-unchecked: -:0
==> value-source: 0 finding(s)
==> clean-exit: 0 finding(s)
==> security-baseline: 0 finding(s)
==> json-io: 0 finding(s)
==> whole-file-read: 0 finding(s)
==> uncompiled-regex: 0 finding(s)
==> sql-interpolation: 0 finding(s)
==> denylist-literals: UNPROVISIONED (no untracked denylist found; provisioning is an owed act)
==> scanners passed.
==> pytest
==> gate passed.
```
