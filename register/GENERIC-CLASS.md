# The generic class (gen) — sixth register class, panel design

Owner correction 2026-12-01: the panel was missing the
generic/fallback class that Campbell has and acct-cik has. The
register decided five classes only (ir/fx/cp/cr/eq); a firm-year
whose derivative use is attested in present-use form but stated
only generically — derivative instruments named, no class language
— had no home in the panel: it was forced INACTIVE against classes
it may well use, or dropped. This spec enters the generic class in
the panel's design. Status: design landed; the class prices at
transfer on the programme basis (§5) before its first gold rows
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

## 5. Pricing at transfer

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
