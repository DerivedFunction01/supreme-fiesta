"""Detection side, partitioned by risk class.

Entry point: detection.registry (the entry registry). It registers
each risk class module by name; consumers import the registry,
never individual class files. This package init stays light on
purpose, so a single class module (detection.classes.<name>) can
be imported without loading any other class.
"""
