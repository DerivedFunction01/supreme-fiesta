"""Class module for eq: the module face of the eq risk class.

Owns the eq slice of the detection side. The sub-registry
(registry.py in this package) is where eq anchors, forms, eras,
battery slices, and harnesses register; this module exposes the
class-level operations over that registry.
"""
from .registry import SUBREGISTRY, candidates, coverage, register

__all__ = ["SUBREGISTRY", "candidates", "coverage", "register"]
CLASS_NAME = "eq"
