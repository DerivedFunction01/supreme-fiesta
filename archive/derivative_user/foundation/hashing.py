"""Digest helpers, one home: streaming file digests.

file_sha256 streams the file in chunks, so digesting a large
artifact never materializes it. is_sha256_hex is the one
validation of a digest string's shape.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

_CHUNK_BYTES = 1024 * 1024
_HEX = frozenset("0123456789abcdef")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_sha256_hex(value: str) -> bool:
    return len(value) == 64 and all(char in _HEX for char in value.lower())
