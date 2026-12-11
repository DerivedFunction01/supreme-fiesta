# Step 4 — STANDARDS scope dispositions

Lane: step-4 template data, standards scope. Branch `gen2/step4-std` over foundations HEAD `676141804`.
Governing: `.plans/2026-12-06-generator2-data-redo.md` (finalized), `census/generator2-greenfield-spec.md` as amended (spec §4.1 record form, §4.3 pronouncements, Intent 9).

## Findings first

- **47 template records authored** in `generator2/data/templates/standards/`, one file per pronouncement family, for exactly the ten pronouncements the foundations stock carries as entity records (`entities/pronouncements.json`): SFAS 105, 119, 133, 138, 149, 155, 157, 161, ASU 2011-11, ASU 2013-01. **Every family carries all four phases** (announcement / pending / adoption / post); SFAS 119 and SFAS 133 carry a second announcement or adoption form where the sources price distinct forms (scope statement; cumulative-effect vs no-material-effect adoption outcomes).
- **Validation: zero findings** — the package loaders load all 47 records and `validate_all()` over the whole data tree returns zero findings (the tree's other scopes are foundations stock; every finding in the first pass was in this scope and was cured in the data, listed under Cure log below).
- **Two pronouncement-window disagreements found** in the foundations stock (F1, F2 below) and one observation (F3). This lane's records follow `phase_windows` throughout, per the lane brief; the disagreements are reported, not papered over.
- **Nine standards named in the sources carry no records** (dropped with reason, §3): the `acct_std` `DERIVATIVE_STDS` entries with no pronouncement entity record, the plan-named ASU 2017-12 / ASU 2020-06, and SFAS 137.
- **Routed out, not duplicated** (§4): pure-reference citation forms, standards-conditioned position prose (bifurcation, warrant classification), the generic standards-update section frame, and the anchored section header.

## 1. Records authored, per pronouncement family

Phase coverage: every family × every phase has at least one record. Era assignment follows the phase windows: announcement/pending records sit in the era whose year span holds the window (`announcement_from` to the year before `adoption_at`); adoption records in the adoption year's era; post records in every later era whose register lists the pronouncement as citable.

| Record | File | Phase | Eras | Surface | Disposition |
|---|---|---|---|---|---|
| `asu2011-11-announcement-issuance` | asu2011-11.json | announcement | fas161 | phrase-series | carried as template |
| `asu2011-11-pending-disclosure` | asu2011-11.json | pending | fas161 | phrase-series | carried as template |
| `asu2011-11-adoption-application` | asu2011-11.json | adoption | offsetting_asu | phrase-series | carried as template |
| `asu2011-11-post-clarified` | asu2011-11.json | post | offsetting_asu | phrase-series | carried as template |
| `asu2013-01-announcement-issuance` | asu2013-01.json | announcement | offsetting_asu | phrase-series | carried as template |
| `asu2013-01-pending-effective-date` | asu2013-01.json | pending | offsetting_asu | phrase-series | carried as template |
| `asu2013-01-adoption-clarification` | asu2013-01.json | adoption | offsetting_asu | phrase-series | carried as template |
| `asu2013-01-post-application` | asu2013-01.json | post | offsetting_asu | phrase-series | carried as template |
| `sfas105-announcement-issuance` | fas105.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas105-pending-effective-date` | fas105.json | pending | pre2001 | phrase-series | carried as template |
| `sfas105-adoption-requirement` | fas105.json | adoption | pre2001 | phrase-series | carried as template |
| `sfas105-post-disclosure` | fas105.json | post | pre2001 | phrase-series | carried as template |
| `sfas119-announcement-issuance` | fas119.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas119-announcement-scope` | fas119.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas119-pending-effective-date` | fas119.json | pending | pre2001 | phrase-series | carried as template |
| `sfas119-adoption-disclosure` | fas119.json | adoption | pre2001 | phrase-series | carried as template |
| `sfas119-post-standing-disclosure` | fas119.json | post | pre2001 | phrase-series | carried as template |
| `sfas133-announcement-issuance` | fas133.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas133-announcement-evaluating` | fas133.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas133-pending-effective-date` | fas133.json | pending | pre2001 | phrase-series | carried as template |
| `sfas133-pending-early-adoption` | fas133.json | pending | pre2001 | phrase-series | carried as template |
| `sfas133-adoption-cumulative-effect` | fas133.json | adoption | fas133 | phrase-series | carried as template |
| `sfas133-adoption-no-material-effect` | fas133.json | adoption | fas133 | phrase-series | carried as template |
| `sfas133-post-requirement` | fas133.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas133-post-amended` | fas133.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas138-announcement-amendment` | fas138.json | announcement | pre2001 | phrase-series | carried as template |
| `sfas138-pending-effective-date` | fas138.json | pending | pre2001 | phrase-series | carried as template |
| `sfas138-adoption-application` | fas138.json | adoption | fas133 | phrase-series | carried as template |
| `sfas138-post-guidance` | fas138.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas149-announcement-issuance` | fas149.json | announcement | fas133 | phrase-series | carried as template |
| `sfas149-pending-effective-date` | fas149.json | pending | fas133 | phrase-series | carried as template |
| `sfas149-adoption-clarification` | fas149.json | adoption | fas133 | phrase-series | carried as template |
| `sfas149-post-application` | fas149.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas155-announcement-issuance` | fas155.json | announcement | fas133 | phrase-series | carried as template |
| `sfas155-pending-election` | fas155.json | pending | fas133 | phrase-series | carried as template |
| `sfas155-adoption-application` | fas155.json | adoption | fas133 | phrase-series | carried as template |
| `sfas155-post-election` | fas155.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas157-announcement-issuance` | fas157.json | announcement | fas133 | phrase-series | carried as template |
| `sfas157-announcement-framework` | fas157.json | announcement | fas133 | phrase-series | carried as template |
| `sfas157-pending-effective-date` | fas157.json | pending | fas133 | phrase-series | carried as template |
| `sfas157-adoption-application` | fas157.json | adoption | fas133 | phrase-series | carried as template |
| `sfas157-post-definition` | fas157.json | post | fas133, fas161, offsetting_asu | phrase-series | carried as template |
| `sfas161-announcement-issuance` | fas161.json | announcement | fas133 | phrase-series | carried as template |
| `sfas161-pending-effective-date` | fas161.json | pending | fas133 | phrase-series | carried as template |
| `sfas161-adoption-application` | fas161.json | adoption | fas161 | phrase-series | carried as template |
| `sfas161-adoption-tabular-requirement` | fas161.json | adoption | fas161 | phrase-series | carried as template |
| `sfas161-post-standing-disclosure` | fas161.json | post | fas161, offsetting_asu | phrase-series | carried as template |

Record form notes (apply to all 47):

- **Citations are slot fills, never fixed prose**: the citation fragment is an `era` slot over the era register's `citation_forms`; the pronouncement number, title, and issuer are `entity` slots over `pronouncements` pinned by `filters` to the family's own pronouncement record (and, for amendment/clarification records, to the amended pronouncement's record). No pronouncement fact is duplicated into template data.
- **Fixed spans** carry only closed-set reasons: `TERM_OF_ART` for the pronouncement's own operative language (requirement, definition, election, and scope language, cited `pronouncement:<id>`); `ATTESTED_ONLY` for nominal frames attested by the source form categories (cited `tagger:acct_std` or `specimen:old2-accounting-standard-update`); `GRAMMAR_FRAME` for function-word and punctuation segments only. The generic instrument form *derivative instruments* sits in its own `TERM_OF_ART` span wherever it occurs — it is the pronouncements' title language, and instruments are entity slots by default.
- **Verbs**: the two paradigm lexemes the standards register genuinely uses are slots — `issue:transaction` (issuance records) and `elect:intent` (early-adoption and fair-value-election records). See the paradigm-stock gap in §5 for the rest.
- **Grounds** is `none` on every record: standards prose states facts about pronouncements and grounds no position. `realizes` is empty, matching the foundations test form for this scope.

## 2. Source-form dispositions (per item)

Sources: S4 `acct_std.py` form apparatus (via the program's reviewed digests — `census/tagger-guard-inventory.md` standards apparatus and `census/generator2-matrix.md` Intent 9) and S1 old2 `policy_definitions.AccountingStandardUpdate` / `AccountingStandardUpdateSentence` frames (via matrix Intent 9). Reviewed extraction only; no automated transform stands anywhere in any record's provenance.

| Source item | Disposition | Survivor / destination |
|---|---|---|
| `acct_std` STRICT — dated issuance | carried consolidated | the issuance records (§1); the date element is **not** carried as fixed text — dates are fills, and the entity records carry no issuance date field, so no date is stated (see §5) |
| `acct_std` STRICT — issuer+issuance | carried literally (as template form) | `*-announcement-issuance` in all ten families |
| `acct_std` STRICT — ID+issuance | carried consolidated | same survivor as issuer+issuance: one record carries both (issuer slot + citation/number slots) |
| `acct_std` STRICT — adoption forms | carried literally (as template form) | the adoption records; old2's adoption frames consolidated into `sfas133-adoption-cumulative-effect` |
| `acct_std` STRICT — effective-date forms | carried literally (as template form) | `*-pending-effective-date` records: era-register `effective_date_forms` fragment slot with a nominal completion — no calendar date is fixed or filled (see §5) |
| `acct_std` STRICT — impact-result forms | carried literally (as template form) | `sfas133-adoption-no-material-effect` |
| `acct_std` STRICT — anchored-header forms | routed out | the standards section header ("Recent Accounting Pronouncements") is a composer/surface framing form, not a per-pronouncement record; named here, not authored |
| `acct_std` STRICT — "derivative instruments and hedging activities" forms | carried literally (as template form) | the scope language inside the SFAS 133 / 138 / 149 / 161 records |
| `acct_std` SOFT — impact assessment forms | carried literally (as template form) | `sfas133-announcement-evaluating` |
| `acct_std` SOFT — standalone phrase forms | carried consolidated | the post-phase requirement/standing records per family |
| `acct_std` SOFT — pure references ("pursuant to" / "defined in" / "in accordance with" + ID) | routed out, one exception | §4; the exception is `sfas119-adoption-disclosure`, whose reference opener carries SFAS 119's own disclosure substance (average and period-end fair values) — the pronouncement's requirement set is the sentence's claim, so the membership test keeps it here |
| `acct_std` SOFT — ID + capitalized title forms | carried literally (as template form) | the issuance records' title slot |
| `acct_std` `EFFECT_*` / `IMPACT_*` phrase sets | carried consolidated | `sfas133-announcement-evaluating`, `sfas133-adoption-no-material-effect` |
| `acct_std` adoption/issuance/description/assessment verb sets | carried consolidated | issuance and adoption records; the verbs that are paradigm lexemes (`issue`, `elect`) are paradigm slots, the rest ride nominal frames (see §5) |
| `acct_std` `ISSUER_TERMS` / `STANDARDS_TERMS` (bag-of-words surface) | not authored here — cross-scope gap | §5: no standards array exists in the built arrays tree; the arrays seat owns that surface |
| old2 update-sentence frames (generic, no specific pronouncement) | routed out | §4 |
| old2 `AccountingStandardEvidence` | dropped with reason | an evidence-object form; the StateRecord is the truth channel (spec Finding 2) — no template record is owed |

## 3. Dropped with explicit reason (no silent drops)

Each item below is a standard the sources name for which **no pronouncement entity record exists** in the foundations stock. Without an entity record there is no `phase_windows` to agree with and no `pronouncement:<id>` citation that resolves, so a template record cannot be authored without fabricating windows. The cure is a foundations act (an entity record per standard), after which this scope's families follow mechanically.

- ASC 815, ASC 820, ASC 480, ASC 815-40, SFAS 150, IFRS 9, IAS 39, IAS 32, EITF 00-19 — the `acct_std` `DERIVATIVE_STDS` entries beyond the ten carried. SFAS 150 is the material one: the register's own R-B2 v3 specimen (56701 FY2004) turns on an SFAS 150 adoption, and this scope cannot yet generate that prose.
- ASU 2017-12 and ASU 2020-06 — named in the plan's standards file examples; no entity records.
- SFAS 137 (the deferral of SFAS 133's effective date) — no entity record; the deferral form is not authored, and `sfas133-pending-effective-date` makes no deferral claim.

## 4. Routed out under the membership test (named, not duplicated)

Pronouncement-as-subject → `standards/`; position-as-subject with standards-conditioned wording → the subject family, era variant; pronouncement-as-frame → `shared/frame` or the owning class family.

- **Pure-reference citations** ("in accordance with SFAS No. 133, the Company designates…", "pursuant to…", "as defined in…") where the claim belongs to a position or policy: routed to `shared/frame` and the class families that own the claims. Not authored here.
- **Embedded-derivative bifurcation prose** (R-B7's gate: bifurcated vs not-bifurcated conclusions): position-as-subject; the era variants live in `shared/classification.json` and the class position families, per the plan's membership rule. Not authored here.
- **Warrant classification prose** (ASC 815-40 classification, R-B2's split): position-as-subject; era variants live in `eq/issuer.json` and `eq/positions.json`. Not authored here.
- **Generic standards-update frames** (old2's update sentences with no specific pronouncement — "recently issued accounting pronouncements" section prose as a whole): the pronouncement-as-subject test fails; the form is a standards-surface section frame. Not authored here.
- **The anchored section header**: composer/surface framing (see §2).

## 5. Named gaps and limitations (not papered over)

- **Paradigm stock has no standards verbs beyond `issue` and `elect`.** There is no `adopt`, `evaluate`, `apply`, `amend`, or `clarify` lexeme in the foundations paradigm stock, and paradigms are outside this lane's scope. Adoption-phase records therefore use the attested nominal frames ("Upon adoption of…", "The adoption of…had no material effect…") plus the `elect` paradigm where an election is the substance. Extending the paradigm stock is a foundations/paradigms act; if it lands, the adoption records' frames should be revisited, not before.
- **Effective dates are never stated as calendar dates.** The entity records carry year-granular `effective_window` values only, and F1 shows the window's opening year does not bear one consistent relation to the adoption year — so an era-fragment + year fill would misstate thresholds (e.g. SFAS 133's window opens 2001, its adoption year, while its effective-date threshold year is 2000). Effective-date records carry the era register's fragment with a nominal completion ("the pronouncement's effective date") and state no date. Month/day precision is absent from the source records and is not invented here.
- **Bag-of-words surface for standards vocabulary is unbuilt.** Every record in §1 serves the phrase-series surface. The tagger also detects standards material by term sets (`STANDARDS_TERMS`, `ISSUER_TERMS`); the built arrays tree carries no standards array, so that surface has no data home yet. This is an arrays-seat item, named here because the plan's dual-surface rule requires the disposition to be stated, not because this lane can cure it.
- **Issuance dates are not stated** for the same reason as effective dates: no entity field carries them (the dated-issuance form's date element, §2).

## 6. Pronouncement-window disagreements (findings against the foundations stock)

Records in this lane follow `entities/pronouncements.json` `phase_windows` throughout. Two disagreements stand between the foundations records themselves; both are reported here for the foundations seat.

- **F1 — `effective_window`'s opening year encodes two different relations.** It equals `phase_windows.adoption_at` for SFAS 105 (1990), SFAS 133 (2001), SFAS 138 (2001), SFAS 149 (2003), SFAS 157 (2008), SFAS 161 (2009), ASU 2011-11 (2013), and ASU 2013-01 (2013); it opens one year **before** `adoption_at` for SFAS 119 (window 1994, adoption 1995) and SFAS 155 (window 2006, adoption 2007). A consumer of the field cannot tell which relation a given record uses. This lane's records never render a window year, so no record here depends on the answer.
- **F2 — the era registers encode adoption-era citability only; announcement and pending phases that open in an earlier era are unservable as built.** SFAS 133 (`announcement_from` 1998) and SFAS 138 (2000) announce inside the pre2001 era, whose register cites only SFAS 105 and SFAS 119. SFAS 161 (`announcement_from` 2008) announces inside the fas133 era, whose register omits it. ASU 2011-11 (`announcement_from` 2011) announces inside the fas161 era, whose register omits it **and** whose `citation_forms` carry no ASU fragment — an ASU record drawing a fas161-era citation renders an SFAS-shaped fragment. The entity records' `era_first_citable` agrees with the registers (adoption-era), so the tension is exactly `phase_windows` against (`era_first_citable` + era registers). This lane authored the announcement/pending records phase-window-first (SFAS 133/138 announcement and pending in pre2001; SFAS 161 in fas133; ASU 2011-11 in fas161); the standards surface's citable check will refuse those records until the registers carry announcement-phase citability.
- **F3 — observation, not a window disagreement.** The pre2001 register's long citation fragment ("Statement of Financial Accounting Standards") lacks the "No." element the register's own short fragment and every later era's fragments carry, so citation renders vary in completeness by fragment draw. No record in this lane depends on it.

Checked and consistent (no finding): SFAS 105 (announcement and adoption both 1990, pre2001 citable); SFAS 155 and SFAS 157 (announcements 2006 inside fas133, both citable there; SFAS 157 adoption 2008 is the fas133 era's last year and its register cites it); SFAS 149 (announcement and adoption 2003, fas133 citable); ASU 2013-01 (announcement and adoption 2013, offsetting-era citable, ASU fragments present); every post-phase era assigned in §1 is inside the assigned era register's `standards_citable` list.

## Cure log (validation pass 1 → 0 findings)

- Evidence strings in the issuance records spelled the source form categories with a `+` join, which is the census damage pattern the name-form validator refuses in any data string. Reworded to plain words; no other string in the scope contained the pattern.
- Four records' `ATTESTED_ONLY` spans contained the generic instrument form *derivative instruments*: split so the form sits in its own `TERM_OF_ART` span (it is the pronouncements' title language) and the remainder keeps its `ATTESTED_ONLY` span. No validator was changed and no span was weakened to pass.
