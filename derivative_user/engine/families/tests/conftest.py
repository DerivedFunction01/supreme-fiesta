"""Test bootstrap: the repo root and the apps dir on sys.path so
`derivative_user` and `generator2` imports resolve however pytest
is invoked (the generator2 tests' conftest form).
"""

from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parents[4]))
sys.path.insert(0, str(_HERE.parents[3] / "apps"))
