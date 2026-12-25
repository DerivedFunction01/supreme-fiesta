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


def check_index_build_verify() -> list[str]:
    """Step 4: the per-filing index build verifies over a fixture
    document set — a document set in, an index out in the schema's
    form (identity, builder version, documents, postings, sentence
    ends, section spans), retrievable by its content address, and
    never read across builder versions."""
    problems = []
    root = str(HOME.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    import json
    import tempfile

    from classifier.index_builder import (
        BUILDER_VERSION,
        build_filing_index,
        dump_index,
        index_address,
        load_index,
        tokenize_alnum,
    )

    docs = [
        {"role": "primary", "name": "v-primary.txt", "text": FIXTURE_B_PRIMARY},
        {"role": "ex13", "name": "v-ex13.txt", "text": FIXTURE_A_EX13},
    ]
    rec = build_filing_index("1000003_2019", "000100000319000003", docs)
    total = sum(len(tokenize_alnum(d["text"])) for d in docs)
    if rec["builder_version"] != BUILDER_VERSION:
        problems.append("the built index does not carry its builder version")
    if [d["name"] for d in rec["documents"]] != [d["name"] for d in docs]:
        problems.append("the built index does not record its document set")
    if sum(len(p) for p in rec["postings"].values()) != total:
        problems.append("the built index's postings do not cover its stream")
    if not rec["sentence_ends"] or rec["sentence_ends"][-1] != total:
        problems.append("the built index's sentence ends do not close its stream")
    spans = rec["section_spans"]
    if not spans or spans[0]["start"] != 0 or spans[-1]["end"] != total:
        problems.append("the built index's section spans do not partition its stream")
    if any(not s["section_key"] for s in spans):
        problems.append("a section span carries no section key")
    with tempfile.TemporaryDirectory() as tmp:
        dumped = Path(tmp) / "v.json"
        dump_index(rec, dumped)
        if index_address(load_index(dumped)) != index_address(rec):
            problems.append("the built index is not retrievable by its address")
        payload = json.loads(dumped.read_text(encoding="utf-8"))
        payload["builder_version"] = "index-builder/foreign"
        dumped.write_text(json.dumps(payload), encoding="utf-8")
        try:
            load_index(dumped)
            problems.append("an index built by another version is read across")
        except ValueError:
            pass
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


# name, owning step, callable or None (None = registered, unbuilt)
CHECKS = [
    ("apparatus-sections", 1, check_apparatus_sections),
    ("apparatus-cross-references", 1, check_cross_references),
    ("fixture-index-build", 2, check_fixture_index_build),
    ("index-build-verify", 4, check_index_build_verify),
    ("core-fixture-decisions", 5, check_core_fixture_decisions),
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
