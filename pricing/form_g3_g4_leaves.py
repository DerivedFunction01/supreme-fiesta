#!/usr/bin/env python3
"""Form the G3 (adoption-impact) and G4 (contract/documentation) leaf sets
in valid EFTS constructions, from the acct-cik defs source modules:

  G3: acct_std.py second half (ADOPTION_VERBS_FUTURE / _GENERAL,
      ADOPTION_PERMISSION_PHRASES, EFFECTIVE_DATE_PHRASES, IMPACT_PHRASES,
      IMPACT_RESULT_PHRASES over ASSESSMENT_VERBS x EFFECT_NOUNS)
  G4: contract.py (CONTRACTUAL_KEYWORDS_STRICT / _SINGLE / _PHRASE)

Forming rules (the translation liberties are named in
pricing/g3-g4-leaves-note.md): regex inflection alternations expand to the
literal head forms listed here; composed fragments ride as their literal
idiom cores; forms EFTS cannot express (case-sensitivity, numeral and
wildcard patterns, year-bearing phrases) are excluded and named in the
note. Output: battery-schema leaf lists {id, class, kind, query, source,
role}.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def leaf(prefix, name, kind, query, source):
    return {
        "id": f"gen.{prefix}_{name}",
        "class": "gen",
        "kind": kind,
        "query": query,
        "source": source,
        "role": "context",
    }


def phrases(prefix, source, pairs):
    return [leaf(prefix, name, "phrase", f'"{q}"', source) for name, q in pairs]


def terms(prefix, source, words):
    return [leaf(prefix, w.replace("-", "_"), "term", w, source) for w in words]


# ---------------------------------------------------------------- G3
G3_SRC = "lane09-g3-adoption"
g3 = []
# ADOPTION_VERBS_FUTURE — literal head forms of the 14 patterns.
g3 += phrases("g3", G3_SRC, [
    ("will_adopt", "will adopt"),
    ("plans_to_adopt", "plans to adopt"),
    ("plan_to_adopt", "plan to adopt"),
    ("expects_to_adopt", "expects to adopt"),
    ("expected_to_adopt", "expected to adopt"),
    ("required_to_adopt", "required to adopt"),
    ("must_adopt", "must adopt"),
    ("shall_adopt", "shall adopt"),
    ("intends_to_adopt", "intends to adopt"),
    ("anticipates_adoption", "anticipates adoption"),
    ("anticipating_adoption", "anticipating adoption"),
    ("scheduled_to_adopt", "scheduled to adopt"),
    ("is_required_to_adopt", "is required to adopt"),
    ("will_be_required_to_adopt", "will be required to adopt"),
    ("eligible_for_adoption", "eligible for adoption"),
    ("required_for_adoption", "required for adoption"),
    ("eligible_for_early_adoption", "eligible for early adoption"),
    ("required_for_early_adoption", "required for early adoption"),
    ("adoption_by", "adoption by"),
    ("adopted_by", "adopted by"),
])
# ADOPTION_VERBS_GENERAL (multiword forms) + ADOPTION_PERMISSION_PHRASES.
g3 += phrases("g3", G3_SRC, [
    ("early_adoption", "early adoption"),
    ("early_adopted", "early adopted"),
    ("early_adopting", "early adopting"),
    ("application_of", "application of"),
    ("compliance_with", "compliance with"),
    ("conformity_to", "conformity to"),
    ("retroactive_application", "retroactive application"),
    ("retroactive_adoption", "retroactive adoption"),
    ("prospective_application", "prospective application"),
    ("prospective_adoption", "prospective adoption"),
    ("early_application_is_permitted", "early application is permitted"),
    ("early_adoption_is_permitted", "early adoption is permitted"),
    ("early_application_permitted", "early application permitted"),
    ("early_adoption_permitted", "early adoption permitted"),
    ("adoption_is_permitted", "adoption is permitted"),
    ("application_is_permitted", "application is permitted"),
    ("adoption_is_required", "adoption is required"),
    ("application_is_required", "application is required"),
    ("optional_adoption", "optional adoption"),
    ("permitted_adoption", "permitted adoption"),
    ("voluntary_adoption", "voluntary adoption"),
    ("voluntary_application", "voluntary application"),
])
# IMPACT_PHRASES + IMPACT_RESULT_PHRASES — the composed idiom cores
# (assessment heads assess/evaluate x effect nouns impact/effect; the
# result phrases' up-to-3-intervening-words forms ride the literal cores).
g3 += phrases("g3", G3_SRC, [
    ("assess_the_impact_of", "assess the impact of"),
    ("assessing_the_impact_of", "assessing the impact of"),
    ("evaluate_the_impact_of", "evaluate the impact of"),
    ("evaluating_the_impact_of", "evaluating the impact of"),
    ("assess_the_effect_of", "assess the effect of"),
    ("assessing_the_effect_of", "assessing the effect of"),
    ("evaluate_the_effect_of", "evaluate the effect of"),
    ("evaluating_the_effect_of", "evaluating the effect of"),
    ("currently_assessing", "currently assessing"),
    ("currently_evaluating", "currently evaluating"),
    ("continuing_to_assess", "continuing to assess"),
    ("continuing_to_evaluate", "continuing to evaluate"),
    ("expected_material_effect", "expected to have a material effect"),
    ("expected_material_impact", "expected to have a material impact"),
    ("not_expected_material_effect", "not expected to have a material effect"),
    ("not_expected_material_impact", "not expected to have a material impact"),
    ("no_material_effect", "no material effect"),
    ("no_material_impact", "no material impact"),
    ("no_material_adverse_effect", "no material adverse effect"),
    ("no_material_adverse_impact", "no material adverse impact"),
])
# EFFECTIVE_DATE_PHRASES — non-year-bearing forms only.
g3 += phrases("g3", G3_SRC, [
    ("effective_for_fiscal_years", "effective for fiscal years"),
    ("effective_for_annual_periods", "effective for annual periods"),
    ("becomes_effective", "becomes effective"),
    ("will_be_effective", "will be effective"),
])

# ---------------------------------------------------------------- G4
G4_SRC = "lane09-g4-contract"
g4 = []
# STRICT roles — single tokens, singular + plural (the module's signal is
# capitalization, which EFTS does not carry; the widening is named).
for w in [
    "agent", "lender", "borrower", "guarantor", "person", "noteholder",
    "grantor", "pledgor", "trustee", "registrar", "custodian",
    "depositary", "assignee", "indemnitee", "liquidator", "receiver",
    "successor",
]:
    g4 += terms("g4", G4_SRC, [w, w + "s"])
g4 += phrases("g4", G4_SRC, [
    ("issuing_bank", "issuing bank"),
    ("issuing_banks", "issuing banks"),
    ("swingline_lender", "swingline lender"),
    ("swingline_lenders", "swingline lenders"),
    # STRICT idioms
    ("any_person", "any person"),
    ("such_person", "such person"),
    ("no_person", "no person"),
    ("each_person", "each person"),
    ("another_person", "another person"),
    ("surviving_person", "surviving person"),
    ("successor_person", "successor person"),
    ("successors_and_assigns", "successors and assigns"),
    # STRICT documents
    ("global_note", "global note"),
    ("global_notes", "global notes"),
    ("definitive_note", "definitive note"),
    ("definitive_notes", "definitive notes"),
    ("supplemental_indenture", "supplemental indenture"),
    ("officers_certificate", "officers certificate"),
])
# SINGLE — archaic adverbs.
g4 += terms("g4", G4_SRC, [
    "hereby", "hereof", "thereof", "thereunder", "hereunder",
    "witnesseth", "whereas", "hereto",
])
# PHRASE — legal actions, consent/evidence, pointers, governance,
# definition indicators (literal head forms).
g4 += phrases("g4", G4_SRC, [
    ("mutatis_mutandis", "mutatis mutandis"),
    ("inter_alia", "inter alia"),
    ("inure_to_the_benefit", "inure to the benefit"),
    ("now_therefore", "now therefore"),
    ("acknowledge_and_agree", "acknowledge and agree"),
    ("acknowledges_and_agrees", "acknowledges and agrees"),
    ("reaffirm_its_obligations", "reaffirm its obligations"),
    ("reaffirms_its_obligations", "reaffirms its obligations"),
    ("reaffirm_their_obligations", "reaffirm their obligations"),
    ("ratify_and_confirm", "ratify and confirm"),
    ("ratifies_and_confirms", "ratifies and confirms"),
    ("constitute_valid_and_subsisting", "constitute valid and subsisting obligations"),
    ("waive_any_defense", "waive any defense"),
    ("waive_any_claim", "waive any claim"),
    ("waive_any_offset", "waive any offset"),
    ("operate_to_reduce_or_discharge", "operate to reduce or discharge"),
    ("prior_written_consent", "prior written consent"),
    ("without_the_consent_of", "without the consent of"),
    ("consent_of_the_lenders", "consent of the lenders"),
    ("evidenced_by", "evidenced by"),
    ("the_foregoing_recitals", "the foregoing recitals"),
    ("the_foregoing_provisions", "the foregoing provisions"),
    ("under_the_credit_agreement", "under the credit agreement"),
    ("under_the_loan_documents", "under the loan documents"),
    ("under_the_guarantee", "under the guarantee"),
    ("terms_defined_in_the_credit_agreement", "terms defined in the credit agreement"),
    ("certificate_of_incorporation", "certificate of incorporation"),
    ("articles_of_incorporation", "articles of incorporation"),
    ("certificate_of_designation", "certificate of designation"),
    ("bylaws", "bylaws"),
    ("by_laws", "by laws"),
    ("organizational_documents", "organizational documents"),
    ("delaware_law", "delaware law"),
    ("general_corporation_law", "general corporation law"),
    ("anti_takeover", "anti takeover"),
    ("change_of_control_provision", "change of control provision"),
    ("change_of_control_provisions", "change of control provisions"),
    ("stockholder_rights_plan", "stockholder rights plan"),
    ("poison_pill", "poison pill"),
    ("shall_mean", "shall mean"),
    ("shall_refer", "shall refer"),
    ("shall_refers", "shall refers"),
    ("have_the_meaning_ascribed", "have the meaning ascribed"),
    ("have_the_meanings_ascribed", "have the meanings ascribed"),
    ("has_the_meaning_ascribed", "has the meaning ascribed"),
    ("as_defined_in", "as defined in"),
    ("as_defined_under", "as defined under"),
    ("is_defined_in", "is defined in"),
])
g4 += terms("g4", G4_SRC, ["dgcl"])

for name, leaves in [("g3-adoption-leaves-lane09.json", g3),
                     ("g4-contract-leaves-lane09.json", g4)]:
    ids = [x["id"] for x in leaves]
    assert len(ids) == len(set(ids)), name
    (OUT / name).write_text(json.dumps(leaves, indent=1) + "\n")
    print(name, len(leaves))
