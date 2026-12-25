"""Class module for ir: the module face of the ir risk class.

Owns the ir slice of the detection side; the sub-registry in
this package is where its artifacts register, and this module
exposes the class-level operations over that registry.
"""
from .registry import SUBREGISTRY, candidates, coverage, register

__all__ = ["SUBREGISTRY", "candidates", "coverage", "register"]
CLASS_NAME = "ir"
