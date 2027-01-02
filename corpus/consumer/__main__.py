"""The consumer's command form: the re-formed engine's intake. Two
acts stand here: build (a cached corpus and the compiled list set to
a hit store published under the pair identity) and read (a pinned
read-back of the hit store under a named pair)."""

from __future__ import annotations

import argparse
import json
import sys

from . import build as build_mod
from . import store as store_mod


def main(argv=None):
    parser = argparse.ArgumentParser(prog="corpus.consumer")
    sub = parser.add_subparsers(dest="act", required=True)

    build_parser = sub.add_parser("build")
    build_parser.add_argument("--corpus", required=True)
    build_parser.add_argument("--lists", default=None)
    build_parser.add_argument("--hit-root", required=True)
    build_parser.add_argument("--expected-parent", default=None)

    read_parser = sub.add_parser("read")
    read_parser.add_argument("--hit-root", required=True)
    read_parser.add_argument("--cache", required=True)
    read_parser.add_argument("--corpus-identity", required=True)
    read_parser.add_argument("--list-set-identity", required=True)

    args = parser.parse_args(argv)
    if args.act == "build":
        record = build_mod.build_hit_store(
            args.corpus, args.hit_root, args.lists,
            expected_parent_id=args.expected_parent,
        )
        print(json.dumps(record, indent=2, sort_keys=True))
        return 0
    try:
        rows = store_mod.read_local(
            args.hit_root, args.corpus_identity,
            args.list_set_identity, args.cache,
        )
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    for row in rows:
        print(json.dumps(row, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
