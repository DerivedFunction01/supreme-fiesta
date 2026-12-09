# G-17 growth III branch gate

TREE_SHA a6637c57c890fcbb0a4b9c5cfd46060d3959ca42
CHECK_EXIT 1
REPROOF_EXIT 0
VERDICT GREEN

## check leg tail
```
        known_cat_bitsets : ndarray of shape (n_categorical_features, 8)
            Array of bitsets of known categories, for each categorical feature.
    
        f_idx_map : ndarray of shape (n_features,)
            Map from original feature index to the corresponding index in the
            known_cat_bitsets array.
    
        n_threads : int
            Number of OpenMP threads to use.
    
        Returns
        -------
        y : ndarray, shape (n_samples,)
            The raw predicted values.
        """
        out = np.empty(X.shape[0], dtype=Y_DTYPE)
    
>       _predict_from_raw_data(
            self.nodes,
            X,
            self.raw_left_cat_bitsets,
            known_cat_bitsets,
            f_idx_map,
            n_threads,
            out,
        )
E       Failed: Timeout (>60.0s) from pytest-timeout.

../var/venv/lib/python3.12/site-packages/sklearn/ensemble/_hist_gradient_boosting/predictor.py:74: Failed
----------------------------- Captured stdout call -----------------------------
~~~~~~~~~~~~~~~~~~~~~ Stack of <unknown> (133662697502400) ~~~~~~~~~~~~~~~~~~~~~
  File "/content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 411, in _perform_spawn
    reply.run()
  File "/content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 341, in run
    self._result = func(*args, **kwargs)
  File "/content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 1160, in _thread_receiver
    msg = Message.from_io(io)
  File "/content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 567, in from_io
    header = io.read(9)  # type 1, channel 4, payload 4
  File "/content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 534, in read
    data = self._read(numbytes - len(buf))
=============================== warnings summary ===============================
tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LabelEncoder from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator _BinMapper from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator HistGradientBoostingClassifier from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LogisticRegression from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
FAILED tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
============= 1 failed, 83 passed, 4 warnings in 77.15s (0:01:17) ==============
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
```

## check re-proof tail
```
122 files already formatted
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.1.1, pluggy-1.7.0
rootdir: /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/tree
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
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LabelEncoder from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator _BinMapper from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator HistGradientBoostingClassifier from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

tests/test_classifier.py::BundleSmokeTest::test_score_synthetic_hits
  /content/deriv-gen2-g17growth3-gate-20261209-out-deriv-gen2-g17growth3-gate-20261209-20261209T233959Z/work/var/venv/lib/python3.12/site-packages/sklearn/base.py:525: InconsistentVersionWarning: sklearn.exceptions.InconsistentVersionWarning: Trying to unpickle estimator LogisticRegression from version 1.9.1 when using version 1.10.0. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
  https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
    warnings.warn(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================== 84 passed, 4 warnings in 60.11s (0:01:00) ===================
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
