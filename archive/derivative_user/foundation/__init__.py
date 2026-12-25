"""foundation: the tree's root and path machinery.

paths is the one place that determines the tree root; bootstrap
is the one home for the sys.path setup built on it. Every other
layer asks here and finds no root of its own.
"""
