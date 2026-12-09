"""The censused populations of record for the Stage A run:
PopulationEntry records for the anchor sets, matrices, class
forms, and tree compositions the censuses disposition, beyond
the battery and the sentence structures (stage_a_templates)."""

from __future__ import annotations

from dataclasses import dataclass

from derivative_user.engine.families.twostage import (
    Slot,
    SlotRole,
    TemplateNode,
)


@dataclass(frozen=True, slots=True)
class PopulationEntry:
    """One censused form beyond the battery and the structures:
    a node to lower, material to carry as a named set, or a
    named refusal/gap. Grouped entries carry their census count."""

    name: str
    cls: str
    census_disposition: str
    node: TemplateNode | None = None
    substitutions: tuple[dict[str, TemplateNode], ...] = ()
    material: tuple[str, ...] = ()
    material_kind: str = ""
    refusal_fact: str | None = None
    refusal_detail: str = ""
    obligations: tuple[str, ...] = ()
    count: int = 1


def _instrument_slot() -> TemplateNode:
    return TemplateNode.slot_node(
        Slot("instrument", "instrument", SlotRole.INSTRUMENT, binds="instrument")
    )


def ir_anchor_set() -> tuple[PopulationEntry, ...]:
    entries: list[PopulationEntry] = []
    slot = _instrument_slot()
    for anchor in ("notional", "designated", "outstanding"):
        for width in (20, 35):
            entries.append(
                PopulationEntry(
                    name=f"ir.anchor.{anchor}@{width}",
                    cls="ir",
                    census_disposition="lowers-clean",
                    node=TemplateNode.near(slot, TemplateNode.term(anchor), width),
                    substitutions=(
                        {"instrument": TemplateNode.term("swap")},
                        {"instrument": TemplateNode.term("swaps")},
                    ),
                )
            )
    for width in (20, 35):
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.fair_value@{width}",
                cls="ir",
                census_disposition="lowers-with-loss",
                node=TemplateNode.near(slot, TemplateNode.phrase("fair value"), width),
                substitutions=(
                    {"instrument": TemplateNode.term("swap")},
                    {"instrument": TemplateNode.term("swaps")},
                ),
                obligations=(
                    "phrase position unbound at document level "
                    "(Stage B sentence-scope binding)",
                ),
            )
        )
    probes20 = (
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("notional"), 20),
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("designated"), 20),
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("outstanding"), 20),
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.phrase("fair value"), 20),
    )
    probes35 = tuple(TemplateNode.near(p.children[0], p.children[1], 35) for p in probes20)
    for width, probes in ((20, probes20), (35, probes35)):
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.any@{width}",
                cls="ir",
                census_disposition="lowers-clean (composition)",
                node=TemplateNode.or_(*probes),
            )
        )
        entries.append(
            PopulationEntry(
                name=f"ir.anchor.ge2@{width}",
                cls="ir",
                census_disposition="lowers-clean (composition)",
                node=TemplateNode.count_distinct(list(probes), 2),
                obligations=(
                    "verdict tier: the >=2-anchor gate (panel fp 0 "
                    "at width 20) — distinctness pinned by the F2 "
                    "form in the contracts and the CountDistinct "
                    "arm in the evaluator",
                ),
            )
        )
    for family, phrase in (
        ("callable", "callable swap"),
        ("cms", "constant maturity swap"),
    ):
        entries.append(
            PopulationEntry(
                name=f"ir.draw.{family}",
                cls="ir",
                census_disposition="lowers-with-loss (draw family)",
                node=TemplateNode.near(slot, TemplateNode.term("notional"), 20),
                substitutions=({"instrument": TemplateNode.phrase(phrase)},),
                obligations=(
                    "population form: zero register gold — a draw "
                    "source, not a detector; the quoted instrument "
                    "phrase lowers by the standing re-expression",
                ),
            )
        )
    entries.append(
        PopulationEntry(
            name="ir.exited-cell",
            cls="ir",
            census_disposition="detector gap",
            refusal_fact="detector-gap",
            refusal_detail=(
                "no anchor or combination priced an EXITED "
                "separation in passes 1-3; the cell stands as a "
                "gap with its source named, not papered over "
                "with a spotter"
            ),
        )
    )
    entries.append(
        PopulationEntry(
            name="ir.verb-family",
            cls="ir",
            census_disposition="lowers-with-loss",
            node=TemplateNode.near(TemplateNode.phrase("entered into"), slot, 35),
            substitutions=({"instrument": TemplateNode.term("swap")},),
            obligations=(
                "the NEAR(35) proximity rides as a Stage B "
                "NearJoin obligation over the phrase and "
                "instrument span sets; the anchor leg is the IR "
                "instrument token set — the prefix alone does not "
                "anchor (927 docs, P .439 without the composition)",
                "negation is a forbidden link by construction: a "
                "negator between subject and verb puts the span "
                "outside the phrase set, so no negated statement "
                "satisfies the path",
                "era split unpriced in the record for this "
                "family: carried unpriced across eras, not as "
                "all-era",
            ),
            count=16,
        )
    )
    return tuple(entries)


def cp_population() -> tuple[PopulationEntry, ...]:
    slot = TemplateNode.slot_node(
        Slot("specific", "instrument", SlotRole.INSTRUMENT, binds="specific")
    )
    return (
        PopulationEntry(
            name="cp.matrix.single-token",
            cls="cp",
            census_disposition="lowers-clean (70 cells)",
            node=TemplateNode.near(slot, TemplateNode.term("swaps"), 15),
            substitutions=({"specific": TemplateNode.term("gold")},),
            obligations=(
                "representative draw lowered; the family's form "
                "is the bare NEAR at width 15 for every "
                "single-token specific x suffix cell",
                "cotton's 5 cells lower clean in form and stand "
                "as unpriced candidates (no price yet)",
                "era price: in the ASU era no suffix form spots "
                "CP at any width — ASU cells price as draw "
                "sources, not detectors",
            ),
            count=70,
        ),
        PopulationEntry(
            name="cp.matrix.multi-token",
            cls="cp",
            census_disposition="lowers-with-loss (15 cells)",
            node=TemplateNode.near(TemplateNode.phrase("crude oil"), TemplateNode.term("swaps"), 15),
            obligations=(
                "the flat cascade: phrase leg + bare suffix NEAR "
                "under AND — the phrase cannot sit inside NEAR",
            ),
            count=15,
        ),
        PopulationEntry(
            name="cp.pooled-anchors",
            cls="cp",
            census_disposition="lowers-clean",
            node=TemplateNode.near(TemplateNode.term("gold"), TemplateNode.term("swaps"), 8),
            obligations=(
                "the family: specific/related x {swaps, "
                "contracts, instruments} at widths 8/20 — "
                "representative form lowered; specifics context "
                "uniformly stronger than related-words context at "
                "the same width",
            ),
            count=12,
        ),
        PopulationEntry(
            name="cp.prefix-family",
            cls="cp",
            census_disposition="lowers-with-loss, adoption-gated",
            node=TemplateNode.and_(
                TemplateNode.phrase("enter into"),
                TemplateNode.near(TemplateNode.term("gold"), TemplateNode.term("swaps"), 15),
            ),
            obligations=(
                "no prefixed CP count stands in the counted "
                "master: the family is unmeasured on EFTS and "
                "the re-expression is the priced candidate whose "
                "adoption is the register's act",
                "permissive forms ('may use', 'may enter into') "
                "are excluded from the prefix inventory — as "
                "standalone forms they are modal-only and refuse "
                "unanchored",
            ),
        ),
        PopulationEntry(
            name="cp.options-anchor",
            cls="cp",
            census_disposition="lowers-with-loss",
            node=TemplateNode.near(TemplateNode.term("gold"), TemplateNode.term("options"), 8),
            obligations=(
                "second join: a hedging/derivative anchor within "
                "20 of the option form — a Stage B NearJoin "
                "obligation (agriculture+metals P 1.000 / R .081; "
                "the second join lifts metals .750 -> 1.000)",
            ),
        ),
        PopulationEntry(
            name="cp.mechanism-vocabulary",
            cls="cp",
            census_disposition="refuses (unanchored) standalone",
            refusal_fact="anchor-missing",
            refusal_detail=(
                "strike, exotic, barrier, knock-in/out, lookback, "
                "asian: no derivative-core or class leg of its "
                "own (standalone P .411, never spots CP alone); "
                "it compiles only as a context leg inside the "
                "options composition, whose anchor leg is the "
                "specific"
            ),
            material=(
                "token(strike)",
                "token(barrier)",
                "token(lookback)",
                "token(asian)",
            ),
            material_kind="context-leg",
        ),
        PopulationEntry(
            name="cp.bare-form-anchors",
            cls="cp",
            census_disposition="lowers-with-loss / lowers-clean (family)",
            material=(
                "phrase(futures contracts)",
                "phrase(forward contracts)",
            ),
            material_kind="bare-form-anchor",
            obligations=(
                "futures stance form: target FUTURES_STANCE "
                "(R-B11) — the stance split is a chain read; the "
                "raw futures phrase (P .679) is not the detector "
                "against the stance form's .875",
                "pre-2001 count anchors (COUNT over battery hit "
                "sets, T>=6 -> P .721 / R 1.000) and the 38-form "
                "pre-2001 extraction shortlist (union P .842 / "
                "R .941) are evaluation forms and era-bound "
                "phrase sets, carried with the family",
                "designation language: FAS 133 onward only (the "
                "IR designated era bound, carried identically)",
            ),
        ),
        PopulationEntry(
            name="cp.negative-anchors",
            cls="cp",
            census_disposition="refuses (priced)",
            node=TemplateNode.term("contracts"),
            obligations=(
                "bare suffixes collapse after pre-2001 "
                "(instruments P .297, contracts .296, swaps "
                ".393; ASU-era .027/.027/.000): a leaf on a bare "
                "suffix is a leaf on the FP mass; the generic "
                "nouns additionally carry no derivative leg in "
                "bare form — both grounds named",
            ),
        ),
    )


def fx_population() -> tuple[PopulationEntry, ...]:
    family_probes = (
        TemplateNode.and_(TemplateNode.term("currency"), TemplateNode.term("forward")),
        TemplateNode.and_(TemplateNode.term("currency"), TemplateNode.term("option")),
        TemplateNode.and_(TemplateNode.phrase("foreign exchange"), TemplateNode.term("swap")),
        TemplateNode.and_(TemplateNode.phrase("foreign currency"), TemplateNode.term("forward")),
    )
    return (
        PopulationEntry(
            name="fx.gate.ge2@35",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=TemplateNode.count_distinct(list(family_probes), 2),
            obligations=(
                "the gate is carrier AND this count: the "
                "carrier set is the battery's fx leaf set "
                "(lowers-clean as a leaf set, recall-complete on "
                "both fixture bases); verdict tier P .960 / "
                "R .906, INACTIVE 0/116",
            ),
        ),
        PopulationEntry(
            name="fx.gate.ge2@20",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=TemplateNode.count_distinct(list(family_probes), 2),
            obligations=(
                "carrier AND this count at width 20: P .956 / "
                "R .811 (the probes' widths are the family "
                "forms'; the gate's priced width rides the "
                "firing plan's data, F4)",
            ),
        ),
        PopulationEntry(
            name="fx.gate.any@20",
            cls="fx",
            census_disposition="lowers-clean (composition), post-2001",
            node=TemplateNode.or_(*family_probes),
            obligations=(
                "carrier AND any-anchor at width 20: recall tier, P .944 / R .962",
            ),
        ),
        PopulationEntry(
            name="fx.gate.pre2001",
            cls="fx",
            census_disposition="refuses (priced), pre-2001",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "the same gates refuse pre-2001 on price: >=2 "
                "@35 keeps only 18/30 ACTIVE, any-anchor @20 "
                "19/30; the FAS 133 designation vocabulary the "
                "gates lean on does not exist in that era — the "
                "pre-2001 gated cell is a named detection-matrix "
                "gap (carrier-only stands)"
            ),
            count=2,
        ),
        PopulationEntry(
            name="fx.exchange-family",
            cls="fx",
            census_disposition="refuses (priced) as evidence",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "the exchange-family union re-prices post-2001 "
                "at P .402, firing 65/116 INACTIVE — the tree's "
                "largest false mass; carried as context "
                "vocabulary, never emitted evidence"
            ),
            material=("phrase(foreign exchange)",),
            material_kind="context-set",
        ),
        PopulationEntry(
            name="fx.survivor.forward-foreign",
            cls="fx",
            census_disposition="lowers-clean",
            node=TemplateNode.phrase("forward foreign"),
        ),
        PopulationEntry(
            name="fx.survivor.exchange-contracts",
            cls="fx",
            census_disposition="lowers-clean (census); see step record",
            node=TemplateNode.phrase("exchange contracts"),
        ),
        PopulationEntry(
            name="fx.generic.forward-contracts",
            cls="fx",
            census_disposition="refuses (priced) as a verdict form",
            node=TemplateNode.phrase("forward contracts"),
            obligations=(
                "R-B12: generic forms are inputs to combinations, "
                "full stop — never a standalone verdict query; "
                "inside a combination its anchor leg is the "
                "currency-context set (P .656/.435 bare across eras)",
            ),
        ),
        PopulationEntry(
            name="fx.generic.futures-contracts",
            cls="fx",
            census_disposition="refuses (priced) as a verdict form",
            node=TemplateNode.phrase("futures contracts"),
            obligations=(
                "R-B12: input to combinations only (P .462/.211 bare across eras)",
            ),
        ),
        PopulationEntry(
            name="fx.specifics-conjunction",
            cls="fx",
            census_disposition="lowers-clean (conjunction form)",
            node=TemplateNode.near(TemplateNode.term("euro"), TemplateNode.term("hedging"), 20),
            obligations=(
                "the 12 currency specifics' compiled form is "
                "the conjunction only: specifics NEAR(20) "
                "hedging/derivative (P .844 post-2001), whose "
                "anchor leg is the hedging/derivative leg; the "
                "bare specifics union is a draw specification "
                "that would refuse unanchored as an emitted query",
            ),
            count=12,
        ),
        PopulationEntry(
            name="fx.exited-gap",
            cls="fx",
            census_disposition="named gap",
            refusal_fact="detector-gap",
            refusal_detail=(
                "the carrier fires both post-2001 EXITED "
                "register docs; no tree form priced separates "
                "EXITED from ACTIVE"
            ),
        ),
        PopulationEntry(
            name="fx.specimen.7084",
            cls="fx",
            census_disposition="lowers-with-loss",
            node=TemplateNode.and_(
                TemplateNode.phrase("forward contracts"),
                TemplateNode.phrase("foreign currency"),
            ),
            obligations=(
                "the R-D4 era-prose combination (generic "
                "instruments AND currency context AND "
                "present-tense use over a stated anchor-date "
                "position): the boundary against programme "
                "boilerplate is a decision-stage read the chain "
                "does not price",
            ),
        ),
        PopulationEntry(
            name="fx.specimen.1193125",
            cls="fx",
            census_disposition="lowers-with-loss",
            node=TemplateNode.and_(
                TemplateNode.term("swap"),
                TemplateNode.or_(TemplateNode.term("notional"), TemplateNode.phrase("fair value")),
            ),
            obligations=(
                "the cross-section keeper: a filing-level JOIN "
                "(carrier AND (notional OR fair-value phrase) "
                "anywhere in the filing) — a document-level "
                "Intersect composition, expressly not a "
                "NearJoin; section/span scope is exactly what "
                "this form gives up",
            ),
        ),
    )


def eq_population() -> tuple[PopulationEntry, ...]:
    def pair(
        name: str,
        left: TemplateNode,
        right: TemplateNode,
        width: int,
        disposition: str,
        obligations: tuple[str, ...] = (),
    ) -> PopulationEntry:
        return PopulationEntry(
            name=name,
            cls="eq",
            census_disposition=disposition,
            node=TemplateNode.and_(left, right),
            obligations=(
                f"the priced pair form is a Stage B NearJoin({width}) "
                "over these two sets, target ISSUER_SIDE; the "
                "leaf-level NEAR chaining two anchor tokens "
                "refuses under the merged loose-anchor rule",
                *obligations,
            ),
        )

    return (
        pair(
            "eq.pair.warrant-derivative",
            TemplateNode.term("warrant"),
            TemplateNode.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.warrant-liability",
            TemplateNode.term("warrant"),
            TemplateNode.term("liability"),
            20,
            "lowers-clean (pair form)",
            (
                "the one INACTIVE fire is a stale-history "
                "mechanism (warrant FV disclosure ended Feb 2013): "
                "the chain carries the year obligation — evidence "
                "year read against the disclosure era",
            ),
        ),
        pair(
            "eq.pair.warrant-fairvalue",
            TemplateNode.term("warrant"),
            TemplateNode.phrase("fair value"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.warrant-level3",
            TemplateNode.term("warrant"),
            TemplateNode.phrase("level 3"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.stockopt-derivative",
            TemplateNode.phrase("stock options"),
            TemplateNode.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.pair-derivative",
            TemplateNode.term("options"),
            TemplateNode.term("derivative"),
            20,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.equity-swap",
            TemplateNode.term("equity"),
            TemplateNode.term("swap"),
            5,
            "lowers-clean (pair form)",
        ),
        pair(
            "eq.pair.convertible-hedge",
            TemplateNode.term("convertible"),
            TemplateNode.term("hedge"),
            20,
            "lowers-with-loss (pair form)",
            (
                "its specimen fire is the subsequent-event "
                "mis-year (Jan 2018 transactions in the FY2017 "
                "filing): the year-anchor hop rides the chain — "
                "evidence year = filing year",
            ),
        ),
        PopulationEntry(
            name="eq.pair.stockopt-blackscholes",
            cls="eq",
            census_disposition="refuses (unanchored) as evidence",
            refusal_fact="anchor-missing",
            refusal_detail=(
                "stock options + a valuation-model name carry "
                "no derivative leg; fires 6/8 INACTIVE — context "
                "mass only"
            ),
            material=("phrase(stock options)", "phrase(black-scholes)"),
            material_kind="context-set",
        ),
        PopulationEntry(
            name="eq.contract-keeps",
            cls="eq",
            census_disposition="lowers-clean (14 phrase forms)",
            material=(
                "form(trs)",
                "form(equity_swap)",
                "form(equity_derivative)",
                "form(fwd_own_shares)",
                "form(asr)",
                "form(capped_call)",
                "form(call_spread)",
                "form(conv_hedge)",
                "form(variance_vol_swap)",
                "form(equity_hedge)",
                "form(own_share_derivative)",
                "form(purchased_options_stock)",
                "form(equity_contract)",
                "form(index_instrument)",
            ),
            material_kind="phrase-form",
            obligations=(
                "phrase leaves of the eq-pass1 record, carried "
                "by form id (their texts stand in that record; "
                "several — asr, capped_call, call_spread — are "
                "the battery's eq operand material); conv_hedge "
                "keeps with the year-anchoring caveat (the "
                "subsequent-event mechanism)",
                "priced caveat: the register holds zero ACTIVE "
                "EQ-contract specimens — the keeps rest on "
                "population rates and INACTIVE-side behaviour",
            ),
            count=14,
        ),
        PopulationEntry(
            name="eq.keep-with-review",
            cls="eq",
            census_disposition="population leaves, not detectors (2)",
            material=("form(equity_linked)", "form(equity_linked_notes)"),
            material_kind="phrase-form",
            obligations=(
                "not build-ready until pass 2's body "
                "adjudication: as often issued structured "
                "products (issuer side) as held investments",
            ),
            count=2,
        ),
        PopulationEntry(
            name="eq.issuer-category",
            cls="eq",
            census_disposition="lowers-clean, target ISSUER_SIDE (5)",
            material=(
                "form(warrant_deriv_liab)",
                "form(warrant_liab)",
                "form(warrant_classified_liab)",
                "form(warrant_accounted_liab)",
                "form(embedded_conv)",
            ),
            material_kind="phrase-form",
            obligations=(
                "chains target ISSUER_SIDE; embedded_conv's "
                "bifurcated read targets EMBEDDED_BIFURCATED "
                "where the filing bifurcates (R-B7's gate rides "
                "the chain, not the leaf)",
            ),
            count=5,
        ),
        PopulationEntry(
            name="eq.caption-forms",
            cls="eq",
            census_disposition="context only, never class keeps (3)",
            material=(
                "form(cap_gain_warrant)",
                "form(cap_warrants_outstanding)",
                "form(cap_derivative_liabilities)",
            ),
            material_kind="context-set",
            obligations=(
                "captions are class-blind: they prove a "
                "derivative liability exists, never its class; "
                "cap_derivative_liabilities carries a "
                "derivative-core leg but no class leg and is "
                "carried as a context set, not an emitted class "
                "query",
            ),
            count=3,
        ),
        PopulationEntry(
            name="eq.contamination",
            cls="eq",
            census_disposition="NOT-gate sets only (10)",
            material=(
                "form(stock_option_bare)",
                "form(share_based_comp)",
                "form(warrant_bare)",
                "form(outstanding_shares)",
                "form(black_scholes)",
                "form(rsu)",
                "form(convertible_bare)",
                "form(sar)",
                "form(espp)",
                "form(options_and_warrants)",
            ),
            material_kind="not-gate-set",
            obligations=(
                "their working form is a document-level "
                "Difference (NOT-gate over comp sections) with a "
                "positive context requirement; as positive "
                "evidence every one refuses — they are the flood",
            ),
            count=10,
        ),
        PopulationEntry(
            name="eq.composite.comp",
            cls="eq",
            census_disposition="refuses (priced/vacuous)",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "comp_composite fires 1,000/1,000 bodies — a measure of nothing"
            ),
        ),
        PopulationEntry(
            name="eq.composite.val-models",
            cls="eq",
            census_disposition="context mass (69.4%)",
            material=("form(val_models_composite)",),
            material_kind="context-set",
            obligations=(
                "the same placement the structures record gives "
                "VAL_MODEL: context mass with its subject-hit "
                "anchor leg",
            ),
        ),
        PopulationEntry(
            name="eq.bare-refused",
            cls="eq",
            census_disposition="refuses (priced) (2)",
            refusal_fact="priced-refusal",
            refusal_detail=(
                "hedge_transactions_bare: generic cross-class "
                "boilerplate (7.2%, 2/8 INACTIVE fires) — core "
                "context at most; equity_option bare: "
                "investment/comp ambiguity — only "
                "derivative-context variants are admissible and "
                "the Layer 2 forms cover the separable part"
            ),
            count=2,
        ),
    )


def tree_population() -> tuple[PopulationEntry, ...]:
    anchor_probes = (
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("notional"), 20),
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("designated"), 20),
        TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("outstanding"), 20),
    )
    return (
        PopulationEntry(
            name="tree.mc1-ir",
            cls="ir",
            census_disposition="ADOPTED (P .914 / R .252)",
            node=TemplateNode.and_(
                TemplateNode.phrase("interest rate swaps"),
                TemplateNode.count_distinct(list(anchor_probes), 2),
            ),
            obligations=(
                "MC-1's form: anchor AND path >=2 AND position "
                "pair — the position pair rides this composition "
                "as its Stage B path obligation (the menu chain "
                "is the only adopted conjunction detector; the "
                "clique is not the earning form, and chain-only "
                "= 0 in every other class)",
            ),
        ),
        PopulationEntry(
            name="tree.jx-pairs",
            cls="gen",
            census_disposition="guard/fence pairs (60 intake, 57 do not stand)",
            material=("form(j-x-pairs)",),
            material_kind="fence-pair-set",
            obligations=(
                "the J-X guard/fence pairs are a distinct "
                "object from the menu chains: 60 intake pairs, "
                "57 do not stand in the landed set; the v2.6/"
                "v2.8 '12 per class' conjunction sets are these "
                "pairs (INACTIVE_KILL), not detector conjunctions",
            ),
            count=60,
        ),
        PopulationEntry(
            name="tree.matrix.form-cells",
            cls="gen",
            census_disposition="FORM (87 cells)",
            obligations=(
                "the detection matrix's FORM cells lower "
                "through the class family entries of this "
                "population (anchor sets, gates, matrices, "
                "views); the matrix is a view over those "
                "lowerings, not a second population of forms",
            ),
            count=87,
        ),
        PopulationEntry(
            name="tree.matrix.gap-cells",
            cls="gen",
            census_disposition="GAP (55 cells, incl. 5 by anchor refusal)",
            refusal_fact="gap",
            refusal_detail=(
                "cells with no priced form: 50 by absence of a "
                "priced detector (named gaps — the FX pre-2001 "
                "gate, the IR/FX EXITED cells among them) and 5 "
                "by the compile-time anchor refusal"
            ),
            count=55,
        ),
        PopulationEntry(
            name="tree.matrix.na-cells",
            cls="gen",
            census_disposition="n/a (8 cells)",
            count=8,
        ),
    )
