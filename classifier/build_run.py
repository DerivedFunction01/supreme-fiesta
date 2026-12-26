"""The per-filing index build as a run form.

Given a run's frame declaration (classifier/SCHEMA.md §8), this
driver draws the frame's roster from its source of record, fetches
each filing's document set from EDGAR Archives (the primary filing
plus its EX-13 exhibit where the submission carries one, per
docs/STRATEGY-SPEC.md §5), builds each filing's index with the
restored builder (classifier/index_builder.py), and writes the
run's outputs under the run's home (classifier/SCHEMA.md §7): the
frame declaration as written at the run's start, the per-filing
index records stored content-addressed under indexes/, and the
build ledger naming every filing's outcome — a filing whose fetch
or build fails stands in the ledger by name with its error, never
silently absent.

The frame's counts are read at fire time from the source of
record, never carried as literals (classifier/RULES.md rule 3):
the standing source reads the register's published face through
register/gold_catalog.py. Filing fetch and index builds are venue
work at frame scale (rule 24); this module is the run form those
fires execute, and its checks exercise it on fictional fixtures
only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

from classifier.index_builder import (
    BUILDER_VERSION,
    build_filing_index,
    dump_index,
    index_address,
)

def resolve_user_agent(explicit: str | None = None) -> str:
    """Resolve the SEC EDGAR User-Agent from CLI arg or SEC_USER_AGENT env var."""
    return explicit or os.environ.get("SEC_USER_AGENT") or ""


USER_AGENT = ""
RUNS_HOME = Path(__file__).resolve().parent / "runs"


def apply_selection(roster: list[dict], selection: dict) -> list[dict]:
    """Apply a frame declaration's selection rule to a source
    roster. The rule is stated so the frame can be re-drawn from
    it: an explicit key list, or a deterministic md5 draw over
    the roster's keys."""
    kind = selection["kind"]
    if kind == "keys":
        wanted = set(selection["keys"])
        return [f for f in roster if f["key"] in wanted]
    if kind == "md5-mod":
        modulus = int(selection["modulus"])
        residue = int(selection["residue"])
        return [
            f
            for f in roster
            if int(hashlib.md5(f["key"].encode("utf-8")).hexdigest(), 16)
            % modulus
            == residue
        ]
    raise ValueError(f"unknown selection kind: {kind!r}")


def register_frame_source(local_dir: str | None = None):
    """The standing frame source: the register's published face,
    read through register/gold_catalog.py. The roster is the
    published accession bridge (one canonical accession per
    filing, in the bridge's stored form); the frame's counts are
    read from that face as the source is drawn."""

    def source(declaration: dict) -> tuple[list[dict], dict]:
        root = str(Path(__file__).resolve().parent.parent)
        if root not in sys.path:
            sys.path.insert(0, root)
        from register.gold_catalog import connect

        con = connect(local_dir)
        rows = con.execute(
            "SELECT accession, cik, fiscal_year FROM accession_bridge "
            "ORDER BY cik, fiscal_year"
        ).fetchall()
        roster = [
            {
                "key": f"{cik}_{fiscal_year}",
                "accession": accession,
                "cik": cik,
                "fiscal_year": fiscal_year,
            }
            for accession, cik, fiscal_year in rows
        ]
        frame = apply_selection(roster, declaration["selection"])
        counts = {
            "published_filings": {
                "value": len(roster),
                "read": "count of accession_bridge rows in the register's "
                "published face, read through register/gold_catalog.py",
            },
            "frame_filings": {
                "value": len(frame),
                "read": "the frame declaration's selection rule applied "
                "to the published accession bridge roster",
            },
        }
        return frame, counts

    return source


def _get(url: str, user_agent: str | None = None) -> bytes:
    ua = resolve_user_agent(user_agent)
    if not ua:
        raise RuntimeError(
            "SEC_USER_AGENT is not set; pass --user-agent or set SEC_USER_AGENT env var "
            "before fetching from EDGAR Archives."
        )
    request = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def _document_text(url: str) -> str:
    return _get(url).decode("utf-8", errors="replace")


def _index_items(index: dict, base: str) -> list[dict]:
    """Normalize an Archives -index.json payload to the candidate
    items the document selection reads — {name, type, size, url} —
    from whichever response shape the payload carries. The
    filing-detail shape names its files under filingDocs (the
    format-files group, then the data-files group), each entry
    carrying its document name as doc and its own absolute
    Archives URL as doc-href; the classic shape names them under
    directory.item, each fetched under the filing's Archives
    base. A payload carrying neither shape is refused by name."""
    if "directory" in index:
        return [
            {
                "name": str(item["name"]),
                "type": str(item.get("type", "")),
                "size": item.get("size"),
                "url": f"{base}/{item['name']}",
            }
            for item in index["directory"]["item"]
        ]
    if "filingDocs" in index:
        items = []
        docs = index["filingDocs"]
        for group in ("format-files", "data-files"):
            for entry in docs.get(group, {}).get("files", []):
                items.append(
                    {
                        "name": str(entry["doc"]),
                        "type": str(entry.get("type", "")),
                        "size": entry.get("size"),
                        "url": str(entry["doc-href"]),
                    }
                )
        return items
    raise RuntimeError(
        "the Archives index payload carries neither the filing-detail "
        "shape (filingDocs) nor the directory shape"
    )


def fetch_archives(filing: dict) -> list[dict]:
    """Fetch one filing's document set from EDGAR Archives: the
    primary document plus the EX-13 exhibit where the submission
    carries one. The accession stands in the bridge's stored
    (dashed) form; the Archives directory names it undashed. The
    -index.json payload is read in either of its two shapes (the
    filing-detail shape, the directory shape as fallback) through
    the one normalization in _index_items, so the selection below
    is the standing selection over either shape's candidates."""
    accession = str(filing["accession"])
    compact = accession.replace("-", "")
    base = (
        f"https://www.sec.gov/Archives/edgar/data/"
        f"{int(filing['cik'])}/{compact}"
    )
    index = json.loads(_get(f"{base}/{accession}-index.json"))
    items = _index_items(index, base)

    def is_primary(item: dict) -> bool:
        name = str(item["name"]).lower()
        itype = str(item.get("type", ""))
        return (
            name.endswith((".htm", ".html", ".txt"))
            and not itype.startswith("EX-")
            and itype != "GRAPHIC"
            and "index" not in name
        )

    primaries = [item for item in items if is_primary(item)]
    if not primaries:
        raise RuntimeError(
            f"no primary document in the Archives index for {filing['key']}"
        )
    primary = max(primaries, key=lambda item: int(item.get("size") or 0))
    documents = [
        {
            "role": "primary",
            "name": str(primary["name"]),
            "text": _document_text(str(primary["url"])),
        }
    ]
    exhibits = [item for item in items if str(item.get("type", "")) == "EX-13"]
    if exhibits:
        exhibit = max(exhibits, key=lambda item: int(item.get("size") or 0))
        documents.append(
            {
                "role": "ex13",
                "name": str(exhibit["name"]),
                "text": _document_text(str(exhibit["url"])),
            }
        )
    return documents


def run_build(
    declaration: dict,
    source,
    fetcher,
    runs_root: Path = RUNS_HOME,
) -> dict:
    """Run one frame's index build. The frame declaration is
    written at the run's start, before any filing is fetched;
    each filing then builds or stands named as failed in the
    build ledger. Returns the ledger."""
    roster, counts = source(declaration)
    run_home = Path(runs_root) / declaration["run_id"]
    indexes_dir = run_home / "indexes"
    indexes_dir.mkdir(parents=True, exist_ok=True)
    frame = {
        "run_id": declaration["run_id"],
        "source": declaration["source"],
        "selection": declaration["selection"],
        "counts": counts,
        "form_set": declaration["form_set"],
    }
    (run_home / "frame.json").write_text(
        json.dumps(frame, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    entries = []
    for filing in roster:
        entry = {"key": filing["key"], "accession": filing["accession"]}
        try:
            documents = fetcher(filing)
            record = build_filing_index(
                filing["key"], filing["accession"], documents
            )
            address = index_address(record)
            path = indexes_dir / f"{address}.json"
            if not path.exists():
                dump_index(record, path)
            entry.update(
                status="built",
                address=address,
                token_count=sum(d["token_count"] for d in record["documents"]),
            )
        except Exception as exc:  # a failed filing stands named, never absent
            entry.update(status="failed", error=f"{type(exc).__name__}: {exc}")
        entries.append(entry)
    ledger = {
        "run_id": declaration["run_id"],
        "builder_version": BUILDER_VERSION,
        "entries": entries,
        "totals": {
            "frame": len(entries),
            "built": sum(1 for e in entries if e["status"] == "built"),
            "failed": sum(1 for e in entries if e["status"] == "failed"),
        },
    }
    (run_home / "build-ledger.json").write_text(
        json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return ledger


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build per-filing indexes for a frame declaration."
    )
    parser.add_argument("declaration", help="Path to frame-declaration.json")
    parser.add_argument(
        "--user-agent",
        default=None,
        help="SEC EDGAR User-Agent (env: SEC_USER_AGENT)",
    )
    args = parser.parse_args(argv)
    if args.user_agent:
        os.environ["SEC_USER_AGENT"] = args.user_agent
    declaration = json.loads(Path(args.declaration).read_text(encoding="utf-8"))
    ledger = run_build(declaration, register_frame_source(), fetch_archives)
    totals = ledger["totals"]
    print(
        f"{ledger['run_id']}: frame {totals['frame']}, "
        f"built {totals['built']}, failed {totals['failed']}"
    )
    return 0 if totals["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
