"""stores: the hit-cache posting store lives here.

Master-side form: the package carries the stores the build has
landed on this tree. The snapshot-DAG store package (build,
catalog, manifest, and their siblings) lands with its own family
lanes; a module whose seam is absent fails only when it is itself
imported.
"""
