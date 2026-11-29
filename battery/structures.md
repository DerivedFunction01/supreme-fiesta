# Sentence-structure templates — extracted from acct-cik as data

## Findings first

- **36 structures extracted**: 30 sentence-level `EvidenceReason` tags, the ZERO structure (a `NoiseReason` in source; the plan promotes it to affirmative INACTIVE evidence), and 5 paragraph-level views.
- **22 have a direct EFTS form** (a single NEAR probe, a PHRASE/TERM leaf, or a NEAR probe + filing-level subject AND under the weak-subject dual rule). **6 are composite**: their sentence template joins three ends (verb + instrument + value, or maturity + value), and EFTS's binary NEAR can only approximate the conjunction as two NEAR hit sets ANDed at filing level. **3 are contingent-only** (below). The 5 views are not probes at all — they are set-algebra rollups over the tag probe sets, i.e. tree nodes, not leaves.
- **Contingent-only (3):**
  - **TABLE** — not a sentence template at all: acct-cik fires it off a structural token (` T_`) inserted when its table processor linearizes a table. EFTS cannot see table structure or the token. The plan's position-table vocabulary probes are an approximation, not this tag's form; true TABLE evidence is the contingent partitioning stage's first candidate.
  - **PNL_REC** — declared in the enum and consumed by the paragraph rollup (PNL_REC + quant → FLOWDQ), but **no checker in the scout clone ever assigns it**. No template exists in source to translate.
  - **UNCAT** — the fallback when no template matches; by definition it has no template. It is the residue counter, not a probe.
- **Structure not determinable from source (1): PNL_REC** (above). One further gap: TABLE's killer set is nowhere stated in source — acct-cik never subjects the structural marker to its killer logic; the Tier 1 placement is the plan survival matrix's, not acct-cik's.
- Every other tag's template, tier, and killers are stated in acct-cik's own code: the taxonomy and logic sets in `defs/prefiltered_lib.py` (`EvidenceReason`, `STRONG_EVIDENCE`, `FLOW_EVIDENCE`, `TIME_KILLED_EVIDENCE`, `POLICY_KILLED_EVIDENCE`, `FLUFF_EVIDENCE`, `IMMATERIAL_KILLED_EVIDENCE`, the `*_KILLERS` sets, `mark_as_evidence`) and the assigning checkers in `prefilter_evidence.py` (sibling of `defs/` in `database_filter/`), with ZERO assigned in `prefilter_tagging.py::get_quantitative_noise_reason`.
- Conventions used below. **Subject classes**: *strict* = a STRICT instrument match (`is_strict_derivative`), or *specific* = STRICT or per-class SOFT instrument mention plus an active/passive verb (`verbs.is_specific`); *weak* = a derivative mention only via generic nouns ("contracts", "agreements") with no specificity. **Year component "relevant year"** = a year token in the sentence ≥ the filing's reporting year (acct-cik's test is `any(y >= reporting_year)` — a floor, not an equality, and not a year-end date). **Widths**: no template fixes a numeric width; acct-cik's window is the sentence. NEAR widths are the fixture-mining parameter (QUERY-TREE-PLAN.md), not part of the template.

## Tier 1 strong — dies to nothing (source: "Overrides ALL Noise")

Killers for every row in this table: none of TERM / TIME-HIST / NEG / ZERO / POT / POLICY-DEF / IMM.

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| AS_YEAR | strict/specific | date/state: active-state descriptor ("outstanding", "open", "current"), active preposition ("as of", "at year-end", "at the end of"), or possession verb + active/passive verb | relevant year, or a current-state descriptor with no year | NEAR(instrument, date/state anchor) — direct; wired to Tier 2 output per the plan's smoking-gun mapping |
| MAT_FUT | strict | maturity: maturity/termination verb family + a year | future year (≥ reporting year) required | NEAR(instrument, maturity anchor) + year tokens evaluated locally (EFTS cannot compare years) — direct with a local year filter |
| MAT_FUT_NV | strict | maturity verb + notional value anchor (both in one sentence) | future year | Composite: NEAR(instrument, maturity) ∩ NEAR(instrument, "notional") at filing level — approximates the one-sentence conjunction |
| MAT_FUT_FV | strict | maturity verb + fair-value anchor | future year | Composite, as MAT_FUT_NV with the fair-value anchor |
| MAT_FUT_V | strict | maturity verb + generic value anchor | future year | Composite, as MAT_FUT_NV with the generic value anchor |
| NVY | any mention (notional branch is not strictness-gated in source) | value: "notional" / contract-face-par amount-value-volume + an extracted quantity | relevant year | NEAR(instrument, "notional") + year leaf read locally — direct |
| FVY | strict/specific | value: "fair value" family (fair value, carrying amount/value, mark-to-market, market/instrument/asset/liability value, valuation) + quantity | relevant year | NEAR(instrument, "fair value") + local year read — direct |
| VY | specific only | value: generic quantity, gated on an active/passive verb or a trading-value term (spot/strike/exercise/market/settlement price) | relevant year | NEAR(instrument, value anchor) — direct |
| TABLE | n/a — structural | table-linearization token ` T_` in the text (and content not "sophisticated") | n/a | **No EFTS form — contingent-stage candidate** (position-table vocabulary probes are the plan's approximation, not this tag) |

## Tier 1.5 flow — dies to TERM only (`FLOW_KILLERS = {TERM}`; immune to TIME/HIST and POLICY per source)

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| ACT_YEAR | strict/specific | use-verb: transaction verb + active/passive verb | relevant year | NEAR(transaction verb, instrument) + local year read — direct |
| ACT_NV_YEAR | strict/specific | transaction verb + notional anchor + quantity | relevant year | Composite: NEAR(transaction verb, instrument) ∩ NEAR(instrument, "notional") at filing level |
| ACT_FV_YEAR | strict/specific | transaction verb + fair-value anchor + quantity | relevant year | Composite, with the fair-value anchor |
| ACT_V_YEAR | specific | transaction verb + generic value anchor + quantity | relevant year | Composite, with the generic value anchor |

## Tier 2 medium — dies to TERM, TIME/HIST, NEG, ZERO (`TIME_KILLERS` = TERM, TIME, HIST_BLOCK, NEG, ZERO, AOCI); survives POT and POLICY/DEF; IMM kills short evidence only, and in source the IMM set names BS_LOC and VAL_MODEL from this tier

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| CONT_USE | strict/specific | use-verb: active verb ("use", "hold"), or passive-past ("were held") | absent — the absence is the tier | NEAR(use-verb, instrument) — direct |
| NVNY | any mention | value: notional anchor + quantity | absent / no relevant year | NEAR(instrument, "notional") — direct (same probe as NVY; the tier split is made at evaluation by the year read) |
| FVNY | strict/specific | value: fair-value anchor + quantity | absent / no relevant year | NEAR(instrument, "fair value") — direct |
| VNY | specific | value: generic quantity + active/passive verb or trading-value term | absent / no relevant year | NEAR(instrument, value anchor) — direct |
| VAL_MODEL | any mention | model: Black-Scholes(-Merton), BSM, Monte Carlo, binomial/lattice model, option-pricing model | absent | PHRASE leaves for the model names, AND a subject hit in the same filing — direct (leaf, not NEAR) |
| ASAIY | weak | date/state anchor (as AS_YEAR) | relevant year | Dual rule: NEAR(weak subject, date/state anchor) AND a derivative-subject hit in the same filing — direct per the plan |
| MAT_AMB_FUT | weak | maturity verb | future year | Dual rule: NEAR(weak subject, maturity anchor) AND subject hit; year read locally — direct |
| FVAIY | weak | value: fair-value anchor + quantity | relevant year | Dual rule: NEAR(weak subject, "fair value") AND subject hit — direct |
| ACT_AMB_YEAR | weak | use-verb: transaction verb + active/passive verb | relevant year | Dual rule: NEAR(weak subject, transaction verb) AND subject hit — direct |
| BS_LOC | any mention (subject need only be mentioned in the sentence) | location: outcome verb ("recorded in", "recognized in", "reflected in", "included in", "classified as") within ~5 words of a statement location (earnings, comprehensive income, balance sheet, equity, net income, statement of operations) | absent | NEAR(outcome verb, location noun) AND subject hit in the filing — direct; self-validating, no value anchor required |

## Tier 3 weak — dies to everything in Tier 2's set plus POT and POLICY/DEF (`POLICY_KILLERS` adds POT, DOC, DEF, ACCT_STD, REF, NO_TRADING, TRADING, PNL, TRANSACT, IMM, CREDIT, NON_DERIV, STL_MECH, FLR_CAP, CTX, DEBT, RISK, NPNS, REG, HYP_SCORE, CONTRACT)

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| ACT_GEN | strict/specific | use-verb: transaction verb, or present-passive ("are held") | absent | NEAR(transaction/use verb, instrument) — direct (same probe family as ACT_YEAR; tier decided at evaluation) |
| CONT_USE_AMB | weak | use-verb: active verb or passive-past | absent | Dual rule: NEAR(use-verb, weak subject) AND subject hit — direct |
| FVAINY | weak | value: fair-value anchor + quantity | absent / no relevant year | Dual rule: NEAR(weak subject, "fair value") AND subject hit — direct |

## Tier 4 fluff — dies to any noise (all killer classes)

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| PNL_REC | **not determinable** — declared and consumed (PNL_REC + quant feeds FLOWDQ) but never assigned by any checker in the clone | — | — | **No EFTS form — contingent-only** (no template in source to translate) |
| ACT_AMB_GEN | weak | use-verb: present-passive ("are held" family) | absent | Dual rule: NEAR(use-verb, weak subject) AND subject hit — direct |
| REM_TERM | any mention | term: "remaining (contractual) term", "weighted average (remaining) term", "term to maturity", "maximum term", "average life" | absent | PHRASE leaves for the term phrases AND subject hit — direct |
| UNCAT | n/a — fallback | none (assigned when no template matches) | n/a | **No EFTS form — contingent-only** by definition; it is the residue measure, not a probe |

## ZERO — a killer in source, affirmative evidence in the plan

| Tag | Subject | Anchor | Year | EFTS form |
|---|---|---|---|---|
| ZERO (NoiseReason in source; assigned in `prefilter_tagging.py`) | gated on a notional/fair-value context or an active verb in the sentence | zero: every extracted quantity in the sentence is zero ($0, 0.0, "0 million", "amount of 0" shapes) | reporting year must be known; the zero is read against it | Zero-lexicon NEAR value-anchor probes (the DISAMBIGUATION-PLAN bin shape: unit/zero forms NEAR the anchor, NOT-guarded against "not zero"/"non-zero") — direct. Killers column is n/a: in source ZERO kills Tier 2 and below; the plan reads the same firing as affirmative INACTIVE evidence rather than a sentence killer |

## Paragraph views — set-algebra rollups, not probes

Each view is acct-cik's `mark_as_evidence` composition over a paragraph's sentence tags. EFTS form for all five: a local tree node (OR/AND/COUNT) over the member tags' probe sets — no leaf of their own. Killers: n/a at view level; a view inherits the survival of the member evidence that produced it.

| View | Composition (source) | Cascade role (per plan) |
|---|---|---|
| POSDQ | any of TABLE, FVY, VY, AS_YEAR, FVNY, VNY, NVNY; NVY alone also rolls up here | position view — speaks to ACTIVE_YE |
| FLOWDQ | ACT_YEAR or ACT_GEN present, or PNL_REC + quant | flow view — in-year activity, EXITED_YE side |
| MGMTDQ | CONT_USE / CONT_USE_AMB (or RISK context) + quant | strategy view with quantities — weakest keep |
| MGMTD | CONT_USE / CONT_USE_AMB (or RISK context), no quant | strategy view, no quantities — weakest keep |
| CREDITDQ | CREDIT noise tag survived + quant (collateral posted, netting) | credit/collateral view — a genuine keep signal for live positions |

## Notes for the tree builder

- **One probe, several tags.** NVY/NVNY, FVY/FVNY, VY/VNY, ACT_YEAR/ACT_GEN share a single NEAR probe each; acct-cik splits them on the year read, which at EFTS level is a local evaluation over year-token leaves (the cascade's year-anchor pass), not a separate query. The tag count overstates the probe count by design.
- **The flow split is a verb-class read.** In source, the same quantitative sentence becomes a stock tag (NVY/FVY/VY) or a flow tag (ACT_*_YEAR) depending on whether a transaction/usage verb is present — at EFTS level both verb families are separate TERM leaves ANDed at evaluation, not separate NEAR probes, unless pricing shows the verb must be inside the window.
- **MAT_FUT's gate is a verb set, not the word "maturity" alone**: source requires the maturity/termination verb family (`TERMINATION_ALL_REGEX`, `defs/verb_regex.py`) and separately diverts early-termination phrasing (`has_premature`) to TERM noise — the Tier 3 termination subtree and the MAT_FUT probe draw on the same verb family with opposite signs, and the ratio rule (plan) is what keeps them apart.
- **AOCI appears on both sides**: as a Tier 2 killer (`TIME_KILLERS` includes AOCI) and as a location noun inside BS_LOC's anchor ("comprehensive income"). Source resolves this by checking `is_pnl` before BS_LOC and by the AOCI noise regex in the fallback checker; the tree must keep the AOCI NOT node scoped to the tiers it is licensed to kill, exactly as the survival matrix states.
