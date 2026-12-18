"""Class module for cr: the module face of the cr risk class.

Owns the cr slice of the detection side. The sub-registry
(registry.py in this package) is where cr anchors, forms, eras,
battery slices, and harnesses register; this module exposes the
class-level operations over that registry.
"""
from .registry import SUBREGISTRY, candidates, coverage, register

__all__ = ["SUBREGISTRY", "candidates", "coverage", "register"]
CLASS_NAME = "cr"
