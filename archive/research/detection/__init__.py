"""Detection side, partitioned by risk class.

Entry point: detection.registry (the entry registry). Consumers
import the registry, never individual class files, so one class
module can be imported without loading any other class.
"""
