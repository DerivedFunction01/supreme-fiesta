"""Class module for general: the module face of the general risk class.

Owns the general slice of the detection side. The sub-registry
(registry.py in this package) is where general anchors, forms, eras,
battery slices, and harnesses register; this module exposes the
class-level operations over that registry.
"""
from .registry import SUBREGISTRY, candidates, coverage, register

__all__ = ["SUBREGISTRY", "candidates", "coverage", "register"]
CLASS_NAME = "general"
