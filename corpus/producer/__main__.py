"""Producer entry point: python3 -m corpus.producer <command>.
Commands: intake, build, build-bucket, publish. A population enters
only as a target plan: the catalog pipeline's planning surface
publishes the plan bundle, and the intake reads the bundle."""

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


def _plan_stream(plan_dir):
    """One population's intake and lazy row stream, from its
    published target-plan bundle through the plan intake."""
    intake = intake_mod.PlanIntake(plan_dir)
    return intake, intake.iter_rows()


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
    bucket_parser.add_argument("--plan", required=True)
    bucket_parser.add_argument("--cache-dir", required=True)
    bucket_parser.add_argument("--bucket", default="")
    bucket_parser.add_argument("--fetcher", choices=["local", "archives"],
                               default="local")
    bucket_parser.add_argument("--src", default="")
    bucket_parser.add_argument("--retry-failed", action="store_true")
    bucket_parser.add_argument("--workers", type=int, default=1)

    intake_parser = sub.add_parser("intake")
    intake_parser.add_argument("--plan", required=True)
    intake_parser.add_argument("--out", required=True)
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
        intake, rows = _plan_stream(args.plan)
        cache_dir = pathlib.Path(args.cache_dir)
        standing_path = cache_dir / "catalog.json"
        previous = (
            json.loads(standing_path.read_text())
            if standing_path.is_file() else None
        )
        with _fetcher(args) as fetcher:
            manifest = cache_mod.build_local(
                rows, fetcher, cache_dir,
                skipped=lambda: tuple(
                    entry["accession"] for entry in intake.skipped
                ),
                retry_failed=args.retry_failed,
                workers=args.workers, fetcher_kind=args.fetcher,
                fetcher_src=args.src,
            )
        publish_mod.publish_dir(
            cache_dir, bucket=args.bucket or None,
            previous_manifest=previous,
        )
        out = {"built": args.cache_dir, "rows": manifest["total_rows"],
               "parts": len(manifest["parts"]),
               "skipped": manifest["skipped_rows"]["count"],
               "failed": manifest["fetch_failures"]["count"],
               "bucket": args.bucket or manifest["bucket"],
               "plan": intake.plan_id()}
    elif args.command == "intake":
        intake, rows = _plan_stream(args.plan)
        row_count = 0
        with pathlib.Path(args.out).open("w") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
                row_count += 1
        skips_out = args.skips_out or (args.out + ".skips.json")
        pathlib.Path(skips_out).write_text(
            json.dumps(intake.skipped, indent=1, sort_keys=True) + "\n"
        )
        out = {"intake": args.out, "rows": row_count,
               "skipped": len(intake.skipped), "skips": skips_out,
               "plan": intake.plan_id(), "scope": intake.scope()}
    else:
        manifest = publish_mod.publish_dir(args.dir, args.bucket or None)
        out = {"published": manifest["bucket"], "rows": manifest["total_rows"],
               "parts": len(manifest["parts"])}
    print(json.dumps(out, indent=1, sort_keys=True))
    return out


if __name__ == "__main__":
    main()
