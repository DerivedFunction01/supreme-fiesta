#!/usr/bin/env python3
"""Shared helpers for the research harnesses (tranche 1, additive).

Canonical home for helpers previously copy-pasted across the flat
harness home: split() and fold() carry the canonical implementations,
extracted verbatim in semantics from their harness originals.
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
