# Per-filing classifier — rules

The standing rules of the apparatus. The record forms they govern
stand in `classifier/SCHEMA.md`; the state semantics stand in
`docs/STRATEGY-SPEC.md` §1, its era branches §3, its document-set
scope §5. A rule here states the present discipline; where a rule
depends on a value, the value is read at fire time from its source
of record, named in `classifier/SCHEMA.md` §10.

## The method

1. Per-filing, entire. A filing's per-class states are decided
   from that filing's document set and the index built over it
   alone. No EFTS query, hit store, or cross-filing cascade
   stands anywhere in the apparatus, and no archived EFTS part
   returns as a cascade in any form.
2. Machinery returns only by restoration, named and closed in
   the plan: the index builder, the typed leaf classes, and the
   section splitter, restored under `archive/MANIFEST.md`'s
   restoration rule and re-homed in `classifier/`. Everything
   else archived stays archived.

## Numbers

3. No frozen numbers. No count, size, roster, or tally stands as
   a literal anywhere in the apparatus; every such value is read
   at fire time from its source of record. A number found frozen
   is a defect of the apparatus, cured by replacing it with its
   read.
4. Numbers in filings are typed at normalization, under the
   closed grammar of `classifier/SCHEMA.md` §4. Decisions read
   the typed value, never the raw string. A stated zero is a
   typed value and is evidence; silence is not. The distinction
   is enforced at normalization, never downstream.

## Forms

5. Loose entry, promotion on price. Every form enters loose,
   whatever tier its source filed it under, and is promoted to
   adopted only on its price. A form's source, era branches,
   state claim, specimens, and price record stand on its record
   (`classifier/SCHEMA.md` §3); a form missing any of them is
   not a form.
6. Evidence or nothing. Every decision carries its evidence —
   deciding spans, basis, resolver — in the form of
   `classifier/SCHEMA.md` §6. A decision without its evidence
   does not fold, in the classifier's own output exactly as in
   an external leg's.
7. `NON_MENTION` certifies index-side only: zero hits over the
   class's full mention lexicon in the filing's own index. No
   form, pattern, or price certifies it, and no form record
   claims it.
8. `EXPLICIT_NONE` stands only on an affirmative non-use
   statement, taken by an adopted priced form or by a read.
   Silence, absence, and boilerplate never carry a cell to it.
9. Negation is span-scoped or it does not ship. Flat
   whole-document negatives never enter the form set; negation
   composes as span-scoped subtraction bounded by sentence or
   section scope.
10. Each class's cell stands on its own evidence. A mention in
    another class's vocabulary has no effect on this class's
    certification, and a scoped non-use statement credits only
    the classes its scope names. A general non-use statement
    naming no class stands on the gen record and credits no
    class cell.

## Carriage

11. Strict carriage for scoped terms. A defined term or a
    class-prefixed instrument mention denotes its own class
    only; its definition is the surrounding evidence that scopes
    it, and the prefix-less apportionment does not carry it.
12. Prefix-less carriage runs by the carriage table of
    `docs/STRATEGY-SPEC.md` §1, in both directions: a bare-term
    mention defeats `NON_MENTION` certification for every class
    the term can denote, unless the filing's surrounding
    evidence scopes the mention to one class; a non-use
    statement over a bare term credits the classes the table
    apportions, each priced on its own, and a class whose price
    falls short is withheld from the term's credit on the form's
    record.

## Tags, dictionaries, slots

13. Tags are authored, never computed. The tag vocabulary is the
    closed set of `classifier/SCHEMA.md` §5; tags are authored
    on the form record and priced with the form. A match
    surfaces as (span, form id, tags); composition aggregates
    tags per (filing, class) cell; the decision layer reads the
    aggregated tag set, not raw firings.
14. Dictionaries and slots are form content, priced like any
    other form part. Instrument names are dictionary tries — the
    standing lexicon plus the filing's own defined terms. Typed
    slots bind only when the token at the slot position
    satisfies the slot's type.
15. The year slot resolves per filing from the filing's own
    fiscal year, under the one-owner year rule: year validation
    is relative to the filing's reference year, in the standing
    window around it; no form carries a literal year or a
    literal year range.

## The matcher

16. Bounded windows only. A lookbehind is a backward pattern
    search over a bounded token window, anchored only at
    positions the forward pass already found; a lookahead is
    its mirror, a forward walk anchored at the candidate's end.
    Both price per candidate, never per position. An unbounded
    lookbehind or lookahead is not a form.
17. The matcher form is decided by probe, not by adoption. The
    candidate form — forward token trie for the phrase
    inventory, reversed trie for lookbehinds with lookaheads as
    their mirror, two-pointer composition over sorted position
    and span lists — prices against direct per-form evaluation
    on output identity and timing. The residue that does not
    convert to trie form (character-class and partial-word
    forms, variable-gap chains) is handled as trie segments
    joined by the same two-pointer composition under gap bounds,
    or as predicates over trie-anchored candidates only — never
    a return to full-text regex.

## The loop

18. Precision first. Every price states precision before
    recall. The bar is the standing bar — per-class precision
    and recall at 0.9 on the drawn face under campaign
    counting — and it does not move inside a round.
19. The adoption gate. A change — a form, a scope, a threshold —
    folds into the standing form set only on its adoption price,
    in the M-b gate's form: per-form DEV and OOS precision at
    the bar's precision leg, with the standing TP floor. Its
    DEV true positive loss stands exhaustively minimal or
    zero: every remaining lost DEV true positive is enumerated
    and shown irreducible at the bar, its recovery priced as
    costing more than the bar allows. A loss neither enumerated
    nor priced does not fold — it is recorded reverted or
    priced-not-adopted, never silently kept. A patch clearing
    a single false positive does not ship.
20. Controls run inside every round, blind, under
    `classifier/SCHEMA.md` §9. A round below the control
    agreement floor folds nothing.
21. Probing before any full run. A space — a form family, an
    era slice, a section scope, table spans, the matcher form —
    is priced by a probe, a drawn sample run under the loop's
    pricing, before any full run over it and before any build
    it might need. Each probe closes with its price and its
    disposition.
22. Exhaustion is priced in combination via single-pass trie
    batches. An exhaustion claim over a space stands only on the
    combination price: the space's forms priced in combination
    against the incumbent set on the same face, never on
    single-form prices. Because evaluation runs in a single pass
    over the token stream, parallel explore/propose/author
    workers pre-author wide candidate leaf batches into isolated
    staging ahead of each sweep so hundreds of leaves compile and
    price to exhaustion in one pass rather than serially.
    Nothing closes by assertion.
23. Rounds account in the ledger. Each round declares its frame
    at its start, prices per class × era, censuses its errors
    into the named buckets, and appends its accounting to the
    rounds ledger in the form of `classifier/SCHEMA.md` §11.
    The register is written only through the adoption act;
    rounds price against the published face and write nothing
    to it.

## Placement

24. Filing fetch and index builds are venue work, never the
    authoring machine. Placement is validated at fire time from
    the live route measures. No venue, session, or worker count
    is named anywhere in the apparatus.

## Loop guards

25. The loop's guards — anti-no-op proof of work, plateau and
    starvation escalation, structural anti-regression guards
    (bound vs. inert form ratio and `loose -> adopted`/priced
    counts, literal-negation-only diffs, dead/silent no-op
    features including live counts for `near_chain`, `between`,
    `boilerplate`, and `temporal`, and per-class control
    agreement alongside locked subsets), and audit and
    data-hygiene discipline for iterative rounds — stand in
    `classifier/LOOP_GUARDS.md`, with live non-breaking
    diagnostics emitted by `classifier/check.py`
    (`form-feature-usage`). New authoring and pricing rounds
    default to `ENearChain`/`near_chain` and `EBetween`/`between`
    (`classifier/SCHEMA.md` §14), reusable boilerplate
    sentence-class tagging (`classifier/boilerplate.py`,
    `classifier/SCHEMA.md` §15), and duration-vs-time checks
    (`classifier/temporal.py`, `classifier/SCHEMA.md` §15)
    instead of duplicating literal per-form negation strings or
    bare `or_series`. For source provenance: `acct-CIK` is old
    and flawed (true in some places, wrong in others), whereas
    `generator2` templates and rules are backed by fixtures and
    eras; any pattern mined from `acct-CIK` is strictly an
    unverified candidate seed that must be priced and tested
    against the fixture-and-era-backed gold set before adoption,
    never treated as authoritative ground truth. The guards sit
    beside these rules and override none of them; where a guard
    duplicates a rule, the guard points at the rule and the rule
    governs.

## Verdict revival

26. A verdict binds only what its price measured. Verdicts
    stand in three classes by what bound them. A verdict taken
    on read evidence — a register read, a re-adjudication
    control, a manual read — priced the idea itself; it is
    engine-independent and stands as-is, directly reusable. A
    verdict taken through an EFTS approximation priced the
    approximation, not the idea: a slack document-level NEAR
    price binds neither exact NEAR nor multi-phrase NEAR; a
    flat whole-document negation conviction does not bind
    span-scoped negation; a document-level score does not bind
    a section-scoped or a sentence-scoped form. A verdict in
    this class stands against the approximation alone; the
    form it never priced prices on its own evidence. An idea
    discarded on expressibility alone took no price and
    carries no verdict: section-scoped forms, sentence-scope
    composition, table-span forms, era-partitioned variants,
    single-pass trie matching, and typed-slot forms
    (instrument and dictionary tries, `{fy}` slots) enter as
    unpromoted seeds under rule 5, awaiting a first price. No
    exhaustion claim stands until the discarded set is swept:
    every experiment or idea previously discarded under an
    EFTS limit stands either re-entered loose and priced under
    this apparatus — in combination against the incumbent set
    under rule 22, on the DEV/OOS split, with blind controls,
    at the standing bar — or carried explicitly as unpriced,
    its missing act named. The discarded set's sources are the
    seed census (`classifier/forms/census.json`, its named
    gaps and its grounded exclusions), the archive's held
    machinery (the archive transfer census's HOLD items, the
    trie matcher and the table stage among them), the
    capability matrix's missing-anchor rows, and the forms
    priced only at document level.
