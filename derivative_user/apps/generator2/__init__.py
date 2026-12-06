"""generator2 — greenfield plausibility generator for supreme-fiesta.

Revival of acct-cik's old2 generator2 under the plan at
`.plans/2026-12-05-generator2-revival.md`. Fiesta lanes generate
synthetic specimens on demand from the seeded API in this package;
no generated specimen is committed to the finalized tree.

Module discipline: each capability has one home and imports go to
the home — this package's `__init__` re-exports nothing. Contracts
live in `derivative_user.apps.generator2.contracts`, era registers
in `derivative_user.apps.generator2.eras`, and each engine in its
own module.
"""
