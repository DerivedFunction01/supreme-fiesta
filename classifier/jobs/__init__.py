"""The classifier's async probe jobs (SCHEMA.md §12).

contract.py carries the job contract's pure forms: snapshot-bound
job identity, the output manifest, and the stale-result checker.
runner.py is the standing probe runner, a thin wrapper over the
venue runner. The venue runner is the executor; this package adds
no second one.
"""
