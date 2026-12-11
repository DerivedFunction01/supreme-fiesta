# Step 4 — CONTEXTS lane: dispositions

Scope: `generator2/data/templates/contexts/` (the root `paths.py` derives —
`TEMPLATES_DIR/contexts`; category `contexts`, `grounds: none` on every record,
`realizes: ["MENTION"]` — context prose grounds no state and claims no position).
Era axis: record `eras` only, never folders; `genres-pre2001.json` is the one
genre file whose forms are era-bounded, per the plan tree.

**Result: 69 records in 12 files** — proceedings 8, safe-harbor 7, business 6,
risk-factors 6, statements 5, benefits 5, bankruptcy 6, contractual 6,
competitors 4, compensation 5, market-risk 5, genres-pre2001 6.
Record-level dispositions: carried literally 21, carried consolidated
(survivor records) 2, built-new from attested parts 46, dropped 0 at record
level (source-item drops are itemized per population below — no silent drops).

**Validation (smoke pre-check, plain python3 over the worktree tree):**
`templates.load_templates()` loads all 69 records; `validate.validate_all()`
returns **zero findings over the whole data tree**. No venue gate (the union
gates once at fan-in, per the lane brief).

**Dual-surface key:** `both` = the population is detected bag-of-words by a
tagger battery (the arrays/battery surface) and realized as phrase-series
templates here; `phrase` = phrase-series only (no dedicated battery in the
sources). The surface is named on each record (`surface` field).

## Per-genre account

- **proceedings** (`both`) — old2 `legal_data` litigation stock + the tagger
  LEGAL battery as the bag surface. Records: `proc_pending_general`,
  `proc_defendant_dated`, `proc_derivative_action_notice` (SPECIMEN_LITERAL:
  the shareholder-derivative-action notice is the Intent-8 trap form — the
  word "derivative" as a legal term, priced by its exact wording),
  `proc_assessment_material`, `proc_assessment_no_material_impact`,
  `proc_meritorious_defenses`, `proc_outcome_dismissal`,
  `proc_outcome_settlement`.
- **safe-harbor** (`both`) — old2 `prose_definitions` forward-looking +
  safe-harbor stock; FORWARD_LOOKING battery as the bag surface.
- **business** (`phrase`; `biz_swap_dealer` is `both`) — old2
  `prose_definitions` company-description stock (identity / segments /
  mission forms; industry variants for technology, healthcare, energy).
  `biz_swap_dealer` carries the gap census's GEN-guard routing (swap-dealer /
  market prose → `contexts/business.json`) over the tagger's swap-dealer terms.
- **risk-factors** (`both`) — the two attested eq_data registration-statement
  sentences carried literally; three factor records built over the
  `prose_definitions` risk-factor vocabulary (economic, market,
  cybersecurity/technology); the Item 1A reference form over the tagger's
  risk-factor pointer patterns.
- **statements** (`both`) — the financial-statements genre: old2
  `noise_definitions` statement titles and section forms realized as context
  prose, plus the filer-forms record over FILINGS vocabulary. The builders
  themselves are table kind (see drops).
- **benefits** (`both`) — the plan-asset genre (gap census G4's sibling):
  frames built over PLAN_ASSETS vocabulary (defined benefit, 401(k),
  postretirement, plan assets, VEBA).
- **bankruptcy** (gap census G1; `both`) — frames built over
  EXCLUDE_BANKRUPTCY_REGEX: voluntary petition, automatic stay, DIP
  financing, plan of reorganization, emergence / fresh-start, and the
  *guarded* liquidation forms only (the battery's own guard: bare
  "liquidation" never qualifies — only liquidation basis / plan of
  liquidation).
- **contractual** (gap census G2; `both`) — frames built over `defs/contract.py`
  density vocabulary (capitalized role terms, "shall mean" / meanings-ascribed
  definition forms, hereby-class adverb density, prior written consent,
  Officer's Certificate / Supplemental Indenture).
- **competitors** (gap census G3; `both`) — prose reporting *other* firms'
  derivative use (the G3 semantics): competitor-use record with the instrument
  mention as an entity slot and the verb as a paradigm slot, peer-group
  practice, competition frames over EXCLUDE_COMPETITOR_REGEX vocabulary.
- **compensation** (gap census G4; `both`) — the share-based payment genre:
  frames built over EQUITY_COMP_KEYWORDS (grants, share-based payment expense,
  ESPP, SARs / phantom stock, officer awards).
- **market-risk** (gap census G5; `both`) — the Item 7A genre: frames built
  over `defs/hypo.py` HYPOTHETICAL_PHRASES (value at risk, sensitivity
  analysis, parallel shift / basis points, stress testing, exposure frame).
- **genres-pre2001** (`phrase`) — era-bounded genre forms: SFAS 105 and
  SFAS 119 disclosure frames (the pre-2001 era register's citable set;
  `pronouncement:` citations resolve against `entities/pronouncements.json`),
  the APB Opinion No. 25 compensation form (eras pre2001 + fas133 — the
  intrinsic-value genre form lived until SFAS 123R), the pre-2001 proceedings
  form, the pre-Item 7A qualitative market-risk form, the registrant-era
  business form.

## Source-item dispositions

### S1 — old2 `defs/legal_data.py` (proceedings seed)
- `litigation_templates` (7): carried literally 3 (`proc_pending_general`,
  `proc_defendant_dated`, `proc_derivative_action_notice`); carried
  consolidated 2 ("subject to litigation and regulatory inquiries" and
  "various legal actions pending or may be instituted" → survivor
  `proc_pending_general`); dropped 2 with reason — source-side grammar
  defects ("is a defending against several derivative lawsuits"; "filed in
  the {court_name} for the against {company}"): defective forms are not
  carried (the bars require zero collapsed/defective forms).
- `litigation_assessment_templates` (7): carried literally 3
  (`proc_assessment_material`, `proc_assessment_no_material_impact`,
  `proc_meritorious_defenses`); carried consolidated 4 (vigorous-defense +
  cannot-predict → `proc_meritorious_defenses` / `proc_assessment_no_material_impact`;
  does-not-expect-material-loss → `proc_assessment_no_material_impact`;
  remote-likelihood / no-provision → `proc_assessment_no_material_impact`;
  estimated-liability change → `proc_assessment_material`).
- `specific_lawsuit_templates` (5): carried consolidated 5 — motion-to-dismiss
  timeline and complaint-filed forms → `proc_outcome_dismissal` /
  `proc_defendant_dated`; class-action damages, settlement-in-lawsuit, and
  provision forms → `proc_outcome_settlement`.
- `lawsuit_outcome_templates` (10): carried consolidated 9 (settlements ×4 →
  `proc_outcome_settlement`; dismissals ×3, favorable judgment ×2, jury
  verdict ×1 → `proc_outcome_dismissal`); dropped 1 with reason — the adverse
  judgment form (outcome polarity not carried in this pass; named here).
- Court-name / allegation component lists (court templates, districts,
  circuits, states/counties, legal subjects/actions/areas/verbs): dropped as
  records with reason — entity/vocabulary kind, not prose; no array or entity
  home for court names exists in this lane's file scope. Representative
  attested compositions ride inside the carried records (the notice record
  carries one attested court name under SPECIMEN_LITERAL). **Named gap for
  fan-in:** court-name vocabulary wants an entities home.

### S1 — old2 `defs/prose_definitions.py` (business / safe-harbor seed)
- `company_description_templates` (5): carried literally 3 items as 5 records
  (principal-activities form → `biz_identity_technology` / `_healthcare` /
  `_energy` industry variants; reportable-segments form →
  `biz_reportable_segments`; mission form → `biz_mission`); carried
  consolidated 2 ("leading provider … serving over N markets" →
  `biz_reportable_segments`; "is a {industry} company that offers …" →
  `biz_mission`).
- `forward_looking_templates` (10): carried literally 6 (`sh_pslra_caption`,
  `sh_words_identify`, `sh_no_update_obligation`, `sh_differ_materially`,
  `sh_factors_include`, `sh_qualified_item1a`); carried consolidated 4
  (statements-regarding-topics → `sh_factors_include`; cautions /
  not-guarantees → `sh_differ_materially`; based-on-current-expectations and
  undue-reliance / speak-only-as-of → `sh_pslra_caption`).
- `safe_harbor_templates` (4): carried literally 1
  (`sh_safe_harbor_statement`); carried consolidated 3 (not-historical-facts
  form and protected-by-safe-harbor form → `sh_pslra_caption`;
  includes-forward-looking form → `sh_safe_harbor_statement`).
- Vocabulary dicts (`industries` 7 groups, `forward_looking_topics` 15,
  `forward_looking_words` 11, `risk_factors` 13 categories): vocabulary kind —
  carried as the attested fills inside the records above; of the 13
  risk-factor categories, 3 stand as records (economic, market,
  cybersecurity/technology) and 10 are carried consolidated as vocabulary
  variants of the same factor form (regulatory, operational, technology,
  legal, personnel, financial, consumer, geopolitical, environmental,
  product); of the 7 industry groups, 3 stand as variants and 4 are carried
  consolidated (consumer goods, media/entertainment, financial services,
  consulting — same form, vocabulary variants).

### S1 — old2 `defs/eq_data.py` (risk-factor specimens)
- The two registration-statement risk sentences: carried literally 2
  (`rf_resale_adverse`, `rf_sales_prevailing`).

### S1 — old2 `defs/noise_definitions.py`
- The three statement table builders (balance sheet, income statement, cash
  flow): dropped from contexts with reason — table kind; their home is
  `tables/statements.json` (tables lane). Their attested titles and section
  forms are carried as the statements genre's prose (`stmt_*` records).

### S4 — tagger `defs/exclusion_regex.py` batteries
- FORWARD_LOOKING_KEYWORDS → safe-harbor records (bag surface for the genre;
  patterns carried consolidated into the prose forms). FILING_KEYWORDS →
  `stmt_filer_forms`. LEGAL_LITIGATION_KEYWORDS → proceedings fills/spans.
  EXCLUDE_COMPETITOR_REGEX → competitors frames. EXCLUDE_BANKRUPTCY_REGEX →
  bankruptcy frames (with its internal liquidation guard preserved).
  PLAN_ASSETS_KEYWORDS → benefits frames.
- Dropped with reason: NON_FINANCIAL_KEYWORDS (membership rule (2) refusal —
  `falsepos/wrong-sense/derivative.json` + no-state scope, another lane);
  the non-derivative instrument mass (entities + falsepos scope; its
  swap-dealer member is the one exception, carried at `biz_swap_dealer` per
  the gap census's routing); NON_DERIVATIVE_TREATMENT_REGEX
  (`shared/classification.json` scope, gap census G7); AOCI_STRICT_TERMS
  (class `consequences` scope); trading-entity name lists (entities kind —
  `entities/institutions.json`, another lane).

### S4 — tagger `defs/contract.py`
- CONTRACTUAL_KEYWORDS_STRICT / _SINGLE / _PHRASE → contractual frames
  (built-new over the attested density vocabulary). The `is_contractual_noise`
  scoring machinery: dropped with reason — cascade-side detection apparatus,
  not generator data.

### S4 — tagger `defs/hypo.py`
- HYPOTHETICAL_PHRASES / HYPOTHETICAL_SINGLES → market-risk frames.
  HYPOTHETICAL_STRICT: dropped with reason — hypothetical-instrument forms
  are `falsepos/modality` scope (Intent 7), not the market-risk genre.

### S4 — tagger `defs/eq_regex.py`
- EQUITY_COMP_KEYWORDS → compensation frames (built-new over the attested
  vocabulary). The battery's derivative-adjacent members (e.g. asset swaps)
  are EQ-scope forms, not carried here.

### S4 — tagger `defs/regul.py`
- REGULATORY_KEYWORDS_STRICT / _LOOSE: dropped with reason — no contexts file
  in the final tree names a regulatory genre; regulatory/adoption prose is
  the standards scope (std lane). Named here so the drop is not silent.

### S3 — alt `bert/template/other.py`
- The LAW stock: carried consolidated — old2's `legal_data` templates are
  the port of the alt's LAW section (stated on the source's face), and the
  proceedings records above are that stock's greenfield form.
- Revenue / inventory / PPE and remaining prose families: dropped for this
  pass with reason — **not read**: the venue SSH route to the acct-cik clone
  dropped mid-pass after the S1/S4 reads completed, and unread source is not
  invented. **Named gap for fan-in:** a top-up lane can read `other.py` and
  extend `business.json` / `statements.json` from it.

### S1 — old2 `defs/ownership_data.py`
- Out of scope: ownership / exhibit forms route to `templates/documents/`
  (documents lane) per the gap census. Not read this pass; named here.

### S1 — old2 Intent 11 corpus machinery
- `get_non_financial_text` (Wikipedia fetch over a 5-text parquet cache):
  dropped with reason — network corpus machinery, dropped in the matrix with
  its defect; the genre corpus that replaces it is this lane's record stock.

## Era notes
- Era variation is by record `eras`, never folders. All-era genre records
  carry all four era ids; the era-bounded forms stand in
  `genres-pre2001.json` with their ranges on the records (SFAS 105/119:
  pre2001 only — the era register's citable set for pre2001; APB 25:
  pre2001 + fas133).
- `genres-pre2001.json` is a genre file, not an era axis: its records still
  carry era ranges, and the genre files proper carry no pre-2001 duplicates
  of these forms.
