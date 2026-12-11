# R-2 — subject-verb agreement: census, mechanism, dispositions

Findings: the agreement defect class is cured at the mechanism
level. Forced-render census over the standing stock (every
record × subjects {we, the Company} × seeds {1,2}, bare composer
context): **82 failing renders at the base tree, 0 after the
act**. `validate_all()` reads zero findings. Render diff over
the standing corpus (3,752 renders: the forced set plus the
recurrence and proof panels at seed 20261206): 558 renders
changed, every change a verb-form change inside the censused
mechanisms — zero refusal↔render transitions, zero word-count
changes, zero non-verb token changes. No previously-correct
render changed.

## The census (base tree, by mechanism)

Stock facts: 386 paradigm slots (193 explicit form, 193
default-inferred) over 15 lexemes; only 4 lexemes carried a
third_singular form. Subject forms in the stock are binary:
"we" against third-person singulars.

- **M1 missing-form approximation — 60 failing renders.** Nine
  lexemes lacked third_singular (designate, dedesignate,
  discontinue, elect, terminate, settle, purchase, issue,
  reclassify); 55 default slots in plain frames rendered the
  base form under a third-person subject ("the Company
  designate / elect / terminate …", "FASB issue …"). Root: the
  engine's form preference walk (third_singular → present →
  base) silently crossed the agreement boundary instead of
  refusing, against spec §4.4.
- **M2 frame-blindness — 22 failing renders.** The default
  inference read only the subject, never the governing
  construction: 15 default slots (negated_do 7, infinitive 7,
  modal 1) rendered the third-singular under governance —
  "the Company does not enters / uses / holds", "is not
  authorized to enters into", "policy is to uses", "may enters
  into". Coupling proof: two governed slots (elect,
  reclassify) read correct only by accident of M1 — paradigm
  completion alone would have broken them; data completion
  and frame-awareness land together or not at all.
- **M3 passive/perfect governance — 3 records.** A designate
  slot after fixed "cannot be" rendered the base ("cannot be
  designate"); a designate after a negate_be fill likewise;
  an enter after fixed "has" rendered the present ("has
  enters").
- **M4 fixed finite verbs after a variable subject — ~119
  records.** Fixed spans carried finite verbs chosen
  independently of the subject: auxiliaries (has/is/are/was/
  does; 72 records) and main verbs (maintains, provides,
  operates, presents, reports, holds, carries, acts, includes,
  manages, seeks, believes). Convicted renders: "we has
  entered into …" (pos_pay_fixed_conversion, via
  sections.render_leg), "we maintains a 401(k) plan", "we
  presents our consolidated statements", "we seeks to
  mitigate …".
- **M5 one-class explicit pins — 11 slots.** Records pinned a
  form agreeing with one subject class only, convicted in both
  directions: "the Company do not use" (negate_do pinned
  present), "we does not use" (pinned third_singular), "we
  uses value at risk" (use pinned third_singular).
- **M6 fixed-subject slots — 10 records.** Standards
  announcement records: the verb's subject is an {issuer}
  slot or fixed "FASB" text, invisible to persona-driven
  selection.

Cleared non-failures, named so they are not re-censused as
defects: proc_derivative_action_notice ("are hereby notified"
— the verb's subject is the fixed plural "All securities
holders"); cr_pos_sold_amount_lead, cr_prot_seller_fv,
market_capitalization (the verb agrees with a fixed subject
noun in the prose); noun-position paradigm fills (purchase ×4
as a term-of-art noun compound, discontinue ×1 as an
event-noun fill).

Named residues, not cured in this act: **M7** — instrument-
number agreement (eq-pos-not-designated pins negate_be
plural; the verb agrees with the placed instrument's number,
a state-facts binding, not the persona subject — the pin
stands); the subject-fill possessive misuse in
share_lockup_agreement / lease_renewal_option ("we shares …"
— a subject-form fill defect adjacent to, not inside, the
agreement mechanism); the four "applies" carriers of the spec
§10 Q5 lexemes, untouched by design (the Q5 foundations act
owns them). Tense selection is not this row's axis and was
not touched.

## The mechanism

Three parts, in the architecture's own homes:

1. **Paradigm data completed** (data/paradigms/): every
   main-verb lexeme carries base + third_singular, each form
   attested from the lexeme's standing attestation. New
   lexemes for the stock's attested prose verbs: seek,
   believe, maintain, provide, operate, present, report,
   carry, act, include, manage. A suite invariant pins the
   pair for every non-negation lexeme.
2. **Frame selection in the engine** (engine.py): a paradigm
   slot with no explicit form is filled by selection, never
   by preference walk. The resolver reads the governing frame
   of the verb's clause from the record's own skeleton and
   the fills already resolved in it: a modal or a "to"
   infinitive or do-negation takes the base; a be governor
   takes the participle (passive); a have governor takes the
   participle (perfect); otherwise the plain frame takes the
   subject pair (we → base, third person → third_singular;
   the negation paradigms take their own pair names). The
   selected form is the only candidate: where it is
   unattested, paradigm.form() raises UnattestedCrossing —
   the refusal is the mechanism's edge, pinned by test (seek
   under a perfect frame refuses; seek carries no past form).
3. **Auxiliaries as composer state values** (composer.py,
   templates.STATE_FIELDS): aux_have / aux_be / aux_be_past /
   aux_do are computed from the bound persona's subject form
   where the subject is bound — the same office subject_form
   itself holds — and auxiliary slots in records are state
   slots reading them. This part departs from the act's first
   design (have/be/do as paradigm lexemes) on measured
   evidence: with the three registered as lexemes, the
   no-bare-literal validator returned 215 findings, 189 of
   them be/have forms standing in fixed prose under FIXED
   subjects ("defined benefit plans are invested in …", "The
   accumulated postretirement benefit obligation was …") —
   forms no persona selection may govern. Re-slotting those
   spans to persona-selected slots would have broken them;
   pinning each to its current form would have been slot
   theater against the validator. The state-value form keeps
   every auxiliary that IS subject-governed selected by the
   mechanism, and the paradigm validator's discipline stands
   unweakened (zero findings, no exemptions).

Record acts (all format-preserving, per-file format detected
by exact round-trip before any write): 113 fixed verbs
re-slotted to paradigm slots (post-subject auxiliaries and
main verbs, incl. segment-initial and adverb-medial cases);
11 M5 pins removed (the mechanism governs); 5 noun-position
fills pinned base; 10 M6 slots pinned third_singular; 71
auxiliary slots converted to the state values; 47
validator-finding spans dispositioned first-hand (18 governed
verbs re-slotted default, 11 fixed-plural-subject verbs
pinned base, 11 fixed-singular-subject verbs pinned
third_singular, 7 plural-noun "purchases" fills slotted and
pinned to the form whose text the noun carries).

## Verification

- Census re-run after the act: 0 failing renders (1,016
  renders OK; the refusal population is unchanged in kind —
  records requiring leg facts under the bare context).
- Render diff: as stated in the findings — 558 changed, all
  verb-form, each traceable to M1–M5 or the auxiliary values;
  the 12 governed-enter changes ("does not enters" → "does
  not enter") are the M2 class on multiword forms.
- Tests: generator2/tests — the paradigm completion
  invariant; the plain-frame pair sweep over six lexemes;
  modal / infinitive / negation / passive / perfect frame
  tests under both subjects; the four auxiliary state values
  under both subjects; the unattested-selection refusal; the
  register's named stock specimens convicted-before /
  passing-after on their own records; the leg-path auxiliary
  specimen through sections.render_leg.
- validate_all(): zero findings over the whole stock.
- Venue gate (job deriv-gen2-r2-20261207, archive formation,
  staged tree verified by content fingerprint from the run
  record): first fire deriv-gen2-r2-20261207-20261207T114653Z
  RED, CHECK_EXIT=1, on the ruff format leg alone
  (test_engine.py:501 — two span literals over the line
  length, in this act's own test code); cured format-only at
  a1721e3e; re-gate deriv-gen2-r2-20261207-20261207T115718Z
  GREEN, CHECK_EXIT=0, attempts 1, 231 passed, staged
  fingerprint 479e0d5f… = tree a1721e3e.
