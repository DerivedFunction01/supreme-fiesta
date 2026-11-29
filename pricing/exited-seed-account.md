# Lane 10 — The EXITED_YE seed account: occurrence theory, acct-cik seed vocabulary, per-class seed forms

**Findings first.** EXITED_YE is seeded, not hunted blind: the state has
an exact occurrence theory (§1), acct-cik carries a complete
termination/settlement/maturity apparatus for it (§2 — mined from the
source modules this date, with provenance per list), and the per-class
seed forms (§3) are that apparatus composed with the class instrument
anchors from the generator pools. The forms feed one priced
combination, pass 1's, which is the spotting form of record (§5):
**(S1 ∧ term.closure) ∨ S3 ∨ term.completion ∨ term.causation =
12/15 EXITED, 0/73 NU-2 false, 5/264 ACTIVE, 4/906 INACTIVE-all** on
the current register basis (1,230 heads). The two named acct-cik gaps
stand as recorded and are carried as programme-grown seed families,
not silently absent (§4): acct-cik has **no dedesignation vocabulary**
and **no completion-as-closure vocabulary** anywhere in its modules
(verified by direct grep over `defs/` and the database_filter root
modules this date). Everything acct-cik-side enters loose
(inherited-unprovenanced, per the inventory's provenance state); the
prices that bind are the programme's own (§5).

Source of record for the seed vocabulary: acct-cik's loose source at
`~/workspace/acct-cik-scout2/main/database_filter/`, reconciled
against `harvest/acct-cik-inventory-2026-11-29.md` (lane 02, first
edition). Seeding source of record per the owner's ruling is
acct-cik's generator (`DerivativeGenerator`, `defs/derivatives_core.py`,
driven by the per-class `DERIVATIVES` configs and the `Groups` pools);
Campbell's keyword list is not a seed source.

## 1. Occurrence theory — the exact form

For a risk class C and a fiscal year with anchor date A (the fiscal
year-end), **EXITED_YE(C)** holds iff:

1. **Live in-year**: at some date d with year-start < d ≤ A, the firm
   held an open derivative position in class C (entered in-year or
   carried in — entry timing is irrelevant; the position was live
   during the year); and
2. **Closed before the anchor**: by A, every position in class C had
   ceased to exist — none of class C is held at A; and
3. Both legs are **anchor-year-bound**: use in a prior fiscal year
   with closure in that year is INACTIVE for this year, not EXITED
   (specimen of record: CIK 1004434 FY2003 — swaps closed Q2 2002 and
   expired Dec 2002 read INACTIVE for FY2003, verified 5/5 twice);
   and a position still open at A makes the class ACTIVE_YE however
   many sibling positions closed in-year (specimen: CIK 1092796
   FY2004 fx — a contract settled in-year rides inside the ACTIVE
   cell because two contracts remained open at the anchor).

The closure in leg 2 occurs in exactly these modes — the list is the
theory's enumeration, and every priced EXITED specimen on the
register instantiates one:

- **(a) Termination with settlement** — the contract is terminated
  early and a termination/settlement payment is made or received
  (cash settlement closes the position; the payment is the event's
  usual trace).
- **(b) Maturity or expiry without renewal** — the contract runs to
  its stated maturity/expiry inside the year and is not replaced;
  the position ceases by its own terms.
- **(c) Unwind / novation** — the position is unwound, or novated
  away (the firm's side of the contract ceases, whether or not a
  successor contract exists elsewhere).
- **(d) De-designation followed by termination** — hedge accounting is
  discontinued for a live position (the dedesignated flag's event),
  and the position itself is then terminated inside the year. The
  dedesignation alone is not an exit (the flag's population is
  all-ACTIVE on current gold); the exit is the termination that
  follows it.
- **(e) Completion** — a contract whose form is its own completion
  runs to completion in-year (the accelerated-share-repurchase /
  forward-purchase shape: delivery and settlement complete the
  contract; nothing remains to hold).
- **(f) Causation closure** — the hedged item ceases and the hedge
  closes with it: the debt is repaid and the swap is terminated on
  the repayment. The closure verb may attach to the debt leg; the
  derivative's exit is stated by the causation pair, not by a
  closure verb on the instrument.
- **(g) The AOCI residue signature** — the position is gone but its
  accounting tail is still moving: amounts reclassify out of AOCI
  in the current period against no live book for the class (the
  mechanical conjunction A1∧A2∧A3(∧A4) specified in term-pass1.md
  §AOCI — nonzero current-period reclassification ∧ zero
  current-period OCI recognition ∧ no current fair-value position).
  This is leg 2 read off the statements when the notes carry no
  closure sentence.

Two read-level shapes complete the theory; neither separates as a
form (both priced in pass 1):

- **Lapse without an event** — the filing shows the class in use at
  times during the year and none at the anchor, with no closure
  event stated anywhere (75288/2005/fx). In a whole read this is
  EXITED evidence; as a leaf it does not separate (1/15 at 3/73
  false).
- **Settlement by exercise of a held right** — a right entered in a
  prior year (ARS rights, a put) is exercised/settled in-year; the
  closure attaches to the underlying's sale and the in-year leg is
  an exercise, not an entry (1179929/2010/ir, n=1, candidate only).

And the terse limit: a dated closure sentence can be the whole
evidence ("The swap and option were terminated in June 1999,"
3673/1999/ir) — the termination *is* the in-year transaction there;
the form version (dated closure) is eliminated on price (14/15 at
13/73 false), the read shape is unambiguous.

## 2. Seed vocabulary — acct-cik's termination apparatus, mined with provenance

All lists from `defs/shared_context.py` unless named otherwise;
stems as acct-cik writes them (its suffix discipline is deliberate:
verb lists stop before the noun suffixes, noun lists carry them —
the split is the seed's verb/noun split, preserved).

**Closure verbs — `TERMINATION_VERBS` (31 forms).** Safe set:
expir-, matur-, terminat-, ceas-, retir-, liquidat-, unwound /
unwind, extinguish-, novat-, cancel-, rescind-, void-, withdraw- /
withdrew, discontinu-, exit-, redeem-, repudiat-, dispos-,
derecogni[sz]-, divest-, preterminat-, relinquish-, wind down.
Guarded set (acct-cik's own safeguards, carried with the seed):
clos- under `add_restrictions` with TERM_LOOKAHEADS (not before
price / rate / balance / value); exercis- under the same lookaheads;
**settl- safeguarded** — `add_restrictions` with lookbehinds and
lookaheads drawn from SETTLEMENT_MODIFIERS, so periodic settlement
("settles annually / weekly") never fires as closure. Pass 1's
finding stands on this apparatus: the expansion adds zero
evidence-string recall over the core, and the safeguarded settl-
leg prices only inside the restrictions, never as a bare stem.

**Closure nouns — `TERMINATION_NOUNS` (28 forms).** States
(strongest): expiration / expiry, maturity / maturities, maturing,
termination, redemption. Events: extinguishment, settlement
(safeguarded as above, plus the "every" lookahead), cancellation,
novation, rescission, discontinuance / discontinuation, withdrawal,
retirement, unwinding, repudiation, cessation, closure, exit,
liquidation, forfeiture, acceleration, close-out, lapse,
derecognition, wind-down, disposition, relinquishment, voiding,
divestiture.

**Settlement safeguards — `SETTLEMENT_MODIFIERS` (11):** cash, net,
daily, monthly, physically, quarterly, final, mandatory, annually,
weekly, annual. **`TERM_LOOKAHEADS` (4):** price, rate, balance,
value. These two lists are the difference between acct-cik's
settlement leg and a bare settl* stem; any seed form using settl-
carries them.

**Compositions — `defs/verb_regex.py`.** `build_strict_termination_regex`:
termination anchored to a derivative instrument in both directions
(verb + target, "terminated the swap"; target + verb, "swap
expired"), plus the advanced-termination forms ("terminated early /
in advance") — this is the strict-anchoring the programme carried
into term.closure's definition in pass 1. `build_early_termination_regex`:
termination verbs composed with prematurely and with (prior to |
before) + gap + (maturity | expiration | termination | settlement |
expiry | closing) — occurrence mode (a)'s early form, seeded as its
own family. `TERMINATION_ALL_REGEX` over ALL_TERM_TERMS (verbs +
nouns) is acct-cik's loose form; the programme's
hunt uses the strict compositions for the spot and the loose form
only as draw vocabulary.

**Guards (negative seeds) — `defs/prefiltered_lib.py`.**
`NoiseReason.TERM` (termination/expiration as a noise tag in
acct-cik's own pipeline — a termination mention alone was never
usage evidence there either) and `NoiseReason.DEAD_HIST_TERM`
("In 2019, we terminated…" — dead historical termination): the
prior-period guard, the seed-side form of leg 3's anchor-year
binding. A closure form firing inside a DEAD_HIST frame is a
prior-year closure and reads against EXITED, not for it.

**Anti-seed — `prefilter_evidence.py` `REM_TERM_PHRASES`:**
remaining (contractual) term, weighted average (remaining) term,
term to maturity, maximum term, average life. A remaining-term
surface is a live-book marker: it evidences positions still held,
and its presence for the class at the anchor is evidence *against*
the exit leg. Seeded as the combination's named counter-surface,
not as a form.

**In-year leg vocabulary — `defs/verb_core.py` `VERB_MAP`.** The
transaction class ACT (enter into, engage in, execute, transact,
purchase, convert) and the possession class POSS (hold/held,
maintain, remained open/outstanding/active, party to) are the two
halves of lane 11's S1/S3 surfaces: ACT forms spot the in-year leg,
POSS forms at the anchor negate leg 2. They enter the seed as the
combination's context legs, exactly as pass 1 priced them (S1
verbatim is lane 11's composition over this apparatus).

## 3. Per-class seed forms

Form grammar, uniform across classes: a seed form is
**closure-vocabulary (§2) composed with the class's instrument
anchors**, where the anchors are the generator's per-class output —
the `Groups` pools (CORE_UNAMBIGUOUS_BASES, AMBIGUOUS_BASES under
their strict restrictions, TRADING_BASES) crossed with each class
config's prefixes in `defs/derivatives_core.py` + the class modules
(ir/fx/cp/cr/eq_regex), materialised programme-side as the battery
extracts (`battery/<class>.json`). Generic instrument terms do not
build a class's form (R-B12). NEAR width provisional 20, as in
pass 1's leaf asks. Each form below names the leaf family it enters
(pass 1 §Leaf asks numbering) and the occurrence modes it spots.

- **All classes — `term.closure_near.<class>`** (ask 2): closure
  verbs and nouns (§2, verbs/nouns split as acct-cik splits them,
  settl- only inside its safeguards) NEAR a class instrument term.
  Modes (a), (b), (c). This is the combination's closure leg at
  leaf level; the filing-level conjunction with ask 1 is the hunt
  form.
- **All classes — `term.none_outstanding.<class>`** (ask 1):
  none-outstanding phrases (no | none | not | did not have any |
  had no | no unsettled) NEAR a class instrument term ∧ an
  outstanding/at-anchor surface. The draw's attestation surface —
  drawn for the read, never bolted onto the combination as a form
  leg (priced collapse, §5).
- **All classes — `term.early_term.<class>`**: the
  early-termination composition (verb_regex's early form: prior
  to / before + maturity/expiration/settlement, prematurely) NEAR
  a class instrument term. Mode (a) in its dated form; new family
  from this account, unpriced, enters the draw as vocabulary.
- **All classes — `term.dedesig.<class>`** (ask 4, §4
  programme-grown): dedesignat* / de-designat* / discontinu- NEAR
  (hedge accounting | designation) per class. Mode (d)'s first
  half; draws enter as flag candidates, read for the event +
  following termination, never as state evidence.
- **ir — `term.causation.ir`** (ask 5): (paid down | repaid |
  payoff | paid in full) NEAR (swap | cancelled | terminated),
  plus the Band-A capture construction (t−1 ir user whose t filing
  lacks a derivatives note). Mode (f); priced leg of the
  combination (3/15 at 0 false).
- **eq — `term.completion.eq`** (ask 3, §4 programme-grown):
  (completed | finalized | finalised | settled-inside-safeguards)
  NEAR (accelerated share repurchase | ASR | share repurchase
  forward | forward stock purchase). Mode (e); priced leg (2/15
  at 0 false, both ASR heads).
- **fx / cp / cr / eq / ir — `term.rights_settled.<class>`**
  (ask 6, candidate at n=1): (rights | put option) NEAR (exercised
  | settled at par), per class where the battery carries the
  instrument term. The exercise-settlement shape; priced on the
  hunt's return, not adopted.
- **AOCI residue (all classes, no leaf)**: mode (g) has no leaf
  form — its seed is the mechanical signature (term-pass1.md
  §AOCI) over the R-D2 specimen set, priced by the joint 08/09/10
  venue body pass. The `term.aoci_residue_lang` phrase form stays
  eliminated as a detector (1/15 at 18/264 ACTIVE).

## 4. The two gaps, carried as programme-grown seed families

- **Dedesignation vocabulary — absent from acct-cik entire.**
  No dedesignat* / de-designat* form exists in any acct-cik module
  (grep over `defs/` + database_filter root, this date); its
  discontinu- stems live in TERMINATION_VERBS/NOUNS as generic
  closure vocabulary, never composed with hedge accounting. The
  seed family `term.dedesig.<class>` (§3) is therefore
  programme-grown, specimen-first (the register's 6 flag heads and
  the discontinuance specimens in lane 13's growth queue,
  `harvest/acct-cik-growth-queue.csv`). It is carried in this
  account as a named gap with its programme form stated — not
  silently absent, and not back-attributed to acct-cik.
- **Completion-as-closure vocabulary — absent from acct-cik's
  termination lists.** TERMINATION_VERBS carries no complet* /
  finali[sz]* form; the ASR completion shape is programme-grown
  likewise, from pass 1's two specimens (26172/2016/eq,
  60667/2024/eq — caught by term.completion alone at zero false).
  Its seed family is `term.completion.eq` (§3).

## 5. The priced combination the seeds feed (form of record)

**(S1 ∧ term.closure) ∨ S3 ∨ term.completion ∨ term.causation** —
pass 1, on the current register basis: **12/15 EXITED, 0/73 NU-2
false, 5/264 ACTIVE, 4/906 INACTIVE-all.** Legs: S1 (lane 11's
in-year transaction surface, verbatim) ∧ term.closure (the §2
apparatus, expanded set = core set on this basis — the expansion's
value is the specimens it names, §3's completion family among
them); S3 comparative disappearance; completion; causation. The 5
ACTIVE fires are partial-closure books — correct exit-*event*
spots; the EXITED *verdict* additionally requires the read's
none-at-anchor attestation (leg 2), which is a read act, not a
form leg: the combination ∧ NU-2-pattern prices at 3/15. The
hunt this account seeds therefore draws on the combination's legs
and on ask 1's attestation surface *in parallel*, and the blind
read joins them — the same division pass 1 priced, now stated as
the draw's composition rule for lane 13's spec and lane 02's leaf
build. Eliminated forms stay eliminated (dated closure; lapse as
a form; dedesig_lang and aoci_residue_lang as detectors — §3,
term-pass1.md).

## 6. What this account discharges and what remains owed

Discharged: the seed account itself — occurrence theory, seed
vocabulary with provenance, per-class seed forms, the two gaps
carried named, the priced combination stated as the fed form.
Lane 13 composes the EXITED hunt draw from §3/§5; lane 02 builds
the leaves (asks 1–6 plus the new `term.early_term.<class>`
family). Still owed, unchanged: the term v1 body price
(term-pass-2, venue), the AOCI mechanical price (joint 08/09),
and the hunt draw's blind-read return, on which trigger (b)'s
EXITED floor question settles.

## 7. EFTS translation record (lane 02's build, 2026-11-29)

The seven families are built as **24 leaves** in EFTS form, staged
for counts (job derivative-efts-counts-term). Build grammar: every
family composes as an OR-group NEAR(20) the class's instrument
group (the battery's per-class instrument phrases — R-B12 held in
the build). Translations and their losses, as lane 02 names them —
the seed forms above are the theory forms; this section is what
EFTS actually carries of them:

- **Probe gate (the whole set)**: the OR-group-as-NEAR-operand
  syntax is unproven on EFTS. One probe leaf rides the next local
  counts fire (nd2l); the term set fires immediately behind its
  verdict. If the syntax fails, the fallback is per-surface
  leaves, priced separately before firing.
- **none_outstanding**: builds as the none-phrase group NEAR the
  instrument group per class; the outstanding/at-anchor leg rides
  the family's filing-level conjunction (leaf (1) ∩ leaf (2)) —
  the split the ask specifies.
- **Settlement**: enters closure_near only in its safeguarded
  surfaces — cash / net / final settlement. The bare settl- stem
  has no EFTS form for its lookbehind safeguards and does not
  build bare. The safeguard survives as surface selection rather
  than as lookbehinds.
- **clos- / exercis- verb stems do not build**: their
  TERM_LOOKAHEAD safeguard (not before price / rate / balance /
  value) has no EFTS form. The noun "closure" (TERMINATION_NOUNS)
  builds as listed. Consequence, stated plainly: filings whose
  only closure surface is a bare clos-/exercis- verb ("closed the
  swap") are outside the leaf set's reach and remain read-level
  and body-pass territory — the combination's body price
  (term-pass-2) is where that reach is measured, not assumed.
- **dedesig**: builds per class against the instrument group; the
  discontinu* NEAR (hedge accounting | designation) leg builds
  once as a gen leaf, class-generic as specified.
- **early_term**: builds by enumerating the gapped surfaces
  (prior to / before × the six event nouns × its/the fillers,
  plus prematurely) as the anchor group.
- **causation.ir, rights_settled**: build exactly as specified.

Provenance in lane 02's leaf record: the five acct-cik families
enter as inherited with this account as basis; dedesig and
completion.eq are marked programme-grown. The discharging record
for this lane's leaf-asks owed item is lane 02's leaf-count record
when the counts land, behind the probe verdict.
