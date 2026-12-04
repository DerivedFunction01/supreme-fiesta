"""families: the shared systems' one home on master, landed per family.

Vendoring record: families/bootstrap.py is byte-identical to
finalized@7b5cb950 (families/bootstrap.py) — the bootstrap family's
finalized home, vendored under the cutover plan
(.plans/2026-12-04-cutover-to-finalized.md, Phase B). The remaining
family modules (battery, bodyread, claim, deposit, harvest, spans,
templates) land with their own lanes; this init therefore re-exports
only the bootstrap names. Finalized's own families/__init__.py
imports every family module at once and cannot be vendored verbatim
until the last family lands.
"""

from families.bootstrap import ensure_on_path, ensure_sibling_on_path, package_root

__all__ = [
    "ensure_on_path",
    "ensure_sibling_on_path",
    "package_root",
]
