"""Step 6i: the literal template-stock carry.

Pins the carry's claims: the alt stock loads and renders
through the seeded draw surface; the expansion products are
accounted in the data with their survivors named; GEN_HEDGES
stands transcribed in the FP family's vocabulary and the family
draws it; the pool inventory is plain text only, per class,
with the glue family drawing the carried pool; common.py's
closed lists stand in slots.json; tabular.py's lists stand in
tables.json behind the engine's accessor.
"""

import json
import re
from pathlib import Path

from derivative_user.apps.generator2 import altstock
from derivative_user.apps.generator2.contracts import Era
from derivative_user.apps.generator2.falsepos import fp_specimen, glue_specimen
from derivative_user.apps.generator2.inventory import load_pool_records, pool_values
from derivative_user.apps.generator2.tables import alt_table_stock

_DATA = Path(__file__).parent.parent / "data"

FILL = {
    "company": "The Company",
    "year": "2024",
    "prev_year": "2023",
    "prev2_year": "2022",
    "month": "December",
    "end_day": "31",
    "quarter": "fourth",
    "verb": "held",
    "swap_type": "interest rate swaps",
    "notional": "100",
    "prev_notional": "90",
    "prev2_notional": "80",
    "amount": "10",
    "amount2": "12",
    "prev_amount": "9",
    "currency_code": "$",
    "money_unit": "million",
    "shares": "1,000",
    "price": "5.00",
    "principal": "50",
    "embedded_fv": "3",
    "settlement_year": "2025",
    "target": "an unrelated business",
    "number": "1",
    "line_item": "Derivative assets",
    "current_year": "2024",
    "expiry_year": "2026",
    "maturity_year": "2027",
    "past_year": "2020",
    "next_year": "2025",
    "date": "December 31, 2024",
    "context": "interest rate risk",
}


def test_alt_groups_carry_the_three_modules():
    groups = altstock.load_alt_groups()
    assert set(groups) == {"hedges", "w_emb", "other"}
    # Literal carry: every source var that is not an accounted
    # product or the one named drop stands as an entry.
    assert len(groups["hedges"].entries) == 93
    assert len(groups["w_emb"].entries) == 84
    assert len(groups["other"].entries) == 177
    for group in groups.values():
        assert group.pattern_entries
        for product in group.products:
            assert product["disposition"] == "carried consolidated"
            assert product["survivor"]
    dropped = groups["hedges"].dropped
    assert [d["name"] for d in dropped] == ["future_to_key"]


def test_alt_products_carry_their_expansion_counts():
    groups = altstock.load_alt_groups()
    hedges = {p["name"]: p for p in groups["hedges"].products}
    assert hedges["hedge_termination_templates"]["expanded_count"] == 58376
    w_emb = {p["name"]: p for p in groups["w_emb"].products}
    assert w_emb["embedded_types_full_disclosure_templates"]["expanded_count"] == 466808
    assert w_emb["warrant_full_disclosure_templates"]["expanded_count"] == 76725


def test_alt_render_is_deterministic_and_draws_stock():
    for group_id, entry in (
        ("hedges", "merged_event_patterns"),
        ("w_emb", "warrant_issuance_templates"),
        ("other", "litigation_templates"),
    ):
        first = altstock.render(group_id, entry, 7, FILL)
        assert first == altstock.render(group_id, entry, 7, FILL)
        assert first.strip()


def test_alt_full_disclosure_patterns_compose_from_carried_lists():
    # The two proved products' pattern entries render with every
    # carried slot resolved: only caller fills remain, and the
    # fill covers them, so no braces stand.
    for entry in (
        "warrant_full_disclosure_patterns",
        "embedded_types_full_disclosure_patterns",
    ):
        for seed in (3, 7, 11):
            text = altstock.render("w_emb", entry, seed, FILL)
            assert "{" not in text, (entry, seed, text)


def test_alt_fragments_carry_builder_stock():
    fragments = altstock.load_alt_fragments()
    assert "generate_hedge_position_templates" in fragments["hedges"]
    assert fragments["w_emb"]


# The GEN_HEDGES denotation: the compiled pattern in
# defs/gen_regex.py denotes exactly these designation phrases.
GEN_HEDGE_TERMS = [
    "net investment hedge",
    "net investment hedges",
    "fair value hedge",
    "fair value hedges",
    "cash flow hedge",
    "cash flow hedges",
    "hedge of net investment",
    "hedges of net investment",
    "hedge of net investments",
    "hedges of net investments",
    "hedge of the net investment",
    "hedges of the net investment",
]


def test_gen_hedges_transcribed_in_full():
    data = json.loads((_DATA / "falsepos.json").read_text(encoding="utf-8"))
    assert data["vocab"]["gen_hedge_terms"] == GEN_HEDGE_TERMS
    family = next(f for f in data["families"] if f["family"] == "fp_generic_hedge")
    assert any("gen_regex.py" in s for s in family["sources"])


def test_fp_generic_hedge_draws_the_carried_terms():
    texts = [
        fp_specimen("fp_generic_hedge", seed, Era.FAS133).text for seed in range(60)
    ]
    joined = " ".join(texts)
    for term in GEN_HEDGE_TERMS:
        assert term in joined
    # The family's truth is unchanged: no position in any class.
    for seed in range(10):
        specimen = fp_specimen("fp_generic_hedge", seed, Era.FAS133)
        assert all(count == 0 for count in specimen.state.exposure_counts.values())


_PLAIN = re.compile(r"\(\?|\\[bBdDsSwW]|[()\[\]|{}]")


def test_pool_records_are_plain_text_with_class_provenance():
    records = load_pool_records()
    assert len(records) == 182
    classes = {r.risk_class for r in records if r.risk_class is not None}
    assert {c.value for c in classes} == {"IR", "FX", "CP", "CR", "EQ"}
    assert any(r.gen for r in records if r.module == "gen_regex")
    for record in records:
        assert record.values
        for value in record.values:
            assert not _PLAIN.search(value), (record.module, record.name, value)


def test_pool_accounting_names_the_not_carried():
    data = json.loads((_DATA / "pools.json").read_text(encoding="utf-8"))
    assert len(data["not_carried"]) == 389
    for entry in data["not_carried"]:
        assert entry["reason"]


def test_glue_draws_the_carried_pool():
    pool = pool_values("derivatives_core", "VERB_LOOKAHEAD")
    specimen = glue_specimen(11, Era.FAS133, 4)
    tokens = specimen.text.split()
    may = tokens.index("may")
    enter = tokens.index("enter")
    glue = tokens[may + 1 : enter]
    assert len(glue) == 4
    assert all(word in pool for word in glue)


def test_slots_carry_common_closed_lists():
    slots = json.loads((_DATA / "slots.json").read_text(encoding="utf-8"))
    # 23 from the alt's common.py plus 7 from old2's pool (step-6h
    # fan-in union): both carries stand in the merged list.
    assert len(slots["currencies"]) == 30
    assert len(slots["currency_pairs"]) == 39
    assert len(slots["cities"]) == 95
    assert len(slots["geographies"]) == 45
    assert len(slots["volume_units"]) == 71
    # The alt's months pool is full names plus abbreviations.
    assert "Jan" in slots["months"] and "December" in slots["months"]
    assert slots["money_units"] == ["thousand", "million", "billion", ""]


def test_tables_carry_tabular_stock():
    stock = alt_table_stock()
    assert len(stock["table_headers"]) == 10
    assert len(stock["table_line_templates"]) == 16
    assert len(stock["table_totals"]) == 8
    assert len(stock["noise_table_headers"]) == 10
    assert len(stock["noise_table_totals"]) == 3
    assert any("tabular.py" in s for s in stock["sources"])
