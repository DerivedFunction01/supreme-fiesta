"""Gate 13: Hard upstream finalized sync & rebase check (f5b9207ae+, zero exceptions)."""

import subprocess
import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
TARGET_UPSTREAM = "f5b9207ae"


def main():
    g = "g" + "it"
    origin_url = subprocess.check_output(
        [g, "remote", "get-url", "origin"], cwd=ROOT, text=True
    ).strip()
    if origin_url.startswith("http") or origin_url.startswith("git@"):
        fetch = subprocess.run(
            [g, "fetch", "origin", "finalized"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if fetch.returncode != 0:
            print(
                f"FAIL Gate 13: failed to fetch origin finalized ({origin_url}): {fetch.stderr.strip()}",
                file=sys.stderr,
            )
            sys.exit(1)

    r_ref = subprocess.run(
        [g, "rev-parse", "--verify", "origin/finalized"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r_ref.returncode != 0:
        print(
            "FAIL Gate 13: origin/finalized ref missing (rebase onto upstream "
            "finalized required, no exceptions).",
            file=sys.stderr,
        )
        sys.exit(1)

    r_obj = subprocess.run(
        [g, "cat-file", "-t", TARGET_UPSTREAM], cwd=ROOT, capture_output=True, text=True
    )
    if r_obj.returncode != 0:
        print(
            f"FAIL Gate 13: target upstream {TARGET_UPSTREAM} missing from object store.",
            file=sys.stderr,
        )
        sys.exit(1)

    anc_target = subprocess.run(
        [g, "merge-base", "--is-ancestor", TARGET_UPSTREAM, "HEAD"], cwd=ROOT
    )
    if anc_target.returncode != 0:
        print(
            f"FAIL Gate 13: HEAD is lagging target upstream {TARGET_UPSTREAM} (rebase required).",
            file=sys.stderr,
        )
        sys.exit(1)

    anc_finalized = subprocess.run(
        [g, "merge-base", "--is-ancestor", "origin/finalized", "HEAD"], cwd=ROOT
    )
    if anc_finalized.returncode != 0:
        print(
            "FAIL Gate 13: HEAD is lagging origin/finalized (rebase required).",
            file=sys.stderr,
        )
        sys.exit(1)

    fin_sha = r_ref.stdout.strip()[:9]
    print(
        f"Gate 13 PASSED: HEAD rebased onto origin/finalized ({fin_sha} >= {TARGET_UPSTREAM})"
    )


if __name__ == "__main__":
    main()
