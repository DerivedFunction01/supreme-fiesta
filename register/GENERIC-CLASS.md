# The generic class (gen) — sixth register class, panel design

Owner correction 2026-12-01: the panel was missing the
generic/fallback class that Campbell has and acct-cik has. The
register decided five classes only (ir/fx/cp/cr/eq); a firm-year
whose derivative use is attested in present-use form but stated
only generically — derivative instruments named, no class language
— had no home in the panel: it was forced INACTIVE against classes
it may well use, or dropped. This spec enters the generic class in
the panel's design. Status: design landed; the class prices at
transfer on the programme basis (§6) before its first gold rows
enter.

## 1. Definition, by the two sources

- **Campbell's residual category**: derivative use attested, risk
  class not specified in the disclosure. The class holds exactly
  that stock — present use the filing states without attributing
  to a risk class.
- **acct-cik's gen form**: the gen family of the tagging —
  `gen_regex.py`'s GEN_DERIVATIVE_PATTERNS (the derivative/hedge
  base compounded with the instrument suffixes: derivative
  contracts / instruments / agreements / arrangements,
  hedging instruments, derivative financial instruments, embedded
  and OTC derivative compounds) and the generator's generic
  constructions (generator2's narrative forms that state
  derivative use without a class narrative). The class's surface
  vocabulary is that family's: a generic derivative term in a
  present-use construction.

The five classes' standing treatment of generic evidence is
unchanged beside it: R-B12's combination rule still governs class
attribution (a generic instrument term requires class context to
ground a class row). The gen class is where generic present-use
lands when no class context resolves it — it is not a second route
into a class row.

## 2. States and evidence form

States mirror the trio — ACTIVE_YE / INACTIVE / EXITED_YE — plus
the DEDESIGNATED flag where the generic evidence carries it (a
generic statement that designated hedges were discontinued in-year
sets the flag on the gen row under the same attestation rules as
the five classes).

The evidence form is present-use-anchored generic derivative
language. The phrase-lock and anchor rules bind the gen class
identically to the five: a generic mention is a population leaf,
not evidence (SPEC's anchor passage); generic evidence prices only
in a present-use construction — a position attested at the anchor,
an in-year transaction attested, an express non-use attested —
under the same genus ladder (anchor attestation, in-year life with
attested exit, express non-use / practice-only) that prices the
five classes. Permissive and potential-use generic language is not
present use (checklist item 1 applies to the gen class first of
all: generic modal prose is the family's largest false surface).

## 3. Boundary rules

- **Generic is a floor, not a residue bin.** A firm-year decided in
  any of the five classes is never also decided generic for the
  same evidence: evidence that grounds a class row is class
  evidence, and the gen row does not duplicate it.
- **Promotion.** Generic evidence that resolves to a class on read
  promotes out of generic into that class; the register records
  the promotion (the gen row's entry names the class row it
  promoted to, and the gen row does not stand decided on that
  evidence afterward).
- **The named combination.** Five-class INACTIVE with generic
  ACTIVE stands as its own named combination — the firm uses
  derivatives, class unattributed — never silently merged into
  either side: it does not make any class row ACTIVE, and the five
  INACTIVE rows do not make the gen row INACTIVE.
- **Row carriage.** Gen rows are evidence-carried, not
  completion-owed: a gen row is recorded where the read attests
  generic evidence (present-use, exit, or express non-use in
  generic form); absence of a gen row records that no generic
  evidence was attested, and is not an UNRESOLVED. The five-class
  completion obligation per filing is unchanged, and the gold
  measure (five class heads decided) does not require a gen row.

## 4. The bound — the census's gen line corrected

The gen family's leaves are bounded by the derivative/hedging
context term itself. The unbounded-form census's mechanical test
(bounded iff the leaf's own query carries a class term, a
derivative/hedging context term, or a named instrument) misreads
the gen family's bound where it counts the family's 331 leaves
unbounded: for the gen family the context term is not a second
element beside the subject — it IS the subject, carried in the
leaf (a "derivative instruments" leaf carries the derivative
context term as its subject phrase). The family's bound is
context-bound, subject-carried; its pricing discipline is the
present-use anchor construction of §2, not an additional term.
The census's gen line corrects accordingly: the 331 gen leaves
reclassify from unbounded to context-bound (subject-carried), and
checklist item 6's evidence base reads corrected. The correction
is executed in the census file at lane 02's seat on this spec's
ruling; the remaining unbounded stock (non-gen leaves) stands as
counted.

## 5. Decision-stage integration (owner-directed 2026-12-01)

The generic question enters the decision stage under a conditional
trigger; there is no corpus re-run.

- **The trigger is mechanical, never model-judged.** The generic
  question is asked only when a hit-store condition fires: a filing
  (retro pass) or span (prospective intake) carries gen-family hits
  in present-use-anchored form AND no class ACTIVE stands on that
  evidence. No trigger, no question — the five-class calls are
  byte-identical to today, so the untriggered corpus pays zero
  added tokens.
- **The question is two-part, class separation first.** On a
  triggered span the model first attempts class attribution on a
  careful read — the span may resolve to a class the leaf routing
  missed; that is the promotion path of §3, recorded as such. Only
  if the span does not resolve does it return the generic state
  (the trio + DEDESIGNATED where carried). R-B12 is preserved: a
  generic read never routes INTO a class row except through this
  stated promotion on the span's own text.
- **No re-decision of the decided stock.** The decided filings
  stand. The retro leg is a targeted pass over a mechanically
  computed intersection only: filings with gen-family hits present
  AND all-five INACTIVE AND no class ACTIVE anywhere — computed
  from the hit store + register at zero model cost (lane 02
  computes the intersection and its size first; the token price of
  the pass is stated from that size BEFORE any model spend, in the
  batch-account form). Filings decided ACTIVE in any class are
  excluded by the floor rule of §3.
- **Prospective riding.** New intake (the 5K expansion batches
  onward) evaluates the trigger at span intake; triggered spans
  carry the generic question in the same call as their class
  questions where a call exists (state billed once), or in a
  gen-only call where none does. The zero-hit controls never
  trigger (no gen hits), so the control stratum is untouched.
- **Form pricing before decisions.** The generic question is a form
  change: its state block (this spec's definition + checklist item
  1 named as the largest false surface) prices on a panel drawn
  from gen-hit specimens before it carries register decisions —
  Jev at the instrument-of-record bar, d1.2 carrying per its own
  bar, per MODELS.md's standing adoption rule. No mid-pass assembly
  change.
- **Calibration before the full retro pass.** The intersection's
  size (889 as first computed) is a ceiling, not a fire order.
  First a calibration draw from the intersection — era-stratified
  across the register's era bands (pre-2001 / fas133 / fas161 /
  offsetting / asu) at the floor form, 30 filings per era, 150 in
  all, seeded — blind-read on the programme basis; the draw states
  the generic yield per era (promotions to a class / generic
  ACTIVE / generic INACTIVE / UNKNOWN). The full pass fires only
  on the calibration's price: if the yield is thin, the trigger
  tightens (e.g. present-use-anchored gen hits required in the
  annual filing itself, not any accession) and the pass re-sizes
  from the tightened intersection, its count re-computed
  mechanically at lane 02 before any further spend.
- **Calibration outcome and the scoped retro adoption (2026-12-02,
  catch-up 601; adoption call at the coordinator's seat).** The
  calibration closed at 150 of 150: gen ACTIVE_YE 3 (all
  pre-2001), INACTIVE 146, UNKNOWN 1 standing (91419_2012,
  incorporation boundary, behind its EX-13 capture). Era yields:
  pre-2001 3/29 (10.3%); fas133 0/31; fas161/offsetting 0/59;
  asu 0/30. The retro pass fires in the SCOPED form: the
  pre-2001 pool only (66 filings, expected yield ≈7 generic-only
  ACTIVE at the measured rate), firing on lane 02's genpanel2
  form-pricing account when it lands, without re-pricing — the
  per-decision price firms from that account and the leg's spend
  is small against the Liquid pool. The later-era leg (823
  filings) is HELD, not cancelled: zero yield across 120
  calibration reads is this section's named trigger-tightening
  condition, and the leg re-opens only on new evidence — a
  tightened trigger form, or a later-era calibration specimen
  that resolves gen ACTIVE.
- **UNKNOWN is a routing state, narrowly caused — boilerplate is a
  decision, never an UNKNOWN.** The class's decided states are the
  trio entire (ACTIVE_YE / INACTIVE / EXITED_YE); UNKNOWN is not a
  fourth verdict and carries no decided count at any point in its
  life. The generic question's state block carries the false_friend
  rule in effect: policy and mechanics language, hedge-accounting
  and valuation prose, generic capability statements, and modal
  programme language (checklist item 1's family) are DECIDED —
  false_friend on the span, INACTIVE-side at the filing — exactly
  as RULES.md items 3–4 draw the line for the class questions. A
  span that is boilerplate does not park in UNKNOWN; it is decided
  and leaves the queue. UNKNOWN is reserved for a span carrying
  present-use-anchored generic language whose resolution genuinely
  fails in-span, with the cause named per row: the anchor form
  ambiguous between two readings; the span truncated at its
  evidence boundary; self-reference unattributable, so the subject
  cannot be fixed. A row without a named cause is not UNKNOWN — it
  returns to the model form as a defect. Filing grain: if every
  triggered span returns UNKNOWN, the filing's generic state is
  UNKNOWN, not INACTIVE. UNKNOWN rows resolve only by the
  blind-read conflict queue (a read decides them), never by model
  re-ask; a row still UNKNOWN after its read stands as a named
  specimen in the register, not as silent stock. The calibration
  draw prices the carry: it reports UNKNOWN's composition — count,
  named causes, and the boilerplate share — where boilerplate
  found inside UNKNOWN is a form defect counted separately from
  the UNKNOWN rate's priced bound, cured in the state block and
  re-priced, not absorbed into the rate.
- **Blinding — the model never sees the class results.** The
  generic question's context carries the span and the generic
  state block only: not the filing's class decisions, and not the
  trigger's condition (a model told all five classes read INACTIVE
  here is being told where to look — the trigger condition is
  itself information and biases toward generic ACTIVE /
  promotion). This binds the retro pass outright. For prospective
  riding, the same-call form is conditional on a leakage
  measurement in the form pricing: the panel runs the generic
  question in two forms — blinded (span only) and exposed (the
  call's class results visible in shared context) — and the
  divergence is priced; same-call riding stands only if the
  divergence is nil within the panel's noise, otherwise the
  generic question always fires as a separate gen-only call. The
  default is blind until the measurement clears.
## 6. Pricing at transfer

Like every external input, the class prices at transfer on the
programme basis before adoption: file-order labels over current
gold (the register's reads whose evidence attests generic
present-use, generic exit, or generic non-use, re-derived from the
read evidence), era-split, EFTS-expressible forms only — the
gen_regex compounds and generator2's generic constructions as the
candidate leaf stock, each leaf priced per era against the gold
labels at the register's bar. The counts battery's gen leaves are
that stock's counted form; their standing is lane 02's account
under §4's corrected bound. No gen gold row enters before the
transfer pricing lands at this seat.

