#!/usr/bin/env python3
"""Shared helpers for ir99-research harnesses (tranche 1, additive).

Canonical home for helpers previously copy-pasted across the flat
harness home: split() appears in 50+ top-level harnesses and fold()
in at least loo_exact.py / loo_prune.py (rg "def split|def fold",
2026-12-18). This module carries the canonical implementations,
extracted verbatim in semantics from loo_exact.py / queue_price3.py.

Tranche 1 does NOT rewrite any consumer. Tranche 2 (plan
2026-12-18-risk-class-partition) migrates harnesses to
`from shared_helpers import split, fold` one class workspace at a
time, with a per-file equivalence check (same DEV/OOS assignment and
same folded key on the drawn face) before the local copy is removed.
"""
import hashlib


def split(doc):
    """Deterministic DEV/OOS assignment: md5('lane14-sep-split:'+doc) parity."""
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def fold(rec):
    """Fold a record id to its dedupe key: strip trailing --variant,
    normalize variant underscores to hyphens after '::'."""
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, v = base.split("::", 1)
        return h + "::" + v.replace("_", "-")
    return base
