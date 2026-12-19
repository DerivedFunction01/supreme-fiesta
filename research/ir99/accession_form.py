#!/usr/bin/env python3
"""The one accession-form home (census B3).

The register's accession face is dashless; the SEC's Archives
directories, bundle filenames, and the submissions map's keys
carry the dashed 10-2-6 form. Three counted failures are this
one trap at three joints (the r0 fire, the residue leg's map
miss, the 2969_2000 absence read). Every SEC-route consumer
normalizes through here — one home per helper — and the audit
below flags a consumer that builds an Archives/submissions
route from an accession without passing through this module.

Usage: accession_form.py audit <script.py> [more scripts...]
       accession_form.py dash <accession>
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


ROUTE_MARKS = ("Archives/data", "Archives/edgar/data", "submissions/",
               "cgi-bin/browse-edgar", "data.sec.gov/submissions")
SELF = "accession_form"


def audit(path):
    text = open(path).read()
    builds_route = any(m in text for m in ROUTE_MARKS)
    if not builds_route:
        return None
    if SELF in text or "dashed(" in text:
        return None
    return (f"{path}: builds an SEC route from an accession without "
            f"the accession_form normalizer")


def main():
    if sys.argv[1] == "dash":
        print(dashed(sys.argv[2]))
        return 0
    if sys.argv[1] == "audit":
        findings = [f for f in (audit(p) for p in sys.argv[2:]) if f]
        for f in findings:
            print(" -", f)
        print(f"audit: {len(sys.argv[2:])} consumers, "
              f"{len(findings)} findings")
        return 2 if findings else 0
    raise SystemExit("usage: accession_form.py <dash|audit> ...")


if __name__ == "__main__":
    sys.exit(main())
