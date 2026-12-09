# Compiler step-7 landing gate

TREE_SHA d0b06877d689ef598bf4f7333155adb53171abf9
SUITES_EXIT 1
REPROOF_SUITES_EXIT 1
VERDICT RED

## suites leg tail
```
                # leg's would speak of another instrument than the one
                # the plan placed — never a candidate for this leg.
                continue
>           list_sources = [s.source for s in record.slots.values() if s.kind == "list"]
                                                                       ^^^^^^^^^^^^^^^^
E           Failed: Timeout (>60.0s) from pytest-timeout.

derivative_user/apps/generator2/sections.py:97: Failed
----------------------------- Captured stdout call -----------------------------
~~~~~~~~~~~~~~~~~~~~~ Stack of <unknown> (132631497864896) ~~~~~~~~~~~~~~~~~~~~~
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 411, in _perform_spawn
    reply.run()
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 341, in run
    self._result = func(*args, **kwargs)
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 1160, in _thread_receiver
    msg = Message.from_io(io)
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 567, in from_io
    header = io.read(9)  # type 1, channel 4, payload 4
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 534, in read
    data = self._read(numbytes - len(buf))
=========================== short test summary info ============================
FAILED derivative_user/apps/generator2/tests/test_composer.py::test_panel_spreads_context_frames
================== 1 failed, 569 passed in 127.44s (0:02:07) ===================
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
notice fire-materialization/sanctioned: derivative_user/engine/families/chainspec.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/harvest.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/hitcache.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/stageb.py:0
notice fire-materialization/sanctioned: derivative_user/engine/hitcontext.py:0
==> one-home: 0 finding(s)
==> in-place-binary: 0 finding(s)
==> layers: 0 finding(s)
==> file-length: 0 finding(s)
notice file-length/creep-band: census/stage_a_populations.py:0
notice file-length/creep-band: derivative_user/apps/generator2/composer.py:0
notice file-length/creep-band: derivative_user/apps/generator2/engine.py:0
notice file-length/creep-band: derivative_user/engine/families/stagea.py:0
notice file-length/creep-band: derivative_user/engine/families/stagea_nodes.py:0
==> folder-density: 0 finding(s)
notice folder-density/creep-band: census:0
notice folder-density/creep-band: derivative_user/engine/families:0
==> legacy-shims: 0 finding(s)
==> no-reexport: 0 finding(s)
==> path-discipline: 0 finding(s)
notice path-discipline/root-climb: census/run_proof.py:13
notice path-discipline/root-climb: census/run_proof.py:14
notice path-discipline/root-climb: census/run_stage_a.py:13
notice path-discipline/root-climb: census/run_stage_a.py:14
notice path-discipline/file-chain: census/run_stage_a.py:42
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
```

## suites re-proof tail
```
            path = path.replace(altsep, sep)
        drv, root, rel = cls._flavour.splitroot(path)
>       if not root and drv.startswith(sep) and not drv.endswith(sep):
                        ^^^^^^^^^^^^^^^^^^^
E       Failed: Timeout (>60.0s) from pytest-timeout.

/usr/lib/python3.12/pathlib.py:396: Failed
----------------------------- Captured stdout call -----------------------------
~~~~~~~~~~~~~~~~~~~~~ Stack of <unknown> (137145893041856) ~~~~~~~~~~~~~~~~~~~~~
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 411, in _perform_spawn
    reply.run()
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 341, in run
    self._result = func(*args, **kwargs)
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 1160, in _thread_receiver
    msg = Message.from_io(io)
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 567, in from_io
    header = io.read(9)  # type 1, channel 4, payload 4
  File "/content/deriv-compiler-landing-gate-20261209-out-deriv-compiler-landing-gate-20261209-20261209T202608Z/work/var/venv/lib/python3.12/site-packages/execnet/gateway_base.py", line 534, in read
    data = self._read(numbytes - len(buf))
=========================== short test summary info ============================
FAILED derivative_user/apps/generator2/tests/test_composer.py::test_consequences_draw_gains_a_naming_render
FAILED derivative_user/apps/generator2/tests/test_composer.py::test_panel_spreads_context_frames
=================== 2 failed, 568 passed in 82.42s (0:01:22) ===================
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
notice fire-materialization/sanctioned: derivative_user/engine/families/chainspec.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/harvest.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/hitcache.py:0
notice fire-materialization/sanctioned: derivative_user/engine/families/stageb.py:0
notice fire-materialization/sanctioned: derivative_user/engine/hitcontext.py:0
==> one-home: 0 finding(s)
==> in-place-binary: 0 finding(s)
==> layers: 0 finding(s)
==> file-length: 0 finding(s)
notice file-length/creep-band: census/stage_a_populations.py:0
notice file-length/creep-band: derivative_user/apps/generator2/composer.py:0
notice file-length/creep-band: derivative_user/apps/generator2/engine.py:0
notice file-length/creep-band: derivative_user/engine/families/stagea.py:0
notice file-length/creep-band: derivative_user/engine/families/stagea_nodes.py:0
==> folder-density: 0 finding(s)
notice folder-density/creep-band: census:0
notice folder-density/creep-band: derivative_user/engine/families:0
==> legacy-shims: 0 finding(s)
==> no-reexport: 0 finding(s)
==> path-discipline: 0 finding(s)
notice path-discipline/root-climb: census/run_proof.py:13
notice path-discipline/root-climb: census/run_proof.py:14
notice path-discipline/root-climb: census/run_stage_a.py:13
notice path-discipline/root-climb: census/run_stage_a.py:14
notice path-discipline/file-chain: census/run_stage_a.py:42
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
```
