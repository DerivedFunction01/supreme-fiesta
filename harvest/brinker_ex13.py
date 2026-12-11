"""Brinker EX-13 document-set capture — venue execution form (lane 02).

Accession 0000703351-13-000009 (CIK 703351, FY2013 10-K): the primary
delegates Items 6/7/7A/8 to its EX-13 exhibit (annual report to
shareholders incorporated by reference), which is not held locally.
This worker resolves the exhibit from the filing's own document index
at capture time and fetches it raw. No normalization.

Outputs (beside this file):
  brinker-ex13-manifest.json — index listing, EX-13 identification, fetch
                           results (filename, bytes, sha256) or the
                           failure mode, named.
  ex13-doc-1.bin / ex13-doc-2.bin — raw exhibit bytes, if found.
  brinker-ex13-log.txt
"""
import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Muse research (derivative-user front-side replication) contact: agent@muse.local"}
CIK = 703351
ACC = "0000703351-13-000009"
ACC_NODASH = ACC.replace("-", "")
BASE = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{ACC_NODASH}"
# The runner collects declared outputs only from its --out directory;
# the wrap passes it as argv[1]. Default: beside this file.
HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
HERE.mkdir(parents=True, exist_ok=True)
LOG = []


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def main():
    manifest = {"cik": CIK, "accession": ACC, "base": BASE}
    try:
        idx = json.loads(fetch(f"{BASE}/index.json"))
        items = idx.get("directory", {}).get("item", [])
        manifest["index_items"] = [
            {"name": it.get("name"), "size": it.get("size")} for it in items
        ]
        LOG.append(f"index.json: {len(items)} items")
    except Exception as exc:
        manifest["index_error"] = f"{type(exc).__name__}: {exc}"
        items = []
    time.sleep(0.2)

    # The index.htm document table carries each document's type.
    docs = []
    try:
        htm = fetch(f"{BASE}/{ACC}-index.htm")
        # rows: filename link ... type ... description
        for m in re.finditer(
            r'href="[^"]*/([^"/]+)"[^>]*>[^<]*</a>\s*</td>\s*<td[^>]*>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>',
            htm,
        ):
            docs.append(
                {"filename": m.group(1), "type": m.group(2).strip(),
                 "description": m.group(3).strip()}
            )
        manifest["index_documents"] = docs
        LOG.append(f"index.htm: {len(docs)} documents parsed")
    except Exception as exc:
        manifest["index_htm_error"] = f"{type(exc).__name__}: {exc}"
    time.sleep(0.2)

    ex13 = [d for d in docs if d["type"].upper().startswith("EX-13")]
    if not ex13:
        # Fall back: any file whose name/description signals exhibit 13.
        ex13 = [
            {"filename": it.get("name"), "type": "", "description": ""}
            for it in items
            if it.get("name", "").lower().startswith("ex13")
            or "ex-13" in it.get("name", "").lower()
        ]
    manifest["ex13_candidates"] = ex13
    LOG.append(f"EX-13 candidates: {ex13}")

    fetched = []
    for i, d in enumerate(ex13[:2]):
        fn = d["filename"]
        try:
            data = fetch(f"{BASE}/{fn}", binary=True)
            out = HERE / f"ex13-doc-{i + 1}.bin"
            out.write_bytes(data)
            fetched.append(
                {"filename": fn, "type": d["type"], "bytes": len(data),
                 "sha256": hashlib.sha256(data).hexdigest(),
                 "output": out.name}
            )
            LOG.append(f"fetched {fn}: {len(data)} bytes")
        except Exception as exc:
            fetched.append(
                {"filename": fn, "type": d["type"],
                 "error": f"{type(exc).__name__}: {exc}"}
            )
            LOG.append(f"FAILED {fn}: {exc}")
        time.sleep(0.2)
    manifest["fetched"] = fetched
    manifest["outcome"] = (
        "captured" if any("sha256" in f for f in fetched)
        else "not_captured"
    )
    (HERE / "brinker-ex13-manifest.json").write_text(json.dumps(manifest, indent=1))
    (HERE / "brinker-ex13-log.txt").write_text("\n".join(LOG))
    print("BRINKER EX-13:", manifest["outcome"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
