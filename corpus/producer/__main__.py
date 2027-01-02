"""Producer entry point: python3 -m corpus.producer <command>.

Commands: build (catalog rows to a local corpus directory: the
local form, resuming from any standing manifest in the directory),
build-bucket (the bucket-cached form: resume from the bucket's
manifest in a cache directory, publish the new parts and the
manifest last), publish (a built directory to its bucket), intake
(catalog rows from the filing catalog's DAG snapshot, through the
remote root form, to a JSON-lines file the build commands read;
the rows the intake collects as unfetchable land in a skips file
beside it, and a build given that file through --skips carries
them into the manifest's skip record).
The builds' fetcher is local (a directory by accession) or archives
(the production form: broker-mediated transport over the package's
managed SEC broker, venue work only).
"""

import argparse
import json
import pathlib

from . import build as build_mod
from . import cache as cache_mod
from . import catalog as catalog_mod
from . import catalog_intake as intake_mod
from . import publish as publish_mod


def _fetcher(args):
    return (
        build_mod.LocalFetcher(args.src)
        if args.fetcher == "local"
        else build_mod.BrokerFetcher()
    )


def _skipped_accessions(path):
    """The skipped accessions a skips file names: a JSON list of
    skip entries (the intake's form, each carrying its accession)
    or of accession strings."""
    if not path:
        return ()
    entries = json.loads(pathlib.Path(path).read_text())
    return tuple(
        entry["accession"] if isinstance(entry, dict) else entry
        for entry in entries
    )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="corpus.producer")
    sub = parser.add_subparsers(dest="command", required=True)

    build_parser = sub.add_parser("build")
    build_parser.add_argument("--catalog", required=True)
    build_parser.add_argument("--out", required=True)
    build_parser.add_argument("--fetcher", choices=["local", "archives"],
                              default="local")
    build_parser.add_argument("--src", default="")
    build_parser.add_argument("--skips", default="")
    build_parser.add_argument("--retry-failed", action="store_true")
    build_parser.add_argument("--workers", type=int, default=1)

    publish_parser = sub.add_parser("publish")
    publish_parser.add_argument("--dir", required=True)
    publish_parser.add_argument("--bucket", default="")

    bucket_parser = sub.add_parser("build-bucket")
    bucket_parser.add_argument("--catalog", required=True)
    bucket_parser.add_argument("--cache-dir", required=True)
    bucket_parser.add_argument("--bucket", default="")
    bucket_parser.add_argument("--fetcher", choices=["local", "archives"],
                               default="local")
    bucket_parser.add_argument("--src", default="")
    bucket_parser.add_argument("--skips", default="")
    bucket_parser.add_argument("--retry-failed", action="store_true")
    bucket_parser.add_argument("--workers", type=int, default=1)

    intake_parser = sub.add_parser("intake")
    intake_parser.add_argument("--out", required=True)
    intake_parser.add_argument("--cache", required=True)
    intake_parser.add_argument("--source-dir", default="")
    intake_parser.add_argument("--bucket", default="")
    intake_parser.add_argument("--accessions", default="")
    intake_parser.add_argument("--skips-out", default="")

    args = parser.parse_args(argv)
    if args.command == "build":
        with _fetcher(args) as fetcher:
            manifest = cache_mod.build_local(
                catalog_mod.read_catalog_rows(args.catalog),
                fetcher, args.out,
                skipped=_skipped_accessions(args.skips),
                retry_failed=args.retry_failed,
                workers=args.workers, fetcher_kind=args.fetcher,
                fetcher_src=args.src,
            )
        out = {"built": args.out, "rows": manifest["total_rows"],
               "parts": len(manifest["parts"]),
               "skipped": manifest["skipped_rows"]["count"],
               "failed": manifest["fetch_failures"]["count"]}
    elif args.command == "build-bucket":
        with _fetcher(args) as fetcher:
            manifest = cache_mod.build_bucket_cached(
                catalog_mod.read_catalog_rows(args.catalog),
                fetcher, args.cache_dir, bucket=args.bucket or None,
                skipped=_skipped_accessions(args.skips),
                retry_failed=args.retry_failed,
                workers=args.workers, fetcher_kind=args.fetcher,
                fetcher_src=args.src,
            )
        out = {"built": args.cache_dir, "rows": manifest["total_rows"],
               "parts": len(manifest["parts"]),
               "skipped": manifest["skipped_rows"]["count"],
               "failed": manifest["fetch_failures"]["count"],
               "bucket": args.bucket or manifest["bucket"]}
    elif args.command == "intake":
        if args.source_dir:
            from edgar_sec.infra.storage.remote.local import (
                LocalDirectoryProvider,
            )

            provider = LocalDirectoryProvider(args.source_dir)
        else:
            provider = intake_mod.bucket_provider(
                args.bucket or build_mod.schema()["bucket"]
            )
        intake = intake_mod.CatalogIntake(provider, args.cache)
        if args.accessions:
            rows = intake.rows_for_accessions(
                [a.strip() for a in args.accessions.split(",") if a.strip()]
            )
        else:
            rows = intake.all_rows()
        with pathlib.Path(args.out).open("w") as handle:
            handle.writelines(
                json.dumps(row, sort_keys=True) + "\n" for row in rows
            )
        skips_out = args.skips_out or (args.out + ".skips.json")
        pathlib.Path(skips_out).write_text(
            json.dumps(intake.skipped, indent=1, sort_keys=True) + "\n"
        )
        out = {"intake": args.out, "rows": len(rows),
               "skipped": len(intake.skipped), "skips": skips_out,
               "tip": intake.tip_snapshot_id()}
    else:
        manifest = publish_mod.publish_dir(args.dir, args.bucket or None)
        out = {"published": manifest["bucket"], "rows": manifest["total_rows"],
               "parts": len(manifest["parts"])}
    print(json.dumps(out, indent=1, sort_keys=True))
    return out


if __name__ == "__main__":
    main()
