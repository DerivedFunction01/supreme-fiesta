#!/usr/bin/env python3
"""The one accession-form home (CHECKLIST 11.R9): register
accessions are dashless, SEC routes carry the dashed 10-2-6
form; consumers normalize here, and the audit flags a
consumer that builds a route without it. Exit 0/2.
"""

import re
import sys

DIGITS = re.compile(r"\D+")


def dashed(accession):
    """Register (dashless) accession -> SEC dashed form 10-2-6."""
    d = DIGITS.sub("", str(accession))
    if len(d) > 18:
        raise ValueError(f"accession has {len(d)} digits: {accession!r}")
    d = d.zfill(18)
    return f"{d[:10]}-{d[10:12]}-{d[12:]}"


def dashless(accession):
    """Any accession form -> the register's dashless face."""
    return DIGITS.sub("", str(accession)).zfill(18)


ROUTE_MARKS = (
    "Archives/data",
    "Archives/edgar/data",
    "submissions/",
    "cgi-bin/browse-edgar",
    "data.sec.gov/submissions",
)
SELF = "accession_form"


def audit(path):
    text = open(path).read()
    builds_route = any(m in text for m in ROUTE_MARKS)
    if not builds_route:
        return None
    if SELF in text or "dashed(" in text:
        return None
    return (
        f"{path}: builds an SEC route from an accession without "
        f"the accession_form normalizer"
    )


def read_consumers_file(path):
    consumers = []
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#"):
            consumers.append(line)
    return consumers


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "dash":
        print(dashed(argv[1]))
        return 0
    if argv and argv[0] == "audit":
        rest = argv[1:]
        consumers = []
        if "--consumers-file" in rest:
            i = rest.index("--consumers-file")
            consumers.extend(read_consumers_file(rest[i + 1]))
            del rest[i : i + 2]
        consumers.extend(rest)
        findings = [f for f in (audit(p) for p in consumers) if f]
        for f in findings:
            print(" -", f)
        print(f"audit: {len(consumers)} consumers, {len(findings)} findings")
        return 2 if findings else 0
    raise SystemExit("usage: accession_form.py <dash|audit> ...")


if __name__ == "__main__":
    sys.exit(main())
