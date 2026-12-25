"""The classifier apparatus's own test entry.

The archived gate does not return; the apparatus carries its own
gate in this entry. Checks register here as data — name, owning
step, surface — and the runner executes the built ones, reports
the unbuilt ones by name with their owning step, and exits
nonzero on any built check's failure. An unbuilt check is never
reported as a pass. Each later step's verify names the check it
lands; when it lands, its entry here flips from NOT BUILT to a
callable and the gate grows by exactly that check.

Run: python3 -m classifier.check (from the repo root), or
python3 classifier/check.py. Fixtures for the checks stand under
classifier/tests/ and are fictional in construction.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
SCHEMA = HOME / "SCHEMA.md"
RULES = HOME / "RULES.md"

SCHEMA_SECTIONS = [
    "Filing identity and document set",
    "The per-filing index record",
    "The form record",
    "The number slot's normalization grammar",
    "The tag vocabulary",
    "The decision record",
    "Result-file form and destination",
    "The frame declaration",
    "The control set and its floors",
    "Fire-time reads",
    "The rounds ledger",
]


def check_apparatus_sections() -> list[str]:
    """Both apparatus docs stand, and the schema carries every
    section its consumers cite."""
    problems = []
    for doc in (SCHEMA, RULES):
        if not doc.is_file():
            problems.append(f"missing apparatus doc: {doc.name}")
    if problems:
        return problems
    schema_text = SCHEMA.read_text(encoding="utf-8")
    for section in SCHEMA_SECTIONS:
        if f"## " not in schema_text or section not in schema_text:
            problems.append(f"schema section not standing: {section}")
    return problems


def check_cross_references() -> list[str]:
    """Every section reference between the two docs resolves to a
    standing section of the doc it names."""
    problems = []
    schema_text = SCHEMA.read_text(encoding="utf-8")
    rules_text = RULES.read_text(encoding="utf-8")
    schema_heads = {
        int(n) for n in re.findall(r"^## (\d+)\.", schema_text, re.M)
    }
    for n in re.findall(r"classifier/SCHEMA\.md` §(\d+)", rules_text):
        if int(n) not in schema_heads:
            problems.append(f"RULES.md cites SCHEMA.md §{n}, not standing")
    for n in re.findall(r"SCHEMA\.md` §(\d+)", schema_text):
        if int(n) not in schema_heads:
            problems.append(f"SCHEMA.md cites its §{n}, not standing")
    return problems


FIXTURE_A_PRIMARY = (
    "Meridian Fictional Holdings is a fictional registrant with no "
    "operating history. The company enters into interest rate swaps "
    "to hedge its exposure to variable rate debt. The swaps had a "
    "notional amount of 500 million at December 31 2021. The company "
    "does not use foreign currency forwards."
)
FIXTURE_A_EX13 = (
    "Fictional exhibit. The company also holds equity options in a "
    "brokerage account."
)
FIXTURE_B_PRIMARY = (
    "Fictional registrant two reports the following positions.\n"
    "| Instrument | Notional |\n"
    "| --- | --- |\n"
    "| Interest rate swaps | 250 |\n"
    "| Currency forwards | 75 |\n"
    "The table above is fictional."
)


def check_fixture_index_build() -> list[str]:
    """Step 2: a fictional-fixture filing set builds per-filing
    indexes in the schema's form — postings, sentence ends, and
    section spans over each filing's own document set — and the
    restored leaf classes evaluate over a built index."""
    problems = []
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    import tempfile

    from classifier.index_builder import (
        BUILDER_VERSION,
        build_filing_index,
        dump_index,
        index_address,
        load_index,
        tokenize_alnum,
    )
    from classifier.leaves import (
        ENear,
        ENearPhrase,
        EPhrase,
        ESentenceQuery,
        EToken,
        EFTSQuery,
        LeafEvaluator,
    )

    docs_a = [
        {"role": "primary", "name": "a-primary.txt", "text": FIXTURE_A_PRIMARY},
        {"role": "ex13", "name": "a-ex13.txt", "text": FIXTURE_A_EX13},
    ]
    rec_a = build_filing_index("1000001_2021", "000100000121000001", docs_a)
    rec_b = build_filing_index(
        "1000002_2019",
        "000100000219000002",
        [{"role": "primary", "name": "b-primary.txt", "text": FIXTURE_B_PRIMARY}],
    )

    if rec_a["key"] != "1000001_2021" or rec_a["accession"] != "000100000121000001":
        problems.append("index record does not carry the filing identity")
    if rec_a["builder_version"] != BUILDER_VERSION:
        problems.append("index record does not carry the builder version")

    total_a = sum(len(tokenize_alnum(d["text"])) for d in docs_a)
    primary_a = len(tokenize_alnum(FIXTURE_A_PRIMARY))
    for doc_rec, doc in zip(rec_a["documents"], docs_a):
        if doc_rec["role"] != doc["role"] or doc_rec["name"] != doc["name"]:
            problems.append("document record does not carry role and name")
        if doc_rec["token_count"] != len(tokenize_alnum(doc["text"])):
            problems.append("document record token count is not as built")
    if sum(len(p) for p in rec_a["postings"].values()) != total_a:
        problems.append("postings do not cover the document set's stream")
    for tok, positions in rec_a["postings"].items():
        if list(positions) != sorted(positions):
            problems.append(f"postings for {tok!r} are not in stream order")
        if positions and (positions[0] < 0 or positions[-1] >= total_a):
            problems.append(f"postings for {tok!r} leave the stream")

    ends = list(rec_a["sentence_ends"])
    if not ends or ends[-1] != total_a:
        problems.append("sentence ends do not close on the stream's token count")
    if any(b <= a for a, b in zip(ends, ends[1:])):
        problems.append("sentence ends are not strictly increasing")

    spans = rec_a["section_spans"]
    if not spans:
        problems.append("the build emits no section spans")
    else:
        if spans[0]["start"] != 0 or spans[-1]["end"] != total_a:
            problems.append("section spans do not partition the stream")
        for prev, nxt in zip(spans, spans[1:]):
            if prev["end"] != nxt["start"]:
                problems.append("section spans are not contiguous")
                break
        keys = [s["section_key"] for s in spans]
        if len(keys) != len(set(keys)):
            problems.append("section keys are not unique")
        if not any(
            s["document"] == "a-ex13.txt" and s["start"] >= primary_a for s in spans
        ):
            problems.append("no section span stands in the EX-13 document")

    if index_address(rec_a) != index_address(
        build_filing_index("1000001_2021", "000100000121000001", docs_a)
    ):
        problems.append("the content address is not stable across builds")
    if index_address(rec_a) == index_address(rec_b):
        problems.append("distinct filings share a content address")
    with tempfile.TemporaryDirectory() as tmp:
        dumped = Path(tmp) / "a.json"
        dump_index(rec_a, dumped)
        if index_address(load_index(dumped)) != index_address(rec_a):
            problems.append("a dumped index does not load back to its record")

    ev_a = LeafEvaluator.from_record(rec_a, 2021)
    cases = [
        ("token present", EFTSQuery(legs=(EToken("swaps"),)), True),
        ("token absent", EFTSQuery(legs=(EToken("futures"),)), False),
        ("phrase", EFTSQuery(legs=(EPhrase("interest rate swaps"),)), True),
        ("phrase absent", EFTSQuery(legs=(EPhrase("interest rate futures"),)), False),
        ("near", EFTSQuery(legs=(ENear("swaps", "hedge", 10),)), True),
        ("near too wide", EFTSQuery(legs=(ENear("swaps", "forwards", 3),)), False),
        (
            "near phrase",
            EFTSQuery(legs=(ENearPhrase("interest rate swaps", "notional amount", 30),)),
            True,
        ),
        ("fy token", EFTSQuery(legs=(EToken("{fy}"),)), True),
        ("fy+1 token", EFTSQuery(legs=(EToken("{fy_p1}"),)), False),
        (
            "or_series",
            EFTSQuery(legs=(), or_series=("currency forwards", "equity options")),
            True,
        ),
        (
            "or_series absent",
            EFTSQuery(legs=(), or_series=("futures contracts",)),
            False,
        ),
    ]
    for name, query, want in cases:
        if ev_a.eval_query(query) is not want:
            problems.append(f"leaf evaluation disagrees on {name}")
    if ev_a.count_primary_leg(EFTSQuery(legs=(EPhrase("interest rate swaps"),))) != 1:
        problems.append("the phrase leg's count is not its occurrence count")
    if not ev_a.eval_sentence_query(
        ESentenceQuery(legs=(EToken("swaps"), EToken("hedge")))
    ):
        problems.append("sentence co-occurrence not found where the fixture puts it")
    if ev_a.eval_sentence_query(
        ESentenceQuery(legs=(EToken("swaps"), EToken("forwards")))
    ):
        problems.append("sentence co-occurrence claimed across sentences")
    if not ev_a.eval_sentence_query(
        ESentenceQuery(legs=(EToken("{fy}"), EToken("swaps")), fy_window=1)
    ):
        problems.append("the fiscal-year window does not bind within one sentence")
    pos = EFTSQuery(legs=(EToken("swaps"),))
    if not ev_a.span_subtract(pos, [EFTSQuery(legs=(EToken("forwards"),))]):
        problems.append("span subtraction removed anchors beyond its window")
    if ev_a.span_subtract(pos, [EFTSQuery(legs=(EToken("hedge"),))]):
        problems.append("span subtraction kept anchors inside its window")

    ev_b = LeafEvaluator.from_record(rec_b, 2019)
    if not ev_b.eval_query(EFTSQuery(legs=(EToken("forwards"),))):
        problems.append("the table filing's leaves do not evaluate")
    tokens_b = tokenize_alnum(FIXTURE_B_PRIMARY)
    if not any(
        "250" in tokens_b[s["start"] : s["end"]]
        and "swaps" in tokens_b[s["start"] : s["end"]]
        for s in rec_b["section_spans"]
    ):
        problems.append("no section span carries the fixture's table row")
    return problems


FIXTURE_C_PRIMARY = (
    "Fictional registrant three is named in the frame so its fetch "
    "can fail standing in the ledger; its text is never read."
)
FIXTURE_ROSTER = [
    {"key": "1000001_2021", "accession": "0001000001-21-000001",
     "cik": "1000001", "fiscal_year": 2021},
    {"key": "1000002_2019", "accession": "0001000002-19-000002",
     "cik": "1000002", "fiscal_year": 2019},
    {"key": "1000003_2020", "accession": "0001000003-20-000003",
     "cik": "1000003", "fiscal_year": 2020},
]
FIXTURE_DOCS = {
    "1000001_2021": [
        {"role": "primary", "name": "a-primary.txt", "text": FIXTURE_A_PRIMARY},
        {"role": "ex13", "name": "a-ex13.txt", "text": FIXTURE_A_EX13},
    ],
    "1000002_2019": [
        {"role": "primary", "name": "b-primary.txt", "text": FIXTURE_B_PRIMARY},
    ],
    "1000003_2020": [
        {"role": "primary", "name": "c-primary.txt", "text": FIXTURE_C_PRIMARY},
    ],
}


def _fixture_frame_source(declaration):
    from classifier.build_run import apply_selection

    frame = apply_selection(FIXTURE_ROSTER, declaration["selection"])
    counts = {
        "fixture_roster": {
            "value": len(FIXTURE_ROSTER),
            "read": "the fictional fixture roster standing in this check",
        },
        "frame_filings": {
            "value": len(frame),
            "read": "the frame declaration's selection rule applied "
            "to the fixture roster",
        },
    }
    return frame, counts


def _fixture_fetcher(filing):
    if filing["key"] == "1000003_2020":
        raise RuntimeError("fixture fetch failure")
    return FIXTURE_DOCS[filing["key"]]


def check_index_build_verify() -> list[str]:
    """Step 4: the index build's run form, exercised on fictional
    fixtures — a frame declaration produces one verified index per
    built filing under the run's home, each index verified against
    SCHEMA §2 from its filing's own texts, and a filing whose fetch
    fails stands named in the build ledger, never silently absent."""
    problems = []
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    import tempfile

    from classifier.build_run import run_build
    from classifier.index_builder import (
        BUILDER_VERSION,
        build_filing_index,
        index_address,
        load_index,
        tokenize_alnum,
    )

    declaration = {
        "run_id": "fixture-index-build-verify",
        "source": "fictional fixture roster (classifier/check.py)",
        "selection": {"kind": "keys", "keys": [f["key"] for f in FIXTURE_ROSTER]},
        "form_set": "fixture",
    }
    with tempfile.TemporaryDirectory() as tmp:
        runs_root = Path(tmp) / "runs"
        ledger = run_build(
            declaration, _fixture_frame_source, _fixture_fetcher, runs_root
        )
        run_home = runs_root / declaration["run_id"]
        frame = json.loads((run_home / "frame.json").read_text(encoding="utf-8"))
        if frame["counts"]["frame_filings"]["value"] != len(FIXTURE_ROSTER):
            problems.append("the frame's counts are not read from its source")
        if frame["selection"] != declaration["selection"]:
            problems.append("the frame declaration does not carry its selection")

        entries = {e["key"]: e for e in ledger["entries"]}
        if set(entries) != {f["key"] for f in FIXTURE_ROSTER}:
            problems.append("the build ledger does not name every frame filing")
        if ledger["totals"] != {
            "frame": len(FIXTURE_ROSTER),
            "built": len(FIXTURE_ROSTER) - 1,
            "failed": 1,
        }:
            problems.append("the build ledger's totals do not reconcile")
        failed = entries.get("1000003_2020", {})
        if failed.get("status") != "failed" or "fixture fetch failure" not in (
            failed.get("error") or ""
        ):
            problems.append("the failed filing does not stand named with its error")
        if "address" in failed:
            problems.append("the failed filing carries an index address")

        for filing in FIXTURE_ROSTER[:2]:
            key = filing["key"]
            entry = entries[key]
            if entry.get("status") != "built":
                problems.append(f"{key} did not build")
                continue
            path = run_home / "indexes" / f"{entry['address']}.json"
            if not path.is_file():
                problems.append(f"{key}'s index is not stored at its address")
                continue
            record = load_index(path)
            docs = FIXTURE_DOCS[key]
            total = sum(len(tokenize_alnum(d["text"])) for d in docs)
            positions = sorted(
                pos for ps in record["postings"].values() for pos in ps
            )
            if positions != list(range(total)):
                problems.append(f"{key}: postings do not cover the stream exactly")
            ends = list(record["sentence_ends"])
            if not ends or ends[-1] != total or any(
                b <= a for a, b in zip(ends, ends[1:])
            ):
                problems.append(f"{key}: sentence ends do not close on the stream")
            spans = record["section_spans"]
            if (
                not spans
                or spans[0]["start"] != 0
                or spans[-1]["end"] != total
                or any(a["end"] != b["start"] for a, b in zip(spans, spans[1:]))
                or len({s["section_key"] for s in spans}) != len(spans)
            ):
                problems.append(f"{key}: section spans do not partition the stream")
            rebuilt = build_filing_index(key, filing["accession"], docs)
            if index_address(rebuilt) != entry["address"]:
                problems.append(f"{key}: the content address is not stable")
            if index_address(record) != entry["address"]:
                problems.append(f"{key}: the stored record is not at its address")
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["builder_version"] = "index-builder/0"
            foreign = run_home / "indexes" / "foreign-version.json"
            foreign.write_text(json.dumps(payload), encoding="utf-8")
            try:
                load_index(foreign)
                problems.append(f"{key}: an index from another builder version loads")
            except ValueError:
                pass
            if record["builder_version"] != BUILDER_VERSION:
                problems.append(f"{key}: the record does not carry its builder version")
    return problems


# name, owning step, callable or None (None = registered, unbuilt)
CHECKS = [
    ("apparatus-sections", 1, check_apparatus_sections),
    ("apparatus-cross-references", 1, check_cross_references),
    ("fixture-index-build", 2, check_fixture_index_build),
    ("index-build-verify", 4, check_index_build_verify),
    ("core-fixture-decisions", 5, None),
]


def main() -> int:
    failed = False
    for name, step, fn in CHECKS:
        if fn is None:
            print(f"NOT BUILT  {name} (step {step})")
            continue
        problems = fn()
        if problems:
            failed = True
            for problem in problems:
                print(f"FAIL       {name}: {problem}")
        else:
            print(f"PASS       {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
