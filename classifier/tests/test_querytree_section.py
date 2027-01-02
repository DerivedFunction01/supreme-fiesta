"""Controls for the section-structure intake: segmentation
from the section-markers list data and section-scope negation
evaluation. Fixtures are fictional and minimal."""
from classifier.querytree import cells as cells_mod
from classifier.querytree import screen as screen_mod

PAIRS = [["item 7a", "item 8"], ["item 7", "item 8"],
         ["item 8", "item 9"], ["item 1a", "item 1b"]]
STATEMENTS = [
    "Item 1A. Business overview of the harbor guild.",
    "The harbor guild holds harbor lights for the fleet.",
    "Item 1B. Risk factors follow in this part.",
    "Item 7A. Quantitative disclosures about market risk.",
    "The guild did not hold harbor lights in the period.",
    "Item 8. Changes in internal controls.",
    "Control prose stands here without instruments.",
    "Item 9. Exhibits are listed at the end.",
]
NODE = {
    "form_id": "fx-section-fixture", "risk_class": "fx",
    "state_claim": "ACTIVE_YE",
    "legs": [{"kind": "phrase", "phrase": "harbor lights guide"}],
    "negations": [{
        "legs": [{"kind": "phrase", "phrase": "did not hold"}],
        "or_series": ["harbor lights"], "scope": "section"}],
}
FIRING = "Harbor lights guide the fleet into port."


def test_statement_sections_from_marker_pairs():
    assert screen_mod.statement_sections(STATEMENTS, PAIRS) == [
        "item 1a", "item 1a", None, "item 7a", "item 7a",
        "item 8", "item 8", None]


def test_section_sentences_groups_by_section():
    sections = screen_mod.statement_sections(STATEMENTS, PAIRS)
    assert screen_mod.section_sentences(
        STATEMENTS, sections, 4) == [STATEMENTS[3], STATEMENTS[4]]
    assert screen_mod.section_sentences(
        STATEMENTS, sections, 2) is None


def test_section_scope_vetoes_on_presence_in_section():
    outcomes = screen_mod.fire_legs(NODE, FIRING)
    section = [STATEMENTS[3], STATEMENTS[4]]
    negs = screen_mod.negation_outcomes(
        NODE, FIRING, outcomes, section=section)
    assert negs[0]["veto"] is True
    assert negs[0]["basis"] == "presence in section"


def test_section_scope_no_veto_when_phrase_outside_section():
    outcomes = screen_mod.fire_legs(NODE, FIRING)
    negs = screen_mod.negation_outcomes(
        NODE, FIRING, outcomes, section=[FIRING])
    assert negs[0]["veto"] is False
    assert negs[0]["basis"] == "presence in section"


def test_section_scope_unevaluated_without_a_section():
    outcomes = screen_mod.fire_legs(NODE, FIRING)
    negs = screen_mod.negation_outcomes(NODE, FIRING, outcomes)
    assert negs[0]["veto"] is False
    assert negs[0]["basis"] == "not-evaluated: no section structure"


class _Context:
    """A minimal claim context over fixed bodies."""

    def __init__(self, bodies):
        self._bodies = bodies
        self.claim_cache = {}
        self.evaluations = 0

    def cell_view(self, cell):
        return {"bodies": self._bodies, "gold_docs": set()}


def test_resolve_document_section_veto_suppresses_the_hit():
    doc = "fixture-doc"
    sentences = [STATEMENTS[3], FIRING, STATEMENTS[4]]
    body = " ".join(sentences)
    service = cells_mod.ClaimService(_Context({doc: body}), ("fx", "e1"))
    plain = service.resolve_document([NODE], doc, sentences)
    assert plain == {"fx": "ACTIVE"}
    sections = screen_mod.statement_sections(sentences, PAIRS)
    assert sections == ["item 7a", "item 7a", "item 7a"]
    vetoed = service.resolve_document(
        [NODE], doc, sentences, sections=sections)
    assert vetoed == {}
