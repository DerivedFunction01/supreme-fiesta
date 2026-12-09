# G-17 growth III branch gate

TREE_SHA a6637c57c890fcbb0a4b9c5cfd46060d3959ca42
CHECK_EXIT 0
REPROOF_EXIT none
VERDICT GREEN

## check leg tail
```
122 files already formatted
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.1.1, pluggy-1.7.0
rootdir: /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T224958Z/work/tree
configfile: pyproject.toml
plugins: xdist-3.8.0, timeout-2.4.0
timeout: 60.0s
timeout method: signal
timeout func_only: False
created: 8/8 workers
8 workers [84 items]

........................................................................ [ 85%]
............                                                             [100%]
=============================== warnings summary ===============================
tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T224958Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LabelEncoder from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T224958Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator _BinMapper from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T224958Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator HistGradientBoostingClassifier from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T224958Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LogisticRegression from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 84 passed, 4 warnings in 9.78s ========================
==> ruff format check
==> ruff lint check
==> policy scanners
==> infra-paths: 0 finding(s)
==> denylist-literals: 0 finding(s)
==> live-specifics: 0 finding(s)
==> scratch-residue: 0 finding(s)
==> csv-loader: 0 finding(s)
==> whole-store-read: 0 finding(s)
==> one-home: 0 finding(s)
==> in-place-binary: 0 finding(s)
==> denylist-literals: UNPROVISIONED (no untracked denylist found; provisioning is an owed act)
==> scanners passed.
==> pytest
==> gate passed.
```
