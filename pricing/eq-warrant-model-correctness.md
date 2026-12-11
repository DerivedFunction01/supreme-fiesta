# Was the decision model right on the warrant material? — correctness account and the rule-6 lock-in (lane 15)

Findings first. **(1) The priced ruleset and the owner's refinement now diverge in the text itself**: rule 6 of the stage assembly reads "Warrants or conversion features the firm ISSUES on its own stock are not its equity-derivative positions — they make the span false_friend for eq unless a held equity contract is also stated." That is the pre-split rule — issuance alone decides. Under the ASC 815-40 split it is wrong for liability-classified issued warrants, and any lane or stage run carrying the old sentence will keep producing the old verdicts. **(2) On the one specimen the span panels cover, the instrument of record was wrong on the one span that matters**: Jev decided all four of 1581760 FY2024's eq spans false_friend; the span golds are false_friend ×3 and present_use ×1 — the miss is eqA2, the span stating the held Related Party Warrant. **(3) On the split's own subject — liability-classified issued warrants — the model has never been scored**: none of 1819493 / 1818382 / 1390478 carries a stage label or a panel span, so there is no model verdict to call right or wrong; under rule 6 as written the stage would decide those spans false_friend, which the locked rule now forbids. The split is untestable on the existing panels — they contain zero spans whose subject is a liability-classified issued warrant.

## The specimen scoreboard (span level, Jev = instrument of record)

1581760 FY2024 eq (gold cell ACTIVE_YE, resting on held warrants — unchanged by the split):

| span | span content | span gold | Jev (priced assembly) | verdict |
|---|---|---|---|---|
| eqA1 | employee options / PRSUs / RSUs | false_friend | false_friend | correct |
| eqA2 | held Related Party Warrant ($3.9M at YE) stated in the same span as the issued warrants' equity-classification paragraph | **present_use** | **false_friend** | **WRONG — missed present_use** |
| eqA3 | own convertible notes, converted in 2024 | false_friend | false_friend | correct |
| eqA4 | 7,761 issued own warrants (equity-classified) + plan options | false_friend | false_friend | correct — and correct under the split too: equity-classified is the carve-out's true scope |

The eqA2 mechanism is visible in the ablation record: with rule 6 removed, eqA2 is the fixed panel's only missed span; the span mixes a held position with issuer text, and the model let the issuer text swallow the holding — despite rule 6's own held-warrant sentence and its "unless a held equity contract is also stated" clause. This error is holder-side, not a classification error: the split does not change eqA2's gold. It is a calibration item in its own right (mixed held+issued spans), and it is the same shape as the stage-label misses below.

The other five specimens (1819493, 1818382, 1390478, 1376804, 1712543) were reader-decided gold; no stage label exists for any of them in the seen-pass1 labels and no span in the bakeoff or enlarged panels — nothing to score. d1.2 (the carrier) likewise never decided the six in any artifact at this seat.

## The stage-label population (d1.2 @0.7, seen-pass1): the errors are holder-side

Over the 66 warrant-naming eq gold cells that carry stage labels: 30 agree INACTIVE, 29 gold-INACTIVE stand RESIDUE, 1 agrees ACTIVE. Every hard disagreement is on the holder side, none on issuer classification:

- **Stage INACTIVE against gold ACTIVE_YE ×3** — 29915 FY1997 and FY1998 (warrants held as investments), 40211 FY2008 (warrants on other companies' stock held at the anchor): missed held positions, the eqA2 shape at cell level.
- **Stage INACTIVE against gold EXITED_YE ×1** — 29915 FY1999 (the held Schlumberger warrant position exercised during 1999).
- **Stage ACTIVE_YE against gold INACTIVE ×1** — 3202 FY1999 (the filing's equity-linked holding is an investment security; the stage over-certified).

And the split's own exposure inside the agreed mass: of the 30 gold-INACTIVE cells the stage also certified INACTIVE, exactly **2 carry liability markers in their payloads — 1128361 FY2003 and 314203 FY2009**. If specimen verification confirms liability classification in their filings, both the gold row and the stage label flip together; they are the calibration queue's first verification items, named here as candidates, not counted as flips.

## The lock-in: rule 6 amended to the filing's classification

Proposed replacement for rule 6's issuer sentence (the held-warrant sentence stands unchanged):

> Warrants the firm ISSUES on its own stock are classed by the filing's own classification: warrants the filing carries as a derivative liability — failing indexation or equity classification under ASC 815-40, remeasured at fair value through earnings — are present_use for eq, a derivative position the issuer itself reports; warrants the filing classifies in equity (recorded at grant-date fair value, not revalued) are not the firm's equity-derivative positions and make the span false_friend for eq unless a held equity contract is also stated. Conversion features the firm issues stay under the embedded-features rule (bifurcated and carried = classed by underlying; not bifurcated = no position).

Adoption carries the programme's own proof burden, and the panel gap prices it: the fixed and enlarged panels contain **zero** spans stating liability-classified issued warrants, so the amendment cannot be priced by ablation on the existing basis — it needs a span set built from the verified specimens (1819493 both classes liability; 1818382 split inside one filing — private liability / public equity; 1390478 liability under the put form) plus the two marker candidates above once verified, run as an input iteration with the before/after decisions reported per span. Until that price lands, every stage run should carry the amended text only as the candidate assembly, and cells spotting warrant-liability text route to readers — the same disposition the eq × FAS 161 hold used for the bifurcated form.

## The reassembly's inputs (the standing item at this seat)

The candidate text above is one of three inputs the next reassembly iteration composes; none enters the pinned assembly mid-batch, and all three price together on the reassembly's specimen span set when that item is priced:

1. **R-D6 v2** — holding, not balance-sheet carrying, grounds the held-warrant positive leg (register v14 divergence).
2. **R-B2 v3** — the freestanding-vs-embedded classification split for own-share instruments (register v16; the candidate text above, widened from warrants to freestanding instruments).
3. **The EXITED typed outcome** (added 2026-11-29, coordinator-validated external review, dispositioned in lane 13's record) — the stage's outcome set gains a distinct `exited_in_current_fy` (active during the fiscal year, settled or matured before its end) split from `historical_prior_year`. Premise: lane 13's agreement account (3 of 10 gold EXITED certified INACTIVE wrong, 7 to residue — R-D2 folds exits into historical_only) and term-pass-2's transfer measurement (S1 ∧ closure spans spotting 6/13 EXITED at 10/668 INACTIVE).

## Calibration queue (named, in order)

1. **Rule 6 amendment + specimen span set** (above) — the lock-in itself; without it the stage and the register diverge on every liability-classified warrant span from here on.
2. **Mixed held+issued spans** — Jev's eqA2 miss and the 29915 / 40211 stage misses are one shape: a held warrant stated beside issuer or investment text. The input fix is span construction (split at the instrument boundary), priced on those specimens.
3. **1128361 FY2003 and 314203 FY2009** — verify the filings' warrant classification; on confirmation both rows enter the flip census and their stage labels are recorded as split-caused errors, not model errors (the model followed the rule as written).
4. **3202 FY1999** — the one over-certification: an investment security read as a position; the counterweight specimen so the calibration does not drift one-way.
