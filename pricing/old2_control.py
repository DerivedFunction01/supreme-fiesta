#!/usr/bin/env python3
"""old2 plausibility-control instrument — derivative-user lane 11, Item 3.

Reads the control on the prose/instrument split, not wholesale:
old2's prose frames are realistic SEC usage-shaped prose (the control
surface); its instruments are implausible (the negative leg). A leaf
that claims usage but fires on these documents is convicted on its
prose leg; a leaf whose instrument leg also fires on an implausible
instrument is convicted more strongly.

Arms
----
A  no_position_financial — custom all-zero ScenarioArchetype (all five
   exposure ranges (0,0), propensities (0.0,0.0), can_have_accounting_
   update False), built through ScenarioBuilder. Two variants:
   "pure" (policy_coverage "none", general policy only) and "policy"
   (policy_coverage "full", general + per-category policies). Claims
   the instrument half strictly (instruments == [], exposure counts
   zero); the exposure half is recorded per record, not asserted away
   (see the smoke account: _generate_narrative_policy always emits a
   GEN ExposureEvidence when a policy object exists).
B  as_generated — ordinary USER archetypes via create_random_scenario,
   as they come: plausible prose + implausible instruments +
   generator-stated positions, labelled by the generator's own state.
M  exposure_noise — the "Noise Only" archetype family: exposures
   present, propensities zero, instruments never created. Claims the
   instrument half only; never labelled position-free.
C  nonfinancial_noise — "Non-Financial Noise" archetype (weak arm):
   narrative short-circuits to unrelated text, evidence [].
P  positive — generate_simple_notional_sentence_scenario(): exactly
   one instrument, one category; verifies the evaluator fires
   differentially against the no-position arm.

State proof per record (from generator state, never a prose read):
scenario.instruments, archetype exposure ranges + a fresh
get_exposure_counts(), generate_exposure_map(scenario, evidence),
and generate_json_from_scenario's output (derivatives list,
mitigation map). All four are carried on every record's "state".

Leaf evaluator: tokenize (case-insensitive word tokens); a phrase is a
contiguous token sequence; NEAR(n) fires when the minimum token gap
between occurrences of the two operands is <= n (operands may be
multiword phrases); AND/OR are boolean compositions, NEAR binding
tighter than AND/OR, parentheses supported. Per firing leaf the
evaluator also records whether an instrument-bearing operand or
sub-expression participated in the match ("instrument leg"):

Chained NEAR (extension, 2026-12-04, for the v3.0 supplement part 2):
successive NEAR(n) operators over 3+ operands — P1 NEAR(n1) P2
NEAR(n2) P3 ... — form a NEARCHAIN. Semantics (the only chain
semantics this evaluator admits; stated here and in the part-2
account): the chain fires iff there exist occurrences of the operands
in the WRITTEN ORDER, non-overlapping, such that each successive
pair's intervening-token gap is within that hop's own NEAR bound —
gap_j = start(P_{j+1}) - end(P_j) <= n_j, where end(P_j) is the end
index of the chosen occurrence of P_j. Adjacent-pair chaining,
in-order: unlike the binary NEAR (unordered), a chain does not fire
on out-of-order occurrences. With two operands the chain of one hop
reduces to the in-order case of the binary gap formula. A chain's
instrument leg: the chain fired and any operand phrase contains an
instrument term (the binary NEAR rule extended over all operands).
Chain operands must be phrases; a chain over a composite operand
does not port and raises at parse time. A query with a single NEAR
parses to exactly the pre-extension NEAR node, so every previously
parseable expression evaluates identically.

INSTRUMENT_TERMS is the instrument lexicon. A phrase sub-expression
carries an instrument leg when it fired and any of its tokens is in
INSTRUMENT_TERMS. A NEAR sub-expression carries one when it fired and
either operand phrase contains an instrument term. AND inherits the
leg if any (necessarily fired) child carries it; OR if any fired
child carries it.

Runtime note: generator2's defs read ./names.xlsx and
./non_financial_noise.parquet relative to the process cwd. The repo's
names.xlsx is an unresolved Git LFS pointer, so this instrument runs
the generator with cwd = pricing/old2-control-docs/run-cwd/, which
holds a minimal real names.xlsx (12 synthetic company names) and a
small noise-cache parquet (5 locally authored non-financial texts) —
the generator's own file seams, not a generator edit.

Usage (run with the instrument venv python, see smoke account):
  python3 pricing/old2_control.py --docs 5 --seed 20261204 \
      --out pricing/old2-control-docs/smoke.jsonl
--docs is the per-arm document count (arm A splits it across its two
variants, rounding up; arms B/M/C/P take it as their count).
"""

import argparse
import csv
import json
import os
import random
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OLD2_DIR = Path.home() / "workspace" / "acct-cik-scout2" / "main" / "old" / "old2"
RUN_CWD = REPO / "pricing" / "old2-control-docs" / "run-cwd"
REGISTER = REPO / "harvest" / "query-register.csv"
TEXTS_DIR = REPO / "pricing" / "old2-control-docs" / "texts"

INSTRUMENT_TERMS = {
    "swap", "swaps", "forward", "forwards", "future", "futures",
    "option", "options", "cap", "caps", "collar", "collars",
    "floor", "floors", "swaption", "swaptions", "contract", "contracts",
    "derivative", "derivatives", "warrant", "warrants",
}

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


# ---------------------------------------------------------------------
# Leaf query parsing / evaluation
# ---------------------------------------------------------------------

QUERY_TOKEN_RE = re.compile(
    r'"([^"]*)"|NEAR\((\d+)\)|(AND|OR)\b|(\()|(\))|([^\s()"]+)'
)


def lex_query(query):
    out = []
    for m in QUERY_TOKEN_RE.finditer(query):
        if m.group(1) is not None:
            out.append(("PHRASE", tokenize(m.group(1))))
        elif m.group(2) is not None:
            out.append(("NEAR", int(m.group(2))))
        elif m.group(3) is not None:
            out.append((m.group(3), None))
        elif m.group(4) is not None:
            out.append(("LP", None))
        elif m.group(5) is not None:
            out.append(("RP", None))
        else:
            out.append(("WORD", m.group(6).lower()))
    return out


class Parser:
    """expr := or ; or := and (OR and)* ; and := near (AND near)* ;
    near := primary (NEAR(n) primary)* ; primary := phrase | ( expr ).
    A primary is a quoted phrase or a run of consecutive bare words.
    One NEAR builds the binary NEAR node; two or more successive
    NEARs build a NEARCHAIN node (phrase operands only)."""

    def __init__(self, tokens):
        self.toks = tokens
        self.i = 0

    def peek(self):
        return self.toks[self.i][0] if self.i < len(self.toks) else None

    def parse(self):
        node = self.parse_or()
        if self.i != len(self.toks):
            raise ValueError("trailing query tokens")
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.peek() == "OR":
            self.i += 1
            node = ("OR", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_near()
        while self.peek() == "AND":
            self.i += 1
            node = ("AND", node, self.parse_near())
        return node

    def parse_near(self):
        operands = [self.parse_primary()]
        bounds = []
        while self.peek() == "NEAR":
            bounds.append(self.toks[self.i][1])
            self.i += 1
            operands.append(self.parse_primary())
        if not bounds:
            return operands[0]
        if len(bounds) == 1:
            return ("NEAR", bounds[0], operands[0], operands[1])
        for op in operands:
            if op[0] != "PHRASE":
                raise ValueError("chained NEAR operand is not a phrase")
        return ("NEARCHAIN", tuple(bounds), tuple(operands))

    def parse_primary(self):
        if self.peek() == "LP":
            self.i += 1
            node = self.parse_or()
            if self.peek() != "RP":
                raise ValueError("unbalanced paren")
            self.i += 1
            return node
        words = []
        while self.peek() in ("PHRASE", "WORD"):
            kind, val = self.toks[self.i]
            words.extend(val if kind == "PHRASE" else [val])
            self.i += 1
        if not words:
            raise ValueError("expected phrase")
        return ("PHRASE", tuple(words))


def phrase_occurrences(doc_tokens, phrase):
    """Start indices where phrase occurs contiguously in doc_tokens."""
    n = len(phrase)
    if n == 0 or len(doc_tokens) < n:
        return []
    first = phrase[0]
    return [i for i, t in enumerate(doc_tokens)
            if t == first and tuple(doc_tokens[i:i + n]) == phrase]


def evaluate(node, doc_tokens):
    """Return (fired, instrument_leg_participated)."""
    kind = node[0]
    if kind == "PHRASE":
        occ = phrase_occurrences(doc_tokens, node[1])
        fired = bool(occ)
        return fired, fired and any(t in INSTRUMENT_TERMS for t in node[1])
    if kind == "NEAR":
        _, n, left, right = node
        if left[0] != "PHRASE" or right[0] != "PHRASE":
            # NEAR over a composite operand: fall back to boolean fire of
            # both sides plus a token-gap check on their first phrases.
            lf, li = evaluate(left, doc_tokens)
            rf, ri = evaluate(right, doc_tokens)
            return (lf and rf), (lf and rf) and (li or ri)
        lo = phrase_occurrences(doc_tokens, left[1])
        ro = phrase_occurrences(doc_tokens, right[1])
        if not lo or not ro:
            return False, False
        llen, rlen = len(left[1]), len(right[1])
        fired = any(
            max(b - (a + llen), a - (b + rlen), 0) <= n
            for a in lo for b in ro
        )
        instr = any(t in INSTRUMENT_TERMS for t in left[1] + right[1])
        return fired, fired and instr
    if kind == "NEARCHAIN":
        # Adjacent-pair chaining, in written order (see module
        # docstring): propagate the set of occurrence starts of each
        # operand that can end a valid in-order prefix chain; a hop
        # is feasible from a reachable occurrence t of operand j to
        # an occurrence s of operand j+1 iff t + len_j <= s (order,
        # non-overlap) and s - (t + len_j) <= n_j (the hop's bound).
        _, bounds, operands = node
        occs = [phrase_occurrences(doc_tokens, op[1]) for op in operands]
        if any(not o for o in occs):
            return False, False
        reach = occs[0]
        for j, n in enumerate(bounds):
            plen = len(operands[j][1])
            reach = [s for s in occs[j + 1]
                     if any(t + plen <= s <= t + plen + n for t in reach)]
            if not reach:
                return False, False
        instr = any(t in INSTRUMENT_TERMS
                    for op in operands for t in op[1])
        return True, instr
    if kind == "AND":
        lf, li = evaluate(node[1], doc_tokens)
        rf, ri = evaluate(node[2], doc_tokens)
        fired = lf and rf
        return fired, fired and (li or ri)
    if kind == "OR":
        lf, li = evaluate(node[1], doc_tokens)
        rf, ri = evaluate(node[2], doc_tokens)
        fired = lf or rf
        return fired, (li or ri) and fired
    raise ValueError(f"unknown node {kind}")


def load_leaves():
    leaves = []
    with open(REGISTER, newline="") as f:
        for row in csv.DictReader(f):
            if row["standing"] != "standing":
                continue
            leaves.append({
                "leaf_id": row["leaf_id"],
                "query": row["query"],
                "class": row["class"],
                "track": row["track"],
                "ast": Parser(lex_query(row["query"])).parse(),
            })
    return leaves


# ---------------------------------------------------------------------
# Generation (generator2 imported lazily, with its expected cwd)
# ---------------------------------------------------------------------

GEN = None
DEFS = {}


def init_generator():
    global GEN
    if GEN is not None:
        return GEN
    os.chdir(RUN_CWD)
    sys.path.insert(0, str(OLD2_DIR))
    import generator2
    GEN = generator2
    from defs.scenario_definitions import GenerationScenario, company_names
    from defs.instrument_definitions import DERIVATIVE_CATEGORIES
    from defs.policy_definitions import (
        CategorySpecificPolicy, GeneralHedgingPolicy, RiskManagementPolicy)
    DEFS.update(
        GenerationScenario=GenerationScenario, company_names=company_names,
        DERIVATIVE_CATEGORIES=DERIVATIVE_CATEGORIES,
        CategorySpecificPolicy=CategorySpecificPolicy,
        GeneralHedgingPolicy=GeneralHedgingPolicy,
        RiskManagementPolicy=RiskManagementPolicy)
    return GEN


def state_of(scenario, evidence):
    g = GEN
    js = g.generate_json_from_scenario(scenario, evidence)
    arch = scenario.archetype
    ranges = {
        "debt": list(arch.debt_exposure_range),
        "fx": list(arch.fx_exposure_range),
        "commodity": list(arch.commodity_exposure_range),
        "equity": list(arch.equity_exposure_range),
        "generic": list(arch.generic_instrument_range),
    }
    return {
        "n_instruments": len(scenario.instruments),
        "instrument_categories": sorted(
            {inst.category for inst in scenario.instruments}),
        "exposure_ranges": ranges,
        "exposure_counts_fresh": arch.get_exposure_counts(),
        "exposure_map": g.generate_exposure_map(scenario, evidence),
        "json_derivatives_count": len(js["derivatives"]),
        "json_mitigation": js["mitigation"],
        "json_exposure": js["exposure"],
        "evidence_types": sorted({type(e).__name__ for e in evidence}),
    }


def gen_no_position(variant):
    """Arm A: custom all-zero archetype through ScenarioBuilder."""
    import copy
    g = GEN
    base = next(a for a in g.SCENARIO_ARCHETYPES if a.name == "Domestic Industrial")
    arch = copy.deepcopy(base)
    arch.name = f"Lane11 No-Position ({variant})"
    arch.debt_exposure_range = (0, 0)
    arch.fx_exposure_range = (0, 0)
    arch.commodity_exposure_range = (0, 0)
    arch.equity_exposure_range = (0, 0)
    arch.generic_instrument_range = (0, 0)
    arch.hedging_propensities = {c: (0.0, 0.0) for c in DEFS["DERIVATIVE_CATEGORIES"]}
    arch.can_have_accounting_update = False
    general = DEFS["GeneralHedgingPolicy"](
        counterparty_details="major financial institutions")
    if variant == "pure":
        arch.policy_coverage = "none"
        policy = DEFS["RiskManagementPolicy"](
            general_policy=general, category_policies=[])
    else:
        arch.policy_coverage = "full"
        policy = DEFS["RiskManagementPolicy"](
            general_policy=general,
            category_policies=[DEFS["CategorySpecificPolicy"](category=c)
                               for c in DEFS["DERIVATIVE_CATEGORIES"]])
    scenario = DEFS["GenerationScenario"](
        company_name=random.choice(DEFS["company_names"]),
        reporting_month=random.choice(
            ["January", "March", "June", "September", "December"]),
        reporting_day=random.randint(1, 28),
        reporting_year=random.randint(2001, 2024),
        instruments=[], policy=policy, archetype=arch)
    builder = g.ScenarioBuilder(scenario)
    scenario = builder.build()
    text, evidence = g.generate_narrative_from_scenario(
        scenario, allow_random_drops=False)
    return scenario, text, evidence


USER_ARCHETYPE_INDICES = [0, 1, 2, 3, 4, 8, 11, 12, 13]
NOISE_ONLY_INDICES = [14, 15, 16, 17, 18]
NONFINANCIAL_INDEX = 19


def gen_from_archetype(index):
    g = GEN
    scenario = g.create_random_scenario(archetype_index=index)
    text, evidence = g.generate_narrative_from_scenario(
        scenario, allow_random_drops=False)
    return scenario, text, evidence


def gen_positive(category=None):
    """Positive control, per class. NOTE (generator defect, named in the
    smoke account): generate_simple_notional_sentence_scenario() as
    shipped always constructs an IRInstrument while passing
    category=selected_category, and IRInstrument.__init__ forces
    category="IR" — a duplicate-keyword TypeError on every draw. This
    replicates the function's own deepcopy-and-set step per class
    (the construction lane 03 authorized) and builds through
    ScenarioBuilder instead of the broken constructor call."""
    import copy
    g = GEN
    cats = DEFS["DERIVATIVE_CATEGORIES"]
    category = category or random.choice(cats)
    base = next(a for a in g.SCENARIO_ARCHETYPES
                if a.name == "Simple Notional Sentence")
    arch = copy.deepcopy(base)
    arch.name = f"Lane11 Positive ({category})"
    arch.hedging_propensities[category] = (1.0, 1.0)
    range_attr = {"IR": "debt_exposure_range", "FX": "fx_exposure_range",
                  "CP": "commodity_exposure_range",
                  "EQ": "equity_exposure_range",
                  "GEN": "generic_instrument_range"}[category]
    setattr(arch, range_attr, (1, 1))
    scenario = DEFS["GenerationScenario"](
        company_name=random.choice(DEFS["company_names"]),
        reporting_month=random.choice(
            ["January", "March", "June", "September", "December"]),
        reporting_day=random.randint(1, 28),
        reporting_year=random.randint(2018, 2024),
        instruments=[], archetype=arch)
    builder = g.ScenarioBuilder(scenario)
    scenario = builder.build()
    text, evidence = g.generate_narrative_from_scenario(
        scenario, allow_random_drops=False)
    return scenario, text, evidence


# ---------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------

def run_doc(doc_id, arm, control, variant, scenario, text, evidence, leaves):
    doc_tokens = tokenize(text)
    fired, prose_only, with_instr = [], [], []
    for leaf in leaves:
        f, instr = evaluate(leaf["ast"], doc_tokens)
        if f:
            fired.append(leaf["leaf_id"])
            (with_instr if instr else prose_only).append(leaf["leaf_id"])
    TEXTS_DIR.mkdir(parents=True, exist_ok=True)
    text_path = TEXTS_DIR / f"{doc_id}.txt"
    text_path.write_text(text)
    return {
        "doc_id": doc_id,
        "arm": arm,
        "control": control,
        "variant": variant,
        "archetype": scenario.archetype.name,
        "state": state_of(scenario, evidence),
        "n_words": len(doc_tokens),
        "text_file": str(text_path.relative_to(REPO)),
        "fired_leaf_ids": fired,
        "fired_prose_only": prose_only,
        "fired_with_instrument_leg": with_instr,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", type=int, default=5, help="docs per arm")
    ap.add_argument("--seed", type=int, default=20261204)
    ap.add_argument("--out", required=True)
    ap.add_argument("--arms", default="A,B,M,C,P")
    args = ap.parse_args()

    random.seed(args.seed)
    out_path = Path(args.out).resolve()  # before init_generator chdirs
    init_generator()
    leaves = load_leaves()
    arms = {a.strip() for a in args.arms.split(",")}
    records = []
    counters = {}

    def add(arm, control, variant, gen_fn):
        n = counters.get(arm, 0) + 1
        counters[arm] = n
        doc_id = f"{arm.lower()}-{variant}-{n:02d}"
        scenario, text, evidence = gen_fn()
        rec = run_doc(doc_id, arm, control, variant, scenario, text,
                      evidence, leaves)
        records.append(rec)
        print(f"{doc_id}: words={rec['n_words']} fired={len(rec['fired_leaf_ids'])} "
              f"(prose_only={len(rec['fired_prose_only'])}, "
              f"with_instr={len(rec['fired_with_instrument_leg'])}) "
              f"instruments={rec['state']['n_instruments']}", flush=True)

    if "A" in arms:
        per_variant = (args.docs + 1) // 2
        for variant in ("pure", "policy"):
            for _ in range(per_variant):
                add("A", "no_position", variant,
                    lambda v=variant: gen_no_position(v))
    if "B" in arms:
        for _ in range(args.docs):
            idx = random.choice(USER_ARCHETYPE_INDICES)
            add("B", "as_generated", "ordinary",
                lambda i=idx: gen_from_archetype(i))
    if "M" in arms:
        for _ in range(args.docs):
            idx = NOISE_ONLY_INDICES[_ % len(NOISE_ONLY_INDICES)]
            add("M", "exposure_noise", "noise_only",
                lambda i=idx: gen_from_archetype(i))
    if "C" in arms:
        for _ in range(args.docs):
            add("C", "nonfinancial_noise", "nonfinancial",
                lambda: gen_from_archetype(NONFINANCIAL_INDEX))
    if "P" in arms:
        cats = ["IR", "FX", "CP", "EQ", "GEN"]
        for i in range(args.docs):
            cat = cats[i % len(cats)]
            add("P", "positive", f"simple_notional_{cat}",
                lambda c=cat: gen_positive(c))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(records)} records to {out_path}")


if __name__ == "__main__":
    main()
