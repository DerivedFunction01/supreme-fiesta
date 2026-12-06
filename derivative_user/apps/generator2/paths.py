"""The generator2 app's one data-path home.

Every module in the app resolves its data files through here:
DATA_DIR is the package's data directory, derived once from
this module's own location.
"""

from __future__ import annotations

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
ERAS_DIR = DATA_DIR / "eras"
NOISE_DIR = DATA_DIR / "noise"
PARADIGMS_DIR = DATA_DIR / "paradigms"
