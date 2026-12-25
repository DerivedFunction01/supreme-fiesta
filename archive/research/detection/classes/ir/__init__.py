"""The ir risk-class module. Loadable independently of every
other class module: importing this package reads only ir data."""
from .module import CLASS_NAME, SUBREGISTRY, candidates, coverage, register

__all__ = ["CLASS_NAME", "SUBREGISTRY", "candidates", "coverage", "register"]
