# Step 4 — CP template dispositions

Scope: `generator2/data/templates/cp/` on branch `gen2/step4-cp` (base `676141804`). Families authored: positions (12), activity (11), events (7), dedesignation (2), denials (9), consequences (5), tables (2), context (5), npns (4), stance (5) — **62 records**. Every record carries per-item provenance; every fixed span carries a reason from the closed fixity set with a resolving citation.

Method: reviewed extraction only — no automated regex-stripping at intake. The acct-cik clone stands on local-main and is not mounted on this VM, so old2's CP stock was entered through the first-hand dispositions in `census/generator2-redo-census.md` (S1) and `census/generator2-matrix.md` (Intents 2/4, M20), not re-read at this seat; the mined record (S6) and the register (S8) were read directly.

Dual-surface key: **P** = phrase-series surface (templates/patterns), **B** = bag-of-words surface (arrays/anchor-fence sets), **P+B** = both.

## Mined templates (S6, `census/mined-templates-cp.md`) — per item

| Item | Disposition | Survivor records | Surface |
|---|---|---|---|
| T1 programme + deferral frame (pre2001) | carried, split into three records (programme statement, objective, deferral frame) | `pos-programme-trio`, `pos-programme-objective`, `pos-deferral-frame` | P |
| T2 futures purchased/sold stance table (pre2001) | carried literally as one row-block record; row labels are CAPTION spans, the purchased side rides the `purchase` paradigm slot | `tab-stance-rows` | P |
| T3 long/short book + forward legs (pre2001) | carried, split by family (stance statement → positions; entry legs → activity) | `pos-long-short-book`, `act-enter-forwards-book` | P |
| T4 costless collars + basis swaps, production share, open table (pre2001) | carried in part, split: pair entry → activity; open-positions caption → tables; the production-share sentence is a named gap (below) | `act-collar-basis-pair`, `tab-collar-open-caption` | P |
| T5 physical short, no generation cover (pre2001) | position content carried; the regulatory-restructuring frame sentence dropped with reason (below) | `pos-physical-short-uncovered` | P |
| T6 swaps/floors/collars + settlement mechanics + unhedged year (fas133) | carried, split by family: programme → activity; settlement mechanics → activity; the unhedged-year leg → denials | `act-settled-programme`, `act-settlement-mechanics`, `den-unhedged-year` | P |
| T7 NPNS election over purchase/sale agreements + presentation factors (fas133) | election statement carried in `denials` (routing note below); the four-factor presentation statement carried in `npns` | `npns-election-agreements` (denials), `npns-presentation-factors` (npns) | P+B (NPNS keyword battery is also fence vocabulary, tagger-side) |
| T8 weather derivatives as written product line (fas133) | carried; the total-return-swap sibling leg is not CP — routed to the CR/cross-class split (the record's own classing is by underlying, R-B15), not authored here | `pos-weather-written` | P |
| T9 controlled trading programme + no-speculation policy (fas133) | carried, split: programme → activity; policy sentence → stance; the in-place "basis risk" definition sentence routed to `falsepos/no-state/definitions` (a definition claims no position; not this scope) | `act-controlled-trading`, `sta-policy-no-speculation` | P |
| T10 not-designated book + regulatory offset (fas161) | carried, split: non-designation + earnings recognition → positions; the rate-recovery offset → consequences | `pos-not-designated-earnings`, `con-regulatory-offset` | P |
| T11 NPNS physical election + accrual delivery (fas161) | election statement carried in `denials`; scope-condition and title-exchange records carried in `npns` | `npns-election-physical` (denials), `npns-scope-condition`, `npns-title-exchange` (npns) | P+B |
| T12 three-way collars over inputs + freight sibling (fas161) | carried, split into two activity records (input-cost entry; forward freight agreement entry) | `act-three-way-inputs`, `act-freight-forward` | P |
| T13 exchange-definitional form (fas161) | routed out of scope per the gap census: `falsepos/no-state/definitions.json` (the falsepos lane's home; a venue definition grounds no CP position) | — | P |
| T14 purchased futures, margin deposits, none at anchor (offsetting) | carried, split by family: cost-fixing entry + margin mechanics → activity; the none-at-anchor leg → denials | `act-futures-cost-fixing`, `act-margin-deposits`, `den-none-at-anchor` | P |
| T15 blanket NPNS policy (offsetting) | blanket election statement carried in `denials`; the forward-looking policy bar carried in `npns` (an R-B8 policy statement, grounds nothing) | `npns-election-blanket` (denials), `npns-policy-bar` (npns) | P+B |
| T16 CFTC frame beside maintained hedges (offsetting) | carried in `stance` per the gap census, as the R-B11 negative form: both records `grounds: none`, `realizes: MENTION` — the frame grounds nothing; grounding comes from the party-stance records | `sta-frame-maintained`, `sta-frame-regulation` | P |
| T17 crypto mention mass (offsetting) | routed out of scope per the gap census: mention mass → `falsepos/no-state/mentions.json`. The CP-side counterpart is the one flagged position record the tail-true list requires (R-B14, offsetting era only, attested by the tagger's strict crypto set — no fixture position specimen exists, per the mined record's named boundary; none was manufactured) | `pos-crypto-futures` | B (mention mass) / P (position record) |

Note on T4's production-share sentence ("intended to hedge approximately {percent} of expected {year} production"): the share quantification has no slot home in the foundations' state schema (no share/percent field) and amount parameters are not prose fills, so that one sentence is not carried as a record — it stands as named gap 3 below rather than being silently dropped or forced into a shape the contracts do not carry.

## Routing decision — NPNS family vs the category validator

The plan homes NPNS at `templates/cp/npns.json`; the step-3 category validator (§7.5 as built) refuses any NONUSE-realizing record outside a class's `denials` family. Both are honoured by splitting the family along the membership cascade: the three NPNS **election statements** (T7, T11, T15 — the statements that make elected contracts non-usage, R-B9; the register itself files NPNS under `<class>.nonuse`) stand in `denials.json` as `NONUSE:did_not_hold` records, and `npns.json` carries the family's non-statement records (scope condition, presentation factors, title-exchange recognition, policy bar) with `grounds: none`. No record was weakened to fit; if the programme settles a distinct NPNS realization kind later, the three election records move as a set.

## old2 CP stock (S1, `defs/cp_data.py`) — per group

| Group | Disposition | Survivor / home |
|---|---|---|
| `CPContextSentence` frames | carried consolidated: programme/hedging frames → positions; risk-context frames → context | `pos-programme-trio`, `pos-menu`, `ctx-input-cost`, `ctx-supply-commitments` |
| `CPInstrument` forms | carried at step 3 as entity records (not template stock) | `entities/instruments/cp.json` |
| `CommodityHedgedItem` shapes | carried at step 3 as exposure/underlying data | `entities/underlyings/commodities.json` |
| `COMMODITIES` (7 names) | carried at step 3 as a subset of lane 14's generated catalog (M20) | `entities/underlyings/commodities.json` |
| Unit/cost-type consistency helpers | carried as the engine's CP consistency constraint (spec §4.3), not as data | `quantities.py` / engine (step 5) |
| Activity/change sentence forms | carried | `act-increase-book`, `act-decrease-book`, `pos-anchor-notional` |
| `CATEGORY_EXTRAS` CP (`crack spread`, `spark spread`, S5) | `crack spread` carried at step 3 as a composition; `spark spread` has no composition record — named gap (below). No template authored against a missing entity | `entities/instruments/cp.json` |

## Tagger CP apparatus (S4, `defs/cp_regex.py` + shared) — per group

| Group | Disposition | Survivor records |
|---|---|---|
| Designation-state forms | carried | `pos-designated-cash-flow` |
| `CP_DO_NOT_MITIGATE_REGEX` ("we do not hedge [commodity]") | carried | `den-do-not-hedge` |
| NPNS keyword battery | carried via the mined NPNS constructions (T7/T11/T15); the battery itself is fence vocabulary (B surface), not prose stock | denials/npns families |
| Termination builders (`verb_core`, `shared_context` TERMINATION_NOUNS) | carried | `evt-terminated-early`, `evt-settled-early-cash`, `evt-novated-early`, `evt-matured-on-time` |
| Expiration/maturity forms (alt S3 `hedges.py` families) | carried | `evt-expired-on-time`, `evt-exercised-on-time` |
| Futures stance discriminator (R-B11 priced form) | carried as the stance family's two poles | `sta-party-long`, `sta-party-purchased` (party) vs `sta-frame-*` (frame) |
| `CP_CONTEXT_TERMS` / raw-commodity-name strict-context rule | carried as risk-context prose (a commodity name with no price/risk attachment claims no position) | `ctx-*` (5 records) |
| Speculative/trading phrases (`shared_context`) | carried | `den-trading-denial` |
| Physical-commercial contract guards (purchase orders, supply/sales/delivery agreements, take-or-pay) | carried as what they are: the physical contracts the NPNS election scopes out — their prose home is the npns family's contracts and the context family's supply commitments; the guard shapes themselves are fence vocabulary (B surface) | `npns-*`, `ctx-supply-commitments` |
| Product-catalogue instrument senses; freight-forwarder/freight-swap service senses | routed out of scope per the gap census (G8): `falsepos/wrong-sense/catalogue.json` and the service senses — not CP positions | — |

## Register-driven forms (S8)

- **R-B3 v2** — a filer-stated zero is not a non-use form: **no stated-zero record was authored**, deliberately. `den-none-at-anchor` is the explicit none-held statement (a form, not a zero amount).
- **R-B6** — dedesignation is an event only: `dedesignation.json` carries the two event forms (post-133 term-of-art form; pre-2001 substance form — ceasing deferral when the forecasted transaction is no longer probable). The not-designated **state** lives in positions (`pos-not-designated-earnings`); no record anywhere in this scope phrases non-designation as an event.
- **R-B9** — NPNS: see the routing decision above.
- **R-B11** — stance: the `stance` family carries party forms (ground `ACTIVE_YE`) and frame/policy forms (ground nothing) as separate records; no record mixes the poles.
- **R-B14** — crypto is a flag, never a class: one position record, offsetting era only (`pos-crypto-futures`); mention mass routed to falsepos.
- **R-B15** — classing by underlying: T8's TRS leg not authored as CP (above); no CP record classes by book or label.
- **R-B8** — permission/policy grounds nothing: `npns-policy-bar`, `sta-policy-no-speculation` carry `grounds: none`.
- **R-D2** — AOCI: live, reclassification, and residue forms carried as three distinct records (`con-aoci-live`, `con-aoci-reclass`, `con-aoci-residue`); residue grounds no position state.
- **R-D7** — de minimis: no record in this scope conditions a position on amount size; notionals ride the state slot only.

## Lifecycle completeness — CP (class × stage)

| Stage | Home | Forms |
|---|---|---|
| Inception | activity | programme entries (forwards book, collar/basis pair, settled programme, three-way inputs, freight), cost-fixing futures entry, controlled trading programme |
| Holding | positions | designated book, not-designated book, anchor notional, fair-value location, long/short book, programme trio/menu, weather written line, crypto futures (offsetting) |
| Change | activity | `act-increase-book`, `act-decrease-book`, settlement mechanics, margin mechanics |
| Exit — early | events | terminated, cash-settled early, novated |
| Exit — on-time | events | expired, matured, exercised at expiration |
| Dedesignation / discontinuation | dedesignation + events | `ded-event`, `ded-event-pre2001-substance`, `evt-discontinued-accounting` |
| Non-use | denials | absence (`den-no-entry-year`), did-not-hold (`den-none-at-anchor`, `den-unhedged-year`, NPNS elections), denial (`den-do-not-hedge`, `den-trading-denial`, `den-not-authorized`) |

Every stage cell carries forms; the gaps below are construction-level, not stage-level.

## Named gaps

1. **CP basis-swap composition missing from entities.** T4 attests commodity basis swaps; `entities/instruments/cp.json` carries no basis-swap composition (the form stands only under IR). `act-collar-basis-pair` therefore speaks through placed-position state slots. An entities-lane item, not authored here (out of scope).
2. **`spark spread` composition missing.** S5's CP extras carry it as data; no composition record exists in `entities/instruments/cp.json` (crack spread stands). Same lane as gap 1.
3. **Production-share quantification (T4).** No state field or fill home exists for a hedged-share percentage; the construction is carried without the numeric share (see the T4 note).
4. **CP unwind form unattested.** Termination, settlement, and novation forms are carried; an unwind construction is attested in the sources only in IR swap dress and was not crossed into CP unattested.
5. **Designation event-form inventory (lane 14's 22 leaves, S9).** The general event-form set homes cross-class in `shared/designation` (that lane's scope); CP carries the two class records in `dedesignation.json`. No CP-specific event form beyond those two is attested in the CP sources.
6. **T2 stance-table era reach.** The purchased/sold row-block form is attested in the pre-2001 store only; the record's eras stand at `[pre2001]` rather than extended on inference.
7. **T5's regulatory frame sentence** (pool-restructuring mandate) — dropped with reason: it is document-context genre prose carrying no CP state; the specimen's CP content (the uncovered physical short) is carried by `pos-physical-short-uncovered`.

## Validation

- Loaders: `load_templates()` loads all 62 CP records (whole tree: 62 records, the other scopes being foundations stock).
- `validate_all()` over the whole data tree: **0 findings** — no-bare-literal (including the fixity discipline), slot-resolution, attestation, name-form, and category-membership validators all clean over this scope's files.
- Fixed-span tiling was additionally verified at build time with the package's own `skeleton_segments` / `tile_fixed_spans`: every skeleton's fixed segments are exactly tiled by its declared spans, in order.
