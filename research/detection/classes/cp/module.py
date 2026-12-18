"""Class module for cp: the module face of the cp risk class.

Owns the cp slice of the detection side. The sub-registry
(registry.py in this package) is where cp anchors, forms, eras,
battery slices, and harnesses register; this module exposes the
class-level operations over that registry.
"""
from .registry import SUBREGISTRY, candidates, coverage, register

__all__ = ["SUBREGISTRY", "candidates", "coverage", "register"]
CLASS_NAME = "cp"
