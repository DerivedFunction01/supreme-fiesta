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
    "The async job contract",
    "Hybrid live state store (SQLite) and canonical ledger (JSONL)",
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
FIXTURE_TAGGED_PRIMARY = (
    "ACME FICTIONAL HOLDINGS INC\n"
    "FORM 10-K\n"
    "\n"
    "ITEM 1. BUSINESS\n"
    "\n"
    "The company uses <B>interest rate swaps</B> and <I>foreign "
    "currency forwards</I> to manage its exposure to market risks. "
    "These instruments are described in the notes.\n"
    "\n"
    "ITEM 2. PROPERTIES\n"
    "\n"
    "The company leases its principal offices under agreements that "
    "expire in stages through the next decade."
)
FIXTURE_IXBRL_PRIMARY = (
    '<html xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">\n'
    "<head><title>Fictional Form 10-K</title>\n"
    '<style type="text/css">.hdr { font-family: Arial; }</style>\n'
    '<script type="text/javascript">var tracker = 1;</script></head>\n'
    "<body>\n"
    '<div style="display:none"><ix:header><ix:resources>'
    '<ix:context id="c1"><ix:entity><ix:identifier '
    'scheme="http://www.sec.gov/CIK">0001000005</ix:identifier>'
    "</ix:entity></ix:context>"
    '<ix:unit id="u1"><ix:measure>iso4217:USD</ix:measure></ix:unit>'
    "</ix:resources></ix:header></div>\n"
    "<p>The company enters into "
    '<ix:nonNumeric name="us-gaap:DerivativeNotionalAmount" '
    'contextRef="c1" unitRef="u1" decimals="-6">interest rate '
    "swaps</ix:nonNumeric> to hedge variable rate debt &amp; other "
    "exposures&#8212;all under master netting agreements.</p>\n"
    "<table>\n"
    '<tr><td colspan="2">December 31, 2021</td></tr>\n'
    "<tr><td>Interest rate swaps</td><td>250</td></tr>\n"
    "<tr><td>Currency forwards</td><td>75</td></tr>\n"
    "</table>\n"
    "<p>The company does not use foreign currency futures.&nbsp;"
    "See Note 4.</p>\n"
    "</body></html>\n"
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
    from classifier.sections import strip_markup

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
    rec_tagged = build_filing_index(
        "1000004_2020",
        "000100000420000004",
        [
            {
                "role": "primary",
                "name": "tagged-primary.txt",
                "text": FIXTURE_TAGGED_PRIMARY,
            }
        ],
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

    tagged_tokens = tokenize_alnum(strip_markup(FIXTURE_TAGGED_PRIMARY))
    tagged_spans = rec_tagged["section_spans"]
    if not tagged_spans:
        problems.append("the tag-stripped fixture build emits no section spans")
    else:
        if (
            tagged_spans[0]["start"] != 0
            or tagged_spans[-1]["end"] != len(tagged_tokens)
        ):
            problems.append("tag-stripped fixture spans do not partition the stream")
        for prev, nxt in zip(tagged_spans, tagged_spans[1:]):
            if prev["end"] != nxt["start"]:
                problems.append("tag-stripped fixture spans are not contiguous")
                break
        prose_at = tagged_tokens.index("uses") - 2
        if not any(s["start"] == prose_at for s in tagged_spans):
            problems.append("the tag-split block does not start at its prose")

    for plain in (FIXTURE_A_PRIMARY, FIXTURE_A_EX13, FIXTURE_B_PRIMARY):
        if strip_markup(plain) != plain:
            problems.append("the markup strip is not identity on plain text")

    rec_ix = build_filing_index(
        "1000005_2021",
        "000100000521000005",
        [
            {
                "role": "primary",
                "name": "ix-primary.htm",
                "text": FIXTURE_IXBRL_PRIMARY,
            }
        ],
    )
    ix_tokens = tokenize_alnum(strip_markup(FIXTURE_IXBRL_PRIMARY))
    ix_positions = sorted(
        pos for ps in rec_ix["postings"].values() for pos in ps
    )
    if ix_positions != list(range(len(ix_tokens))):
        problems.append("the markup build's postings are not its stripped stream")
    if not rec_ix["sentence_ends"] or rec_ix["sentence_ends"][-1] != len(ix_tokens):
        problems.append("the markup build's sentence ends do not close on its stream")
    markup_tokens = {
        "ix", "nonnumeric", "contextref", "unitref", "decimals",
        "amp", "nbsp", "8212", "tracker", "arial",
        "xmlns", "inlinexbrl", "schemaref",
    }
    leaked = markup_tokens & set(rec_ix["postings"])
    if leaked:
        problems.append(f"markup tokens enter the postings: {sorted(leaked)}")
    if "swaps" not in rec_ix["postings"] or "250" not in rec_ix["postings"]:
        problems.append("the markup build loses prose or table tokens")
    ix_spans = rec_ix["section_spans"]
    if not ix_spans:
        problems.append("the markup build emits no section spans")
    else:
        if ix_spans[0]["start"] != 0 or ix_spans[-1]["end"] != len(ix_tokens):
            problems.append("the markup build's spans do not partition its stream")
        for prev, nxt in zip(ix_spans, ix_spans[1:]):
            if prev["end"] != nxt["start"]:
                problems.append("the markup build's spans are not contiguous")
                break
        if not any(
            "250" in ix_tokens[s["start"] : s["end"]]
            and "swaps" in ix_tokens[s["start"] : s["end"]]
            for s in ix_spans
        ):
            problems.append("no section span carries the markup table's row")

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


def check_restored_parts_verdicts() -> list[str]:
    """Step 2: the restored parts' priced verdicts, transferred
    from the archived production suites (archive transfer T2) and
    re-aimed at the classifier modules — span_subtract's span
    arithmetic, the sentence-ends store and the sentence leaves,
    the dynamic fiscal-year operands in EPhrase, the section
    splitter's block partition, and sentence-scope exactness over
    a built index. The verdicts stand in
    classifier/tests/test_restored_parts_verdicts.py; this check
    runs them entire."""
    import importlib.util

    path = HOME / "tests" / "test_restored_parts_verdicts.py"
    if not path.is_file():
        return [f"missing verdict suite: {path.name}"]
    spec = importlib.util.spec_from_file_location(
        "classifier_restored_parts_verdicts", path
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.run_verdicts()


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


FIXTURE_FETCH_FILING = {
    "key": "1000001_2021",
    "accession": "0001000001-21-000001",
    "cik": "1000001",
}

FIXTURE_FETCH_TEXTS = {
    "filing-primary.htm": "Fixture primary document text.",
    "filing-ex13.htm": "Fixture EX-13 exhibit text.",
    "filing-ex13b.htm": "Fixture second EX-13 exhibit text.",
    "filing-ex13-data.htm": "Fixture data-group EX-13 exhibit text.",
    "filing-ex27.txt": "Fixture EX-27 exhibit text.",
    "filing-graphic.jpg": "Fixture graphic bytes.",
    "0001000001-21-000001-index.htm": "Fixture index page text.",
    "filing-data.xml": "Fixture financial data text.",
    "seq-one.txt": "Fixture sequence-one document text.",
    "fds.txt": "Fixture financial data schedule text.",
    "0001000002-19-000004.txt": "Fixture complete submission text.",
    "0001000002-19-000004.zip": "Fixture submission archive bytes.",
}

# One candidate set in the filing-detail shape's field form: the
# format-files group first, then the data-files group, the union
# standing as the candidate set as the classic flat listing did.
FIXTURE_FETCH_DETAIL_FILES = [
    ("format-files", {"seq": 1, "type": "10-K", "doc": "filing-primary.htm", "size": 5000}),
    ("format-files", {"seq": 2, "type": "EX-13", "doc": "filing-ex13.htm", "size": 1200}),
    ("format-files", {"seq": 3, "type": "EX-13", "doc": "filing-ex13b.htm", "size": 900}),
    ("format-files", {"seq": 4, "type": "EX-27", "doc": "filing-ex27.txt", "size": 700}),
    ("format-files", {"seq": 5, "type": "GRAPHIC", "doc": "filing-graphic.jpg", "size": 300}),
    ("format-files", {"seq": 6, "type": "", "doc": "0001000001-21-000001-index.htm", "size": 800}),
    ("data-files", {"seq": 1, "type": "EX-101.INS", "doc": "filing-data.xml", "size": 2000}),
    ("data-files", {"seq": 2, "type": "EX-13", "doc": "filing-ex13-data.htm", "size": 1500}),
]

FIXTURE_FETCH_SPECIMEN_FILING = {
    "key": "1000002_2019",
    "accession": "0001000002-19-000004",
    "cik": "1000002",
}

# The probe specimen's proportions under fictional names: the
# complete submission text file stands type-less and larger than
# the sequence-one document, and the standing max-by-size rule
# selects it as the primary — the candidate-set behaviour the
# cure's record prices rather than chooses silently.
FIXTURE_FETCH_SPECIMEN_FILES = [
    {"seq": 1, "type": "10-K", "doc": "seq-one.txt", "size": 43000},
    {"seq": 2, "type": "EX-27", "doc": "fds.txt", "size": 2000, "desc": "ARTICLE 5 FDS"},
    {"doc": "0001000002-19-000004.txt", "size": 47000, "desc": "Complete submission text file"},
    {"doc": "0001000002-19-000004.zip", "size": 27000, "desc": "Complete submission files archive"},
]


def _fixture_detail_payload(filing, grouped_files):
    compact = filing["accession"].replace("-", "")
    groups = {}
    for group, entry in grouped_files:
        entry = dict(entry)
        entry["doc-href"] = (
            f"https://www.sec.gov/Archives/edgar/data/"
            f"{int(filing['cik']):010d}/{compact}/{entry['doc']}"
        )
        groups.setdefault(group, []).append(entry)
    return {
        "filingInfo": {"type": "10-K", "accno": filing["accession"]},
        "filingDocs": {
            group: {"files": files, "count": len(files)}
            for group, files in groups.items()
        },
    }


def _fixture_directory_payload(grouped_files):
    return {
        "directory": {
            "item": [
                {
                    "name": entry["doc"],
                    "type": entry.get("type", ""),
                    "size": str(entry["size"]),
                }
                for _group, entry in grouped_files
            ]
        }
    }


def _stub_archives_get(index_payload, texts, requested):
    body = json.dumps(index_payload).encode("utf-8")

    def _get(url, user_agent=None):
        requested.append(url)
        if url.endswith("-index.json"):
            return body
        return texts[url.rsplit("/", 1)[-1]].encode("utf-8")

    return _get


def _fetch_with_payload(build_run_module, filing, payload):
    requested = []
    original = build_run_module._get
    build_run_module._get = _stub_archives_get(
        payload, FIXTURE_FETCH_TEXTS, requested
    )
    try:
        return build_run_module.fetch_archives(filing), requested
    finally:
        build_run_module._get = original


def check_index_fetch_shapes() -> list[str]:
    """Step 4: the Archives fetch reads the -index.json payload in
    either of its two shapes — the filing-detail shape (filingDocs)
    and the classic directory shape as fallback — through the one
    normalization, so the standing document selection (the primary,
    the EX-13 exhibit) is the same selection over either shape's
    candidates, each document fetched at its own URL: the entry's
    doc-href verbatim on the detail shape, the Archives base plus
    name on the directory shape. A payload in neither shape is
    refused by name."""
    problems = []
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    import classifier.build_run as build_run_module

    detail = _fixture_detail_payload(
        FIXTURE_FETCH_FILING, FIXTURE_FETCH_DETAIL_FILES
    )
    documents, requested = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_FILING, detail
    )
    selected = [(d["role"], d["name"]) for d in documents]
    if selected != [
        ("primary", "filing-primary.htm"),
        ("ex13", "filing-ex13-data.htm"),
    ]:
        problems.append(
            f"the detail shape selects {selected}, not the primary and "
            "the largest EX-13 across both file groups"
        )
    for document in documents:
        if document["text"] != FIXTURE_FETCH_TEXTS[document["name"]]:
            problems.append(
                f"{document['name']}: the fetched text is not its own"
            )
    href = (
        "https://www.sec.gov/Archives/edgar/data/0001000001/"
        "000100000121000001/filing-primary.htm"
    )
    if href not in requested:
        problems.append("the detail shape's doc-href is not fetched verbatim")

    directory = _fixture_directory_payload(FIXTURE_FETCH_DETAIL_FILES)
    fallback_documents, _ = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_FILING, directory
    )
    if fallback_documents != documents:
        problems.append(
            "the directory shape's selection differs from the detail "
            "shape's over the equivalent candidate set"
        )

    specimen = _fixture_detail_payload(
        FIXTURE_FETCH_SPECIMEN_FILING,
        [("format-files", entry) for entry in FIXTURE_FETCH_SPECIMEN_FILES],
    )
    specimen_documents, _ = _fetch_with_payload(
        build_run_module, FIXTURE_FETCH_SPECIMEN_FILING, specimen
    )
    if [(d["role"], d["name"]) for d in specimen_documents] != [
        ("primary", "0001000002-19-000004.txt")
    ]:
        problems.append(
            "the specimen-proportioned payload does not select the "
            "complete submission text file as its primary"
        )

    try:
        _fetch_with_payload(build_run_module, FIXTURE_FETCH_FILING, {})
        problems.append("a payload in neither shape is not refused")
    except RuntimeError as exc:
        if "neither" not in str(exc):
            problems.append(f"the shapeless payload's refusal is unnamed: {exc}")
    try:
        _fetch_with_payload(
            build_run_module,
            FIXTURE_FETCH_FILING,
            _fixture_directory_payload(
                [("format-files", {"type": "EX-13", "doc": "filing-ex13.htm", "size": 1200})]
            ),
        )
        problems.append("a payload with no primary is not refused")
    except RuntimeError as exc:
        if "no primary document" not in str(exc):
            problems.append(f"the primary-less refusal is unnamed: {exc}")
    return problems


_FIXTURE_ERAS = ["pre133", "fas133", "fas161", "offsetting", "asu2017"]


def _fixture_form(fid, cls, claim, leaf, tags, price=None, status="loose"):
    return {
        "id": fid,
        "class": cls,
        "era_branches": list(_FIXTURE_ERAS),
        "state_claim": claim,
        "pattern": {"form": "leaf", "leaf": leaf},
        "tags": [{"kind": k, "value": v} for k, v in tags],
        "dictionary": None,
        "slots": None,
        "specimens": [],
        "source": "the core check's fixture forms",
        "price": price or {},
        "status": status,
    }


FIXTURE_FORMS = [
    _fixture_form(
        "fixture-ir-use-swaps",
        "ir",
        "ACTIVE_YE",
        {
            "legs": [{"phrase": "interest rate swap"}, {"token": "hedge"}],
            "sentence": {},
        },
        [
            ("carriage", "ir"),
            ("state", "ACTIVE_YE"),
            ("instrument", "interest rate swap"),
        ],
    ),
    _fixture_form(
        "fixture-fx-nonuse-forwards",
        "fx",
        "EXPLICIT_NONE",
        {
            "legs": [{"phrase": "foreign currency forwards"}, {"token": "not"}],
            "sentence": {},
        },
        [
            ("carriage", "fx"),
            ("state", "EXPLICIT_NONE"),
            ("negation", "sentence"),
        ],
        price={"asu2017": {"run": "fixture-price", "dev_precision": 1.0}},
        status="adopted",
    ),
    _fixture_form(
        "fixture-gen-general-statement",
        "gen",
        "EXPLICIT_NONE",
        {
            "legs": [{"token": "not"}, {"phrase": "derivative instruments"}],
            "sentence": {},
        },
        [
            ("carriage", "gen"),
            ("state", "EXPLICIT_NONE"),
            ("negation", "sentence"),
        ],
    ),
]

FIXTURE_F1_PRIMARY = (
    "Meridian Fictional Holdings is a fictional registrant with no "
    "operating history. The company enters into interest rate swap "
    "agreements to hedge its exposure to variable rate debt. Interest "
    "rate swap agreements had a notional amount of 500 million at "
    "December 31 2021. The company does not use foreign currency "
    "forwards."
)
FIXTURE_F2_PRIMARY = (
    "In this report, the Swaps means the interest rate swap agreements "
    "listed in the notes. The company does not use derivative "
    "instruments. The company maintains operating accounts at regional "
    "banks."
)
FIXTURE_F3_PRIMARY = (
    "The treasury policy permits the use of commodity futures from "
    "time to time in managing fuel price exposure. The table reports "
    "no positions for the period."
)


def check_core_fixture_decisions() -> list[str]:
    """Step 5: the classifier core over fictional fixture filings
    of known content — a use statement deciding ACTIVE_YE with its
    span, an affirmative non-use statement deciding EXPLICIT_NONE
    on a priced form, silence over a class deciding NON_MENTION
    index-certified, a mention without a state claim standing
    UNSPLIT_MENTION, a defined-term mention not carried as a bare
    term — with control agreement priced over the fixture control
    set, and the standing form set compiling beside the fixtures."""
    problems = []
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    import json
    import tempfile

    from classifier.core import classify_filing, price_controls
    from classifier.formset import load_form_set
    from classifier.index_builder import build_filing_index

    run_id = "fixture-core-check"
    with tempfile.TemporaryDirectory() as tmp:
        forms_dir = Path(tmp) / "forms"
        forms_dir.mkdir()
        for form in FIXTURE_FORMS:
            (forms_dir / f"{form['id']}.json").write_text(
                json.dumps(form), encoding="utf-8"
            )
        form_set = load_form_set(forms_dir)

        def decide(key, accession, text):
            rec = build_filing_index(
                key, accession, [{"role": "primary", "name": "p.txt", "text": text}]
            )
            return {
                d["class"]: d for d in classify_filing(rec, form_set, run_id)
            }

        f1 = decide("1000010_2021", "000100001021000010", FIXTURE_F1_PRIMARY)
        f2 = decide("1000011_2019", "000100001119000011", FIXTURE_F2_PRIMARY)
        f3 = decide("1000012_2010", "000100001219000012", FIXTURE_F3_PRIMARY)

        if set(f1) != {"ir", "fx", "cp", "cr", "eq"}:
            problems.append("the fixture filing's decisions are not its five cells")
        ir = f1["ir"]
        if ir["state"] != "ACTIVE_YE" or ir["basis"] != "pattern-priced":
            problems.append("the use statement does not decide ACTIVE_YE")
        elif not any(
            e["form_id"] == "fixture-ir-use-swaps"
            and "interest rate swap" in e["sentence_text"]
            and e["section_key"]
            for e in ir["evidence"]
        ):
            problems.append("the ACTIVE_YE decision does not carry its span")
        fx = f1["fx"]
        if fx["state"] != "EXPLICIT_NONE":
            problems.append("the non-use statement does not decide EXPLICIT_NONE")
        elif not any(
            e["form_id"] == "fixture-fx-nonuse-forwards" for e in fx["evidence"]
        ):
            problems.append("the EXPLICIT_NONE decision cites no priced form")
        cr = f1["cr"]
        if cr["state"] != "NON_MENTION" or cr["basis"] != "index-certified":
            problems.append("silence over a class does not certify NON_MENTION")
        elif cr["evidence"] != {"lexicon": form_set.lexicon_identity("cr")}:
            problems.append("the absence does not cite its lexicon identity")
        if f1["cp"]["state"] != "UNSPLIT_MENTION" or f1["eq"]["state"] != (
            "UNSPLIT_MENTION"
        ):
            problems.append("a bare-term mention does not stand UNSPLIT_MENTION")
        if f2["ir"]["state"] != "UNSPLIT_MENTION":
            problems.append("the defined-term mention does not stand as a mention")
        for cls in ("fx", "cp", "cr", "eq"):
            if f2[cls]["state"] != "NON_MENTION":
                problems.append(
                    f"the defined term is carried as a bare term into {cls}"
                )
        gen = f2.get("gen")
        if gen is None or gen["state"] != "EXPLICIT_NONE":
            problems.append("the general statement does not land on the gen record")
        if f3["cp"]["state"] != "UNSPLIT_MENTION":
            problems.append("a mention without a state claim does not stand")
        if not any(
            e["form_id"] for e in f3["cp"]["evidence"]
        ):
            problems.append("the mention decision carries no citing form")
        if f3["cr"]["state"] != "NON_MENTION":
            problems.append("the silent class in the mention filing is not certified")
        for decisions in (f1, f2, f3):
            for d in decisions.values():
                if d["resolver"] != {
                    "run_id": run_id,
                    "form_set_version": form_set.version,
                }:
                    problems.append("a decision does not cite its resolver")
        controls = {
            ("1000010_2021", "ir"): "ACTIVE_YE",
            ("1000010_2021", "fx"): "EXPLICIT_NONE",
            ("1000010_2021", "cr"): "NON_MENTION",
            ("1000012_2010", "cp"): "UNSPLIT_MENTION",
            ("1000012_2010", "cr"): "NON_MENTION",
        }
        priced = price_controls(
            [d for decisions in (f1, f3) for d in decisions.values()], controls
        )
        for cls, slot in priced.items():
            if slot["agreement"] != 1.0 or slot["certifying_disagreements"] != 0:
                problems.append(f"control agreement is not clean for {cls}")
        fabricated = price_controls(
            [
                {
                    "key": "1000012_2010",
                    "accession": "000100001219000012",
                    "class": "eq",
                    "state": "NON_MENTION",
                }
            ],
            {("1000012_2010", "eq"): "ACTIVE_YE"},
        )
        if fabricated["eq"]["certifying_disagreements"] != 1:
            problems.append("a certifying-direction disagreement is not priced")

        era_forms = [
            dict(FIXTURE_FORMS[0], era_branches=["fas161"]),
            *FIXTURE_FORMS[1:],
        ]
        era_dir = Path(tmp) / "era-forms"
        era_dir.mkdir()
        for form in era_forms:
            (era_dir / f"{form['id']}.json").write_text(
                json.dumps(form), encoding="utf-8"
            )
        era_set = load_form_set(era_dir)
        rec = build_filing_index(
            "1000010_2021",
            "000100001021000010",
            [{"role": "primary", "name": "p.txt", "text": FIXTURE_F1_PRIMARY}],
        )
        gated = {d["class"]: d for d in classify_filing(rec, era_set, run_id)}
        if gated["ir"]["state"] == "ACTIVE_YE":
            problems.append("a form admitted in another era decides this filing")

    standing = load_form_set(HOME / "forms")
    if standing.version != load_form_set(HOME / "forms").version:
        problems.append("the standing form set's version is not stable")
    if standing.version == form_set.version:
        problems.append("the fixture and standing form sets share a version")
    for form in standing.forms:
        if not form.disposition:
            problems.append(f"standing form {form.id} carries no disposition")
        if form.state_claim == "NON_MENTION":
            problems.append(f"standing form {form.id} claims NON_MENTION")
    for cls, entries in standing.lexicons.items():
        if not entries:
            problems.append(f"the standing {cls} lexicon compiles empty")
        for entry in entries:
            if not entry.sources:
                problems.append(f"a standing {cls} lexicon entry cites no source")
    return problems


def check_rounds_ledger_schema() -> list[str]:
    """Step 6: the rounds ledger stands in SCHEMA §11's form — the
    standing ledger file validates; a fictional-fixture entry
    validates and appends to a fixture ledger; a malformed entry
    is refused by name, on validation and on append; a fixture
    round prices to its hand-computed values under the standing
    split and campaign counting; the round's misses populate the
    FN bucket census skeleton (classified where the round carries
    a classification, unclassified otherwise); and an entry whose
    error buckets do not reconcile with its prices — fn_buckets
    empty against false negatives standing, or sums off at any
    grain — is refused by name, on validation and on append."""
    import tempfile

    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    from classifier.rounds_ledger import (
        DEFAULT_LEDGER_PATH,
        append_entry,
        dev_oos_split,
        price_round,
        validate_entry,
        validate_ledger_file,
    )

    problems = validate_ledger_file(DEFAULT_LEDGER_PATH)

    if dev_oos_split("1000001_1998") != "oos":
        problems.append("the standing split misplaces 1000001_1998")
    if dev_oos_split("1000002_2005") != "dev":
        problems.append("the standing split misplaces 1000002_2005")

    gold = {
        ("1000001_1998", "ir"): "ACTIVE_YE",
        ("1000001_1998", "fx"): "INACTIVE",
        ("1000002_2005", "ir"): "EXITED_YE",
        ("1000002_2005", "fx"): "ACTIVE_YE",
        ("1000003_2015", "cp"): "NON_MENTION",
        ("1000004_2021", "eq"): "ACTIVE_YE",
        ("1000005_1998", "ir"): "INACTIVE",
    }
    decisions = [
        {"key": "1000001_1998", "class": "ir", "state": "ACTIVE_YE"},
        {"key": "1000001_1998", "class": "fx", "state": "ACTIVE_YE"},
        {"key": "1000002_2005", "class": "fx", "state": "NON_MENTION"},
        {"key": "1000003_2015", "class": "cp", "state": "ACTIVE_YE"},
        {"key": "1000004_2021", "class": "eq", "state": "EXITED_YE"},
        {"key": "1000005_1998", "class": "ir", "state": "NON_MENTION"},
        {"key": "1000003_2015", "class": "cr", "state": "ACTIVE_YE"},
        {"key": "1000001_1998", "class": "gen", "state": "EXPLICIT_NONE"},
    ]
    controls_in = {
        ("1000001_1998", "ir"): "ACTIVE_YE",
        ("1000001_1998", "fx"): "ACTIVE_YE",
        ("1000002_2005", "fx"): "EXITED_YE",
    }
    priced = price_round(decisions, gold, controls_in)
    expected_prices = {
        "ir": {
            "pre133": {"oos": {"precision": 1.0, "recall": 1.0, "tp": 1, "fp": 0, "fn": 0}},
            "fas133": {"dev": {"precision": None, "recall": 0.0, "tp": 0, "fp": 0, "fn": 1}},
        },
        "fx": {
            "pre133": {"oos": {"precision": 0.0, "recall": None, "tp": 0, "fp": 1, "fn": 0}},
            "fas133": {"dev": {"precision": None, "recall": 0.0, "tp": 0, "fp": 0, "fn": 1}},
        },
        "cp": {"offsetting": {"dev": {"precision": 0.0, "recall": None, "tp": 0, "fp": 1, "fn": 0}}},
        "cr": {"offsetting": {"dev": {"precision": 0.0, "recall": None, "tp": 0, "fp": 1, "fn": 0}}},
        "eq": {"asu2017": {"dev": {"precision": 1.0, "recall": 1.0, "tp": 1, "fp": 0, "fn": 0}}},
    }
    if priced["prices"] != expected_prices:
        problems.append(f"the fixture round prices off its hand-computed values: {priced['prices']}")
    if priced["counts"] != {"decided_cells": 7, "gen_records": 1}:
        problems.append(f"the fixture round's counts do not reconcile: {priced['counts']}")
    if priced["controls"].get("ir") != {
        "agreed": 1, "total": 1, "certifying_disagreements": 0, "agreement": 1.0,
    }:
        problems.append(f"the fixture round's ir controls misprice: {priced['controls'].get('ir')}")
    if priced["controls"].get("fx") != {
        "agreed": 1, "total": 2, "certifying_disagreements": 1, "agreement": 0.5,
    }:
        problems.append(f"the fixture round's fx controls misprice: {priced['controls'].get('fx')}")

    try:
        price_round([{"key": "1000001_1998", "class": "zz", "state": "ACTIVE_YE"}], gold)
        problems.append("a decision record with an unknown class prices silently")
    except ValueError:
        pass

    entry = {
        "round_id": "fixture-round",
        "frame": {
            "run_id": "fixture-round",
            "source": "the fictional fixture roster standing in this check",
            "selection": "every fixture filing",
            "counts": {"filings": {"value": 5, "read": "the fixture roster"}},
            "form_set": "fixture-form-set",
        },
        "prices": priced["prices"],
        "controls": priced["controls"],
        "errors": {
            "fp_buckets": {
                "fx": {"pre133": {"false_friend_prose": 1}},
                "cp": {"offsetting": {"carriage_error": 1}},
                "cr": {"offsetting": {"scope_error": 1}},
            },
            "fn_buckets": {
                "ir": {"fas133": {"vocabulary_gap": 1}},
                "fx": {"fas133": {"scope_miss": 1}},
            },
        },
        "fold_ins": [],
        "dispositions": [],
    }
    entry_problems = validate_entry(entry)
    if entry_problems:
        problems.append(f"the fixture entry does not validate: {entry_problems}")

    from classifier.rounds_ledger import UNCLASSIFIED_FN_BUCKET, fn_census

    expected_skeleton = {
        "fx": {"fas133": {UNCLASSIFIED_FN_BUCKET: 1}},
        "ir": {"fas133": {UNCLASSIFIED_FN_BUCKET: 1}},
    }
    if fn_census(decisions, gold) != expected_skeleton:
        problems.append(
            f"the fixture round's FN census skeleton is off: {fn_census(decisions, gold)}"
        )
    if priced["fn_census"] != expected_skeleton:
        problems.append("price_round does not emit the FN census skeleton")
    classified = fn_census(decisions, gold, {("1000002_2005", "ir"): "vocabulary_gap"})
    if classified.get("ir", {}).get("fas133") != {"vocabulary_gap": 1}:
        problems.append(f"a classified miss does not take its bucket: {classified}")
    try:
        fn_census(decisions, gold, {("1000002_2005", "ir"): "not_a_bucket"})
        problems.append("an FN classification naming an unnamed bucket prices silently")
    except ValueError:
        pass

    unpopulated = dict(
        entry,
        errors={"fp_buckets": entry["errors"]["fp_buckets"], "fn_buckets": {}},
    )
    if not any("fn_buckets" in p for p in validate_entry(unpopulated)):
        problems.append(
            "an entry with false negatives standing and fn_buckets empty is not refused"
        )
    mismatched = dict(
        entry,
        errors={
            "fp_buckets": entry["errors"]["fp_buckets"],
            "fn_buckets": {"ir": {"fas133": {"vocabulary_gap": 5}}},
        },
    )
    if not any("fn_buckets" in p for p in validate_entry(mismatched)):
        problems.append(
            "an entry whose fn_buckets do not reconcile with its prices is not refused"
        )

    malformed = {k: v for k, v in entry.items() if k != "prices"}
    if "missing required key: prices" not in validate_entry(malformed):
        problems.append("a malformed entry is not refused by name")
    bad_bucket = dict(entry, errors={"fp_buckets": {"not_a_bucket": 1}})
    if not any("not_a_bucket" in p for p in validate_entry(bad_bucket)):
        problems.append("an unnamed error bucket is not refused by name")

    with tempfile.TemporaryDirectory() as tmp:
        ledger = Path(tmp) / "ledger.jsonl"
        append_entry(entry, ledger)
        if validate_ledger_file(ledger):
            problems.append("the appended fixture ledger does not validate")
        try:
            append_entry(malformed, ledger)
            problems.append("a malformed entry appends without refusal")
        except ValueError:
            pass
        try:
            append_entry(unpopulated, ledger)
            problems.append("an unpopulated-FN entry appends without refusal")
        except ValueError:
            pass
        try:
            append_entry(entry, ledger)
            problems.append(
                "an entry whose round_id already stands appends without refusal"
            )
        except ValueError:
            pass
        dup = Path(tmp) / "dup.jsonl"
        dup.write_text(
            json.dumps(entry) + "\n" + json.dumps(entry) + "\n",
            encoding="utf-8",
        )
        if not any(
            "duplicate round_id" in p for p in validate_ledger_file(dup)
        ):
            problems.append(
                "a ledger carrying a duplicate round_id is not refused by name"
            )
    return problems


def _census_source_buckets(census) -> dict | None:
    """Resolve census.json's records_by_source keys to their roles.

    The census's buckets are coarse provenance classes; a form
    record's source field names the specific object it was drawn
    from, so the by-source join is a classification of the record's
    own string, stated once here: a battery/ or defs/ path opens
    its bucket; the register's read evidence and the §1 carriage
    record are the non-use seeds; a 6m mined construction names
    itself; a prose-type construction names itself; a production
    face rule inventory source names itself; any other
    generator2 source is a family, 6j, or 6k record. The bucket
    keys themselves are read from the census, never restated.
    """
    keys = list((census.get("records_by_source") or {}).keys())
    roles = {}
    for key in keys:
        if key.startswith("battery"):
            roles["battery"] = key
        elif "6m mined" in key:
            roles["mined"] = key
        elif "prose-type-only" in key:
            roles["prose"] = key
        elif key.startswith("defs/"):
            roles["defs"] = key
        elif "non-use" in key:
            roles["nonuse"] = key
        elif key.startswith("production face"):
            roles["production"] = key
        else:
            roles["families"] = key
    if len(roles) != 7 or len(set(roles.values())) != 7:
        return None
    return roles


def _census_source_bucket(source, roles) -> str | None:
    text = str(source)
    if text.startswith("battery/"):
        return roles["battery"]
    if text.startswith("defs/"):
        return roles["defs"]
    if text.startswith("the register's read evidence") or text.startswith(
        "docs/STRATEGY-SPEC.md"
    ):
        return roles["nonuse"]
    if "6m mined" in text:
        return roles["mined"]
    if "prose-type" in text:
        return roles["prose"]
    if text.startswith("production face rule inventory"):
        return roles["production"]
    if text.startswith("generator2"):
        return roles["families"]
    return None


def check_forms_census_parity() -> list[str]:
    """Step 3: the standing form records reconcile against the
    census record — every record accounted in census.json's counts
    by class, by claim, and by source; every exclusion named in
    both the census array and the per-class exclusion files, with
    its ground; no record standing outside the census. A record's
    id is its filename, the join the census was struck on."""
    from collections import Counter

    problems = []
    forms_dir = HOME / "forms"
    census_path = forms_dir / "census.json"
    if not census_path.is_file():
        return ["missing classifier/forms/census.json"]
    census = json.loads(census_path.read_text(encoding="utf-8"))

    records = []
    for path in sorted(forms_dir.glob("*.json")):
        if path.name == "census.json" or path.name.startswith(
            "census-exclusions"
        ):
            continue
        rec = json.loads(path.read_text(encoding="utf-8"))
        records.append(rec)
        if rec.get("id") != path.stem:
            problems.append(
                f"form record {path.name} carries id {rec.get('id')}"
            )
        if str(rec.get("state_claim")) == "NON_MENTION":
            problems.append(f"form {rec.get('id')} claims NON_MENTION")

    if census.get("records_total") != len(records):
        problems.append(
            f"census records_total={census.get('records_total')} "
            f"!= live {len(records)}"
        )
    by_class = Counter(str(rec.get("class")) for rec in records)
    if dict(census.get("records_by_class") or {}) != dict(by_class):
        problems.append(
            f"census records_by_class={census.get('records_by_class')} "
            f"!= live {dict(by_class)}"
        )
    by_claim = Counter(str(rec.get("state_claim")) for rec in records)
    if dict(census.get("records_by_claim") or {}) != dict(by_claim):
        problems.append(
            f"census records_by_claim={census.get('records_by_claim')} "
            f"!= live {dict(by_claim)}"
        )

    roles = _census_source_buckets(census)
    if roles is None:
        problems.append(
            "census records_by_source does not resolve to its seven buckets"
        )
    else:
        by_source = Counter()
        for rec in records:
            bucket = _census_source_bucket(rec.get("source"), roles)
            if bucket is None:
                problems.append(
                    f"form {rec.get('id')} source "
                    f"{rec.get('source')!r} classifies into no census bucket"
                )
            else:
                by_source[bucket] += 1
        if dict(census.get("records_by_source") or {}) != dict(by_source):
            problems.append(
                f"census records_by_source={census.get('records_by_source')} "
                f"!= live {dict(by_source)}"
            )

    census_items = set()
    for entry in census.get("exclusions") or []:
        item = str(entry.get("item") or "").strip()
        if not item or not str(entry.get("ground") or "").strip():
            problems.append("a census exclusion carries no item or no ground")
        census_items.add(item)
    file_items = set()
    for path in sorted(forms_dir.glob("census-exclusions-*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")):
            item = str(entry.get("item") or "").strip()
            if not item or not str(entry.get("ground") or "").strip():
                problems.append(
                    f"an exclusion in {path.name} carries no item or no ground"
                )
            file_items.add(item)
    for item in sorted(file_items - census_items):
        problems.append(
            f"exclusion {item} stands in the per-class files "
            "but not in census.json"
        )
    for item in sorted(census_items - file_items):
        problems.append(
            f"exclusion {item} stands in census.json "
            "but not in the per-class files"
        )
    return problems


def check_jobs_contract() -> list[str]:
    """Step 6: the async job contract stands in SCHEMA §12's form —
    a probe's identity derives from its snapshot and frame
    (idempotent resolution, no collisions across any single input's
    change); the contract module names no execution backend; the
    local subprocess binding carries a fixture probe through
    submit, poll, and collect entire, proving the contract
    satisfiable with no job machinery; the output manifest binds
    the collected outputs by digest (a tampered output and an
    unlisted result file are each refused by name); the stale
    checker refuses a result whose snapshot moved, by name, with
    its disposition in form; this side's venue binding translates
    the contract manifest into its own form against a fixture
    executable; and the ledger's job provenance block validates
    both ways — present in form, absent standing, malformed
    refused by name; and the batch pricing mode prices a fixture
    batch in one combined evaluation — per-leaf marginals equal
    to the leaves' standalone prices, an overlapping pair in the
    conflict set with its non-additivity priced, the lexicon
    channel moving a claim-free cell while the batch certifies
    nothing, and the batch identity binding the frozen manifest
    (a post-freeze edit moving the batch id, a candidate
    colliding with the baseline refused by name)."""
    import tempfile
    import time

    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    from classifier.jobs.contract import (
        check_stale,
        frame_hash,
        job_id_for,
        resolve_job,
        snapshot_block,
        validate_output_manifest,
    )
    from classifier.jobs.runner import (
        LocalSubprocessBackend,
        VenueRunnerBackend,
        collect,
        form_manifest,
        poll,
        submit,
    )
    from classifier.rounds_ledger import validate_entry

    problems = []

    contract_text = (HOME / "jobs" / "contract.py").read_text(encoding="utf-8")
    if "venue" in contract_text.lower():
        problems.append("the contract module names an execution backend")

    snapshot = snapshot_block("fixtureparent0001", "fixture-set-v1", "index-builder/1")
    declaration = {
        "run_id": "author-chosen-name",
        "source": "the fictional fixture roster standing in this check",
        "selection": {"kind": "keys", "keys": ["1000001_1998"]},
        "counts": {"frame_filings": {"value": 1, "read": "the fixture roster"}},
        "form_set": "fixture-set-v1",
    }
    job_id = job_id_for("probe", snapshot, declaration)
    if job_id != job_id_for("probe", snapshot, dict(declaration, run_id="other")):
        problems.append("the frame hash binds the author-chosen run_id")
    variants = [
        snapshot_block("fixtureparent0002", "fixture-set-v1", "index-builder/1"),
        snapshot_block("fixtureparent0001", "fixture-set-v2", "index-builder/1"),
        snapshot_block("fixtureparent0001", "fixture-set-v1", "index-builder/2"),
    ]
    for variant in variants:
        if job_id_for("probe", variant, declaration) == job_id:
            problems.append("a snapshot change does not move the job identity")
    moved_frame = dict(declaration, selection={"kind": "keys", "keys": ["1000002_2005"]})
    if job_id_for("probe", snapshot, moved_frame) == job_id:
        problems.append("a frame change does not move the job identity")
    if frame_hash(declaration) == frame_hash(moved_frame):
        problems.append("the frame hash does not bind the frame's content")

    entry_script = (
        "import json\n"
        "frame = {'run_id': 'fixture', 'form_set': 'fixture-set-v1'}\n"
        "open('frame.json', 'w').write(json.dumps(frame))\n"
        "decisions = [\n"
        "    {'key': '1000001_1998', 'class': 'ir', 'state': 'ACTIVE_YE'},\n"
        "    {'key': '1000001_1998', 'class': 'fx', 'state': 'NON_MENTION'},\n"
        "]\n"
        "open('result-0.json', 'w').write(json.dumps(decisions))\n"
        "ledger = {'run_id': 'fixture', 'entries': [], 'totals': {}}\n"
        "open('build-ledger.json', 'w').write(json.dumps(ledger))\n"
    )
    fire = {
        "entry": [sys.executable, "-c", entry_script],
        "outputs": ["result-0.json"],
        "bounds": {"timeout_s": {"value": 60, "read": "the fixture fire"}},
    }
    with tempfile.TemporaryDirectory() as tmp:
        runs_root = Path(tmp) / "runs"
        backend = LocalSubprocessBackend()
        job = submit(
            "probe", snapshot, declaration, fire, backend,
            runs_root=runs_root, stamp="2026-01-01T00:00:00Z",
        )
        if job["job_id"] != job_id or not job["run_id"]:
            problems.append("the local binding's submit misresolves the job")
        again = submit(
            "probe", snapshot, declaration, fire, backend,
            runs_root=runs_root, stamp="2026-01-01T00:00:00Z",
        )
        if not again.get("standing") or again["run_id"] != job["run_id"]:
            problems.append("a re-submission does not return the standing job")
        state = None
        for _ in range(100):
            state = poll(job, backend, runs_root=runs_root)["state"]
            if state == "completed":
                break
            time.sleep(0.1)
        if state != "completed":
            problems.append(f"the fixture probe does not complete: {state}")
        home = runs_root / job_id
        standing = {
            "standing_form_set_version": "fixture-set-v1",
            "active_tip": "fixtureparent0001",
            "declared_frame_hash": frame_hash(declaration),
        }
        collected = collect(
            job, backend, runs_root=runs_root, standing=standing,
            stamp="2026-01-01T00:01:00Z",
        )
        if collected["accounting"]["totals"] != {"result_files": 1, "decisions": 2}:
            problems.append(
                f"the collected accounting does not reconcile: "
                f"{collected['accounting']['totals']}"
            )
        if collected["stale_check"]["stale"]:
            problems.append("a fresh result reads stale against its own snapshot")
        if validate_output_manifest(home):
            problems.append("the collected run home's manifest does not verify")
        block = collected["job"]
        if block["job_id"] != job_id or block["run_id"] != job["run_id"]:
            problems.append("the collected job block misnames the run")

        stale = check_stale(
            collected["manifest"],
            standing_form_set_version="fixture-set-v2",
            active_tip="fixtureparent0001",
            declared_frame_hash=frame_hash(declaration),
        )
        if (
            not stale["stale"]
            or not stale["mismatches"]
            or stale["mismatches"][0]["field"] != "form_set_version"
        ):
            problems.append("a moved form set is not refused stale by name")
        if (stale.get("disposition") or {}).get("kind") != "stale_result_refused":
            problems.append("the stale refusal carries no disposition in form")

        result_path = home / "result-0.json"
        result_path.write_text("[]", encoding="utf-8")
        if not any("result-0.json" in p for p in validate_output_manifest(home)):
            problems.append("a tampered output is not refused by name")
        (home / "result-9.json").write_text("[]", encoding="utf-8")
        if not any("result-9.json" in p for p in validate_output_manifest(home)):
            problems.append("an unlisted result file is not refused by name")

        fake_bin = Path(tmp) / "venue-run"
        fake_bin.write_text(
            "#!/bin/sh\n"
            "if [ \"$1\" = \"--daemonize\" ]; then echo fixture-run-1; exit 0; fi\n"
            "if [ \"$1\" = \"--poll\" ]; then "
            "echo '{\"state\": \"completed\"}'; exit 0; fi\n"
            "exit 1\n",
            encoding="utf-8",
        )
        fake_bin.chmod(0o755)
        binding = {
            "caller": "fixture", "venue": "fixture", "target": "fixture",
            "shape": "fixture", "script": "run.sh", "uploads": [],
            "footprint": {"workers": 1}, "timeout_s": 60,
            "heartbeat": "heartbeat.json", "progress": {"mode": "outputs"},
            "checkpoint_pull_seconds": 30,
        }
        venue_backend = VenueRunnerBackend(binding, venue_run_bin=str(fake_bin))
        venue_job = submit(
            "probe", snapshot, moved_frame,
            {"entry": "run.sh", "outputs": ["result-0.json"], "bounds": {}},
            venue_backend, runs_root=runs_root, stamp="2026-01-01T00:00:00Z",
        )
        if venue_job["run_id"] != "fixture-run-1":
            problems.append("the venue binding's submit returns no run identity")
        venue_manifest = json.loads(
            (runs_root / venue_job["job_id"] / "venue-manifest.json").read_text(
                encoding="utf-8"
            )
        )
        if venue_manifest["name"] != venue_job["job_id"]:
            problems.append("the venue manifest does not carry the job identity")
        if "output-manifest.json" not in venue_manifest["outputs"]:
            problems.append("the venue manifest omits the output manifest")
        if poll(venue_job, venue_backend, runs_root=runs_root)["state"] != "completed":
            problems.append("the venue binding's poll does not map the record")
        manifest = form_manifest(venue_job, {"entry": "run.sh", "outputs": [], "bounds": {}})
        if manifest["job_id"] != venue_job["job_id"]:
            problems.append("the contract manifest misnames the job")

    entry = {
        "round_id": "fixture-round",
        "frame": {
            "run_id": "fixture-round",
            "source": "the fictional fixture roster standing in this check",
            "selection": "every fixture filing",
            "counts": {"filings": {"value": 5, "read": "the fixture roster"}},
            "form_set": "fixture-form-set",
        },
        "prices": {},
        "controls": {},
        "errors": {},
        "fold_ins": [],
        "dispositions": [],
    }
    if validate_entry(entry):
        problems.append("a fixture entry without a job block does not validate")
    with_job = dict(entry, job={
        "job_id": job_id,
        "run_id": "fixture-run-1",
        "parent_commit": "fixtureparent0001",
        "form_set_version": "fixture-set-v1",
        "submitted_at": "2026-01-01T00:00:00Z",
        "completed_at": "2026-01-01T00:01:00Z",
    })
    if validate_entry(with_job):
        problems.append(
            f"a fixture entry with a job block in form does not validate: "
            f"{validate_entry(with_job)}"
        )
    bad_job = dict(entry, job={
        "job_id": job_id,
        "run_id": 7,
        "parent_commit": "fixtureparent0001",
        "submitted_at": None,
        "completed_at": None,
    })
    bad_problems = validate_entry(bad_job)
    if not any("job.run_id" in p for p in bad_problems):
        problems.append("a job block with a non-string run identity is not refused")
    if not any("job missing key: form_set_version" in p for p in bad_problems):
        problems.append("a job block missing its form-set version is not refused")

    # -- the batch pricing mode (§12): a baseline and a candidate
    # batch priced in one combined evaluation per filing, with
    # per-leaf marginals equal to the leaves' standalone prices,
    # an overlapping pair landing in the conflict set with its
    # non-additivity priced, the lexicon channel moving a
    # claim-free cell while the batch certifies nothing, and the
    # batch identity binding the frozen manifest.
    from classifier.core import classify_filing
    from classifier.formset import compile_form_set
    from classifier.index_builder import build_filing_index
    from classifier.jobs.batch_pricing import (
        candidate_batch_id,
        form_batch_job,
        freeze_manifest,
        run_batch,
    )
    from classifier.rounds_ledger import price_round as _price_round

    def _batch_form(fid, cls, claim, phrase, instrument):
        return {
            "id": fid,
            "class": cls,
            "era_branches": list(_FIXTURE_ERAS),
            "state_claim": claim,
            "pattern": {
                "form": "leaf",
                "leaf": {"legs": [{"phrase": phrase}], "or_series": []},
            },
            "tags": [
                {"kind": "instrument", "value": instrument},
                {"kind": "state", "value": claim},
            ],
            "dictionary": None,
            "slots": None,
            "specimens": [],
            "source": "the jobs check's batch fixture forms",
            "price": {},
            "status": "loose",
        }

    batch_baseline = [
        _batch_form(
            "batch-base-ir-swaps", "ir", "ACTIVE_YE",
            "interest rate swap", "interest rate swap",
        )
    ]
    batch_candidates = [
        _batch_form(
            "batch-cand-fx-forwards", "fx", "ACTIVE_YE",
            "foreign currency forwards", "foreign currency forwards",
        ),
        _batch_form(
            "batch-cand-ir-notional", "ir", "ACTIVE_YE",
            "notional amount", "notional amount",
        ),
        _batch_form(
            "batch-cand-ir-options", "ir", "ACTIVE_YE",
            "currency option", "currency option",
        ),
        _batch_form(
            "batch-cand-gen-portfolio", "gen", "EXPLICIT_NONE",
            "intergalactic treasury notes", "swaps portfolio",
        ),
    ]
    batch_texts = {
        "1000020_2021": (
            "The company enters into interest rate swap agreements "
            "to hedge variable rate debt."
        ),
        "1000021_2019": (
            "The company enters into foreign currency forwards to "
            "manage transaction exposure."
        ),
        "1000022_1998": (
            "The company holds currency option contracts and reports "
            "a notional amount of 40 million."
        ),
        "1000023_2020": "The company reviews its swaps portfolio quarterly.",
    }
    batch_records = [
        build_filing_index(
            key,
            "000" + key.replace("_", "") + "000001",
            [{"role": "primary", "name": "p.txt", "text": text}],
        )
        for key, text in batch_texts.items()
    ]
    batch_gold = {
        ("1000020_2021", "ir"): "ACTIVE_YE",
        ("1000021_2019", "fx"): "ACTIVE_YE",
        ("1000022_1998", "ir"): "ACTIVE_YE",
        ("1000023_2020", "ir"): "NON_MENTION",
    }
    batch_run_id = "fixture-batch-check"
    report = run_batch(
        batch_records, batch_baseline, batch_candidates, batch_gold, batch_run_id
    )
    leaves = {leaf["form_id"]: leaf for leaf in report["leaves"]}

    def _marginal_total(leaf, field):
        return sum(
            cell[field]
            for eras in leaf["marginal"].values()
            for splits in eras.values()
            for cell in splits.values()
        )

    def _price_diff(base_prices, side_prices):
        diff = {}
        for cls in set(base_prices) | set(side_prices):
            eras = set(base_prices.get(cls, {})) | set(side_prices.get(cls, {}))
            for era in eras:
                for split in ("dev", "oos"):
                    base_cell = (
                        base_prices.get(cls, {}).get(era, {}).get(split, {})
                    )
                    side_cell = (
                        side_prices.get(cls, {}).get(era, {}).get(split, {})
                    )
                    cell = {
                        f: side_cell.get(f, 0) - base_cell.get(f, 0)
                        for f in ("tp", "fp", "fn")
                    }
                    if any(cell.values()):
                        diff[(cls, era, split)] = cell
        return diff

    def _marginal_cells(leaf):
        cells = {}
        for cls, eras in leaf["marginal"].items():
            for era, splits in eras.items():
                for split, cell in splits.items():
                    if any(cell.values()):
                        cells[(cls, era, split)] = cell
        return cells

    base_set = compile_form_set(batch_baseline)
    base_decisions = [
        d
        for rec in batch_records
        for d in classify_filing(rec, base_set, batch_run_id)
    ]
    base_prices = _price_round(base_decisions, batch_gold)["prices"]
    if report["baseline"]["prices"] != base_prices:
        problems.append("the batch's baseline price is not the standalone price")
    for fid in ("batch-cand-fx-forwards", "batch-cand-ir-options"):
        record = next(c for c in batch_candidates if c["id"] == fid)
        side_set = compile_form_set([*batch_baseline, record])
        side_decisions = [
            d
            for rec in batch_records
            for d in classify_filing(rec, side_set, batch_run_id)
        ]
        standalone = _price_diff(
            base_prices, _price_round(side_decisions, batch_gold)["prices"]
        )
        if _marginal_cells(leaves[fid]) != standalone:
            problems.append(
                f"the batch marginal for {fid} is not its standalone price"
            )
    fx_leaf = leaves["batch-cand-fx-forwards"]
    if (
        _marginal_total(fx_leaf, "tp") != 1
        or _marginal_total(fx_leaf, "fn") != -1
        or _marginal_total(fx_leaf, "fp") != 0
    ):
        problems.append("the independent leaf's marginal is not its flip")
    if [
        (c["key"], c["class"]) for c in fx_leaf["flipped_cells"]
    ] != [("1000021_2019", "fx")]:
        problems.append("the independent leaf's flipped cell is not its claim")

    options_leaf = leaves["batch-cand-ir-options"]
    notional_leaf = leaves["batch-cand-ir-notional"]
    for leaf in (options_leaf, notional_leaf):
        if [
            (c["key"], c["class"]) for c in leaf["flipped_cells"]
        ] != [("1000022_1998", "ir")]:
            problems.append("a conflicted leaf's flipped cell is not the shared claim")
    if len(report["conflict_set"]) != 1:
        problems.append("the batch's conflict set does not name the shared claim")
    else:
        conflict = report["conflict_set"][0]
        if set(conflict["leaves"]) != {
            "batch-cand-ir-options",
            "batch-cand-ir-notional",
        } or conflict["cells"] != [{"key": "1000022_1998", "class": "ir"}]:
            problems.append("the conflict set names the wrong pair or cell")
    joint_set = compile_form_set(
        [
            *batch_baseline,
            next(c for c in batch_candidates if c["id"] == "batch-cand-ir-options"),
            next(c for c in batch_candidates if c["id"] == "batch-cand-ir-notional"),
        ]
    )
    joint_decisions = [
        d
        for rec in batch_records
        for d in classify_filing(rec, joint_set, batch_run_id)
    ]
    joint = _price_diff(
        base_prices, _price_round(joint_decisions, batch_gold)["prices"]
    )
    joint_tp = sum(cell["tp"] for cell in joint.values())
    marginal_tp = _marginal_total(options_leaf, "tp") + _marginal_total(
        notional_leaf, "tp"
    )
    if joint_tp != 1 or marginal_tp != 2:
        problems.append(
            "the conflicted pair's marginals sum past its joint price unnamed"
        )
    if not report["additivity"]:
        problems.append("the batch result does not state its additivity bound")

    record_d = next(r for r in batch_records if r["key"] == "1000023_2020")
    combined_set = compile_form_set([*batch_baseline, *batch_candidates])
    alone = {d["class"]: d for d in classify_filing(record_d, base_set, batch_run_id)}
    combined = {
        d["class"]: d for d in classify_filing(record_d, combined_set, batch_run_id)
    }
    if (
        alone["ir"]["state"] != "UNSPLIT_MENTION"
        or combined["ir"]["state"] != "NON_MENTION"
    ):
        problems.append("the lexicon channel does not move the claim-free cell")
    gen_leaf = leaves["batch-cand-gen-portfolio"]
    if any(
        _marginal_total(gen_leaf, field) for field in ("tp", "fp", "fn")
    ) or gen_leaf["flipped_cells"]:
        problems.append("the lexicon-channel leaf prices a claim it does not make")
    if any(
        c["key"] == "1000023_2020"
        for leaf in leaves.values()
        for c in leaf["flipped_cells"]
    ):
        problems.append("the batch reports the moved mention cell as a flip")
    if "controls" in report or not report["certification_exclusion"]:
        problems.append("the batch result does not state its certification exclusion")

    manifest = freeze_manifest(batch_candidates)
    if candidate_batch_id(manifest) != report["candidate_batch_id"]:
        problems.append("the batch result does not carry its frozen batch id")
    edited = [
        dict(batch_candidates[0], price={"screen": "moved"}),
        *batch_candidates[1:],
    ]
    if candidate_batch_id(freeze_manifest(edited)) == candidate_batch_id(manifest):
        problems.append("a candidate edit after the freeze does not move the batch id")
    frame_declaration = {
        "run_id": "fixture-batch",
        "source": "the fictional fixture roster standing in this check",
        "selection": {"kind": "keys", "keys": sorted(batch_texts)},
        "counts": {"frame_filings": {"value": 4, "read": "the fixture roster"}},
        "form_set": base_set.version,
    }
    with tempfile.TemporaryDirectory() as tmp:
        runs_root = Path(tmp) / "batch-runs"
        job_a = form_batch_job(
            "fixtureparent0001", "index-builder/1", base_set,
            frame_declaration, manifest, runs_root=runs_root,
        )
        job_b = form_batch_job(
            "fixtureparent0001", "index-builder/1", base_set,
            frame_declaration, freeze_manifest(edited), runs_root=runs_root,
        )
    if not job_a["job_id"].startswith("batch-price-"):
        problems.append("the batch job does not carry the batch-price kind")
    if job_a["job_id"] == job_b["job_id"]:
        problems.append("a moved freeze does not move the batch job identity")
    if job_a["snapshot"]["form_set_version"] != base_set.version:
        problems.append("the batch snapshot does not bind the baseline version")
    try:
        run_batch(
            batch_records,
            batch_baseline,
            [dict(batch_candidates[0], id="batch-base-ir-swaps")],
            batch_gold,
            batch_run_id,
        )
        problems.append("a candidate colliding with a baseline id is not refused")
    except ValueError:
        pass
    return problems


def check_form_feature_usage() -> list[str]:
    """Non-breaking structural diagnostic (classifier/LOOP_GUARDS.md):
    prints live bound/inert counts, adopted/priced counts,
    fy_window+legs:[] no-ops, EXPLICIT_NONE/EXITED_YE bound counts,
    section/slot/dictionary/DEDESIGNATED usage counts, and whether
    sections.py preserves table/prose labels. Always exits 0 (returns
    no failures) so live runs are never broken by warnings."""
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    from classifier.formset import load_form_set
    from classifier.sections import section_spans

    fs = load_form_set(HOME / "forms")
    total = len(fs.forms)
    bound = [f for f in fs.forms if f.binding is not None]
    inert = [f for f in fs.forms if f.binding is None]
    adopted = [f for f in fs.forms if f.status == "adopted"]
    loose = [f for f in fs.forms if f.status == "loose"]
    priced = [f for f in fs.forms if bool(f.price)]

    explicit_none_bound = sum(1 for f in bound if f.state_claim == "EXPLICIT_NONE")
    exited_ye_bound = sum(1 for f in bound if f.state_claim == "EXITED_YE")
    sections_used = sum(1 for f in bound if f.binding.sections)
    neg_scope_section = sum(
        1 for f in bound if any(n.scope == "section" for n in f.binding.negations)
    )
    dedesignated_tags = sum(
        1
        for f in fs.forms
        if "DEDESIGNATED" in str(f.state_claim).upper()
        or any("DEDESIGNATED" in str(v).upper() for _, v in f.tags)
    )

    def _walk_form_records(obj):
        if isinstance(obj, dict):
            if "id" in obj and "pattern" in obj:
                yield obj
            else:
                for val in obj.values():
                    yield from _walk_form_records(val)
        elif isinstance(obj, list):
            for item in obj:
                yield from _walk_form_records(item)

    fy_window_empty_legs = 0
    slots_json = 0
    dict_json = 0
    dedesignated_json = 0
    near_chain_json = 0
    between_json = 0
    boilerplate_json = 0
    temporal_json = 0
    for path in sorted((HOME / "forms").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for rec in _walk_form_records(data):
            if rec.get("slots"):
                slots_json += 1
            if rec.get("dictionary"):
                dict_json += 1
            rec_dump = json.dumps(rec)
            if "DEDESIGNATED" in rec_dump:
                dedesignated_json += 1
            if "exclude_boilerplate" in rec_dump or "boilerplate_class" in rec_dump or "BOILERPLATE_CLASSES" in rec_dump:
                boilerplate_json += 1
            if "exclude_temporal" in rec_dump or "temporal_role" in rec_dump or "classify_temporal_span" in rec_dump:
                temporal_json += 1
            pat = rec.get("pattern") or {}
            leaf = pat.get("leaf") if isinstance(pat, dict) else None
            if isinstance(leaf, dict):
                legs = leaf.get("legs") or []
                if any(isinstance(lg, dict) and "near_chain" in lg for lg in legs):
                    near_chain_json += 1
                if any(isinstance(lg, dict) and "between" in lg for lg in legs):
                    between_json += 1
                sq = leaf.get("sentence")
                if (
                    isinstance(sq, dict)
                    and sq.get("fy_window") is not None
                    and not legs
                ):
                    fy_window_empty_legs += 1
                elif leaf.get("fy_window") is not None and not legs:
                    fy_window_empty_legs += 1
                for neg in leaf.get("negations") or []:
                    if (
                        isinstance(neg, dict)
                        and neg.get("fy_window") is not None
                        and not neg.get("legs")
                    ):
                        fy_window_empty_legs += 1

    boilerplate_py_refs = 0
    temporal_py_refs = 0
    for py_path in sorted(HOME.glob("*.py")):
        if py_path.name in ("boilerplate.py", "temporal.py", "check.py"):
            continue
        py_text = py_path.read_text(encoding="utf-8")
        if "classifier.boilerplate" in py_text or "boilerplate_sentence_indices" in py_text or "tag_boilerplate_sentences" in py_text:
            boilerplate_py_refs += 1
        if "classifier.temporal" in py_text or "classify_temporal_span" in py_text:
            temporal_py_refs += 1

    probe_spans = section_spans(
        [{"kind": "table", "text": "alpha beta"}],
        ["alpha", "beta"],
        lambda s: s.lower().split(),
        "probe.txt",
    )
    preserves_kind = bool(
        probe_spans and any(k in probe_spans[0] for k in ("kind", "block_kind", "label"))
    )

    ratio = (len(bound) / total) if total else 0.0
    print(
        f"DIAG       form-feature-usage: total={total} bound={len(bound)} "
        f"inert={len(inert)} ratio={ratio:.4f} adopted={len(adopted)} "
        f"loose={len(loose)} priced={len(priced)}"
    )
    print(
        f"DIAG       form-feature-usage: EXPLICIT_NONE_bound={explicit_none_bound} "
        f"EXITED_YE_bound={exited_ye_bound} fy_window_empty_legs={fy_window_empty_legs}"
    )
    print(
        f"DIAG       form-feature-usage: sections={sections_used} "
        f"neg_scope_section={neg_scope_section} slots_json={slots_json} "
        f"dictionary_json={dict_json} DEDESIGNATED_tags={dedesignated_tags} "
        f"DEDESIGNATED_json={dedesignated_json} sections_preserves_kind={preserves_kind}"
    )
    print(
        f"DIAG       form-feature-usage: near_chain={near_chain_json} "
        f"between={between_json} boilerplate_json={boilerplate_json} "
        f"boilerplate_py_refs={boilerplate_py_refs} temporal_json={temporal_json} "
        f"temporal_py_refs={temporal_py_refs}"
    )
    unused_primitives = []
    if near_chain_json == 0:
        unused_primitives.append("near_chain")
    if between_json == 0:
        unused_primitives.append("between")
    if boilerplate_json == 0 and boilerplate_py_refs == 0:
        unused_primitives.append("boilerplate")
    if temporal_json == 0 and temporal_py_refs == 0:
        unused_primitives.append("temporal")
    if unused_primitives:
        print(
            "WARN       form-feature-usage: unused primitives: "
            + ", ".join(unused_primitives)
        )
    if fy_window_empty_legs:
        print(
            f"WARN       form-feature-usage: {fy_window_empty_legs} form(s) have "
            "fy_window set with legs=[] (silent no-op)"
        )
    if sections_used == 0 or neg_scope_section == 0:
        print(
            f"WARN       form-feature-usage: unused section scoping "
            f"(sections={sections_used}, neg_scope_section={neg_scope_section})"
        )
    if dedesignated_tags == 0:
        print(
            "WARN       form-feature-usage: 0 compiled DEDESIGNATED tags/claims "
            f"(raw json mentions={dedesignated_json})"
        )
    if not preserves_kind:
        print(
            "WARN       form-feature-usage: sections.section_spans drops "
            "table/prose block kind labels"
        )
    return []


# name, owning step, callable or None (None = registered, unbuilt)
CHECKS = [
    ("apparatus-sections", 1, check_apparatus_sections),
    ("apparatus-cross-references", 1, check_cross_references),
    ("fixture-index-build", 2, check_fixture_index_build),
    ("restored-parts-verdicts", 2, check_restored_parts_verdicts),
    ("index-build-verify", 4, check_index_build_verify),
    ("index-fetch-shapes", 4, check_index_fetch_shapes),
    ("core-fixture-decisions", 5, check_core_fixture_decisions),
    ("forms-census-parity", 3, check_forms_census_parity),
    ("rounds-ledger-schema", 6, check_rounds_ledger_schema),
    ("jobs-contract", 6, check_jobs_contract),
    ("form-feature-usage", 3, check_form_feature_usage),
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
