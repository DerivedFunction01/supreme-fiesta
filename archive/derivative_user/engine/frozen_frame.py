"""Materialize-on-demand home for the frozen Phase 0 IR frame.

The frame's home is the published gold-register bucket; it no longer
stands in the tree. This seam returns the frame's local path,
fetching it into the local cache on first use and serving the cached
copy afterwards. The frame itself stands as frozen, never amended;
this module only carries its location.
"""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

FRAME_NAME = "ir99-frozen-frame-1675.csv"


def _cache_dir() -> Path:
    cache = Path.home() / ".cache" / "gold-register"
    cache.mkdir(parents=True, exist_ok=True)
    return cache


def ensure_frozen_frame(local_dir=None) -> Path:
    """Return the frozen frame's local path, materializing it if absent.

    local_dir (or the FROZEN_FRAME_DIR environment variable) redirects
    the read at a directory that carries the frame; without a redirect
    the frame is cached under the gold catalog's cache home and
    fetched from the bucket on first use only.
    """
    if local_dir is None:
        local_dir = os.environ.get("FROZEN_FRAME_DIR") or None
    base = Path(local_dir) if local_dir else _cache_dir()
    path = base / FRAME_NAME
    if not path.exists():
        # The bucket's resolve base has one home: the gold catalog.
        from register.gold_catalog import HUB_BASE

        urllib.request.urlretrieve(f"{HUB_BASE}/{FRAME_NAME}", str(path))
    return path
