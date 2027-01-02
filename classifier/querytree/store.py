"""Canonical form and hashing: the one home for both. The canonical
json form and the hash functions every module shares live here: the
database's entry hashes, the export form, and seed authoring all
compute them here, nowhere else."""
import hashlib
import json
import os
import pathlib


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def node_hash(node):
    return sha(canon(node))


def atomic_write(path, text):
    """Write a file atomically: staged, fsynced, renamed over."""
    path = pathlib.Path(path)
    staged = path.with_name(path.name + ".staged")
    with open(staged, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(staged, path)
    dir_fh = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dir_fh)
    finally:
        os.close(dir_fh)
