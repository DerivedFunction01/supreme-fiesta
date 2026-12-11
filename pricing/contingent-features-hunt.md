# Contingent-features hunt — priced account (lane 12)

## Findings

The contingent-features cell resolves into three forms, priced over the
register's seven ACTIVE cr filings (874766 FY2013, 1047469 FY2010,
5272 FY1996–2000; audit-claims issued by lane 13, bodies read entire
from the held regbodies store):

1. **A credit derivative's own credit-event payout term is the instrument
   itself, not a contingent feature.** It grounds cr wherever found and
   adds nothing to this cell; counting it would collapse the cell into
   "CDS exist". Present in all seven filings (that is what makes them
   cr ACTIVE).
2. **Contingent apparatus keyed to a party's credit standing — the
   ASC 815 "credit-risk-related contingent features" disclosure form —
   is context in every instance: 0 of 7 as a cr position.** Own-ratings
   collateralization/termination triggers, cross-default termination,
   CSA threshold step-downs, and AIG's named "collateral credit
   triggers" operate over the whole derivative book (all classes), are
   typically keyed to the registrant's *own* rating, and their
   consequence is collateral or termination of host positions, never a
   credit payout. The apparatus joins the `creditdq.context` family:
   corroboration over a host book, never cr evidence.
3. **A contingent term inside a non-derivative host instrument whose
   own payment obligation the credit event reduces is a cr position —
   exactly one specimen in seven filings:** AIG FY1997's credit-linked
   notes issued by AIGFP ($503.4M carrying value, Note 9): "payment
   obligations under these notes would be reduced or eliminated upon
   the occurrence of a payment default or a bankruptcy event with
   respect to certain third party credit that is being hedged." The
   contingent term is the payout term; the position classes cr under
   R-B15 by its trigger substance and needs no new rule. Adjacent
   specimens: Allstate's held principal-forfeiture credit-linked
   securities ($64M maximum at risk) ride the cr book as invested
   positions; the R-B15 bond puts (59558) are the bought side of the
   same economics in option form.

No verdict changes in any of the seven filings: each is cr ACTIVE on
its plain credit book, and no apparatus found would ground cr in a
filing lacking one — consistent with the 101-filing account (apparatus
mass everywhere; 98 of 101 cr INACTIVE).

## Kept (position form)

- **5272 FY1997, credit-linked notes (the cell's one specimen).** As
  above: issued to hedge the same AFS portfolio as the $444.0M credit
  derivatives of record; trigger never fired in-year; term outstanding
  at the anchor. Housed in the debt note, not the derivatives note —
  the form a cascade must not require a derivatives-note seat for.

## Eliminated (apparatus as context, per filing)

- **874766 FY2013 (Hartford):** the filing's only true contingent-
  features apparatus — own-financial-strength-ratings provisions over
  the entire bilateral book: below certain ratings, counterparties may
  demand immediate and ongoing full collateralization and, in certain
  instances, immediate settlement ($1.2B net-liability FV under the
  features, $1.4B posted; one-notch downgrade ≈ $12M additional, two-
  notch ≈ $33M; $536M notional terminable at BBB+/Baa1). CSA thresholds
  with ratings step-down likewise. The Glen Meadow contingent capital
  put ($500M, carried in the derivative notional table) has no credit
  contingency at all — exercisable at the registrant's election at any
  time; a financing facility, eliminated despite its name and seat.
  Guaranty-fund assessments are a statutory regime, not a position.
- **1047469 FY2010 (Allstate):** the ASC 815 complex over the whole
  MNA book — ratings-fall termination events, cross-default termination
  (pre-determined debt thresholds), ratings-keyed CSA collateral
  ($448M gross liability FV containing the features, $171M posted,
  $22M maximum additional if all triggered concurrently). Ratings-based
  pricing grid on the $1.0B revolver likewise context. Nearest miss:
  the PMI runoff support agreement (pay divested-book claims if PMI
  fails covenants and fails to pay) — guarantee-terms form, decided
  context.
- **5272 FY1996–2000 (AIG, all five years):** "collateral credit
  triggers" / "credit triggers" named as a counterparty credit-
  enhancement technique in every year (2 specimens per year), always
  an enumeration item over the ir/fx/eq book, never specified — no
  rating level, threshold, or consequence disclosed in any year.
  Around it, identically context in all five years: ISDA set-off /
  close-out netting, discretionary collateral keyed to counterparty
  creditworthiness, unconditional parent guarantees, commitments to
  extend credit, and the VRDN remarketing-failure purchase commitment
  (FY1997–98; a liquidity trigger, not a credit event — the AIG run's
  nearest miss).

## Carried

- **AIG's credit triggers at term level (all five years).** The
  technique is named, its terms never disclosed; whether any trigger
  embedded in a credit-derivative contract itself (rather than the
  ir/fx/eq book) exists is undecidable from these bodies. Classified
  context by placement; the term-level question is a pre-FAS 133
  disclosure limit, not an ambiguous specimen.
- **AIG's credit derivatives' own contract terms (all five years)**
  are disclosed only functionally (hedged amounts $2.4B FY1996,
  $444.0M FY1997, $435M FY1998, $182M FY1999, $182M FY2000); whether
  they embed contingent features is undecidable from the source.

## Disposition

The cell is priced and closes in this form: contingent apparatus is
context as a class (priced 0/7 as a position, over the two modern
filings where it is fully specified and the five AIG years where it is
named); the position form is a host instrument's credit-contingent
payment term (CLN form), classed cr under R-B15 with no new rule
required. A cascade leaf for the apparatus would fire on the
creditdq.context mass and price at zero; a leaf for the CLN form is a
cr position leaf, already covered by the credit-instrument forms.
