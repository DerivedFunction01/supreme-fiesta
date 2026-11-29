# Knowns register — core contract

Classes of record: **ir, fx, cp** (covered by the oracle panel CSV) **plus cr and eq**, whose class core comes from acct-cik's libraries (battery/cr.json, battery/eq.json) — the panel carries only the three, so cr/eq rows record panel_reading as `not in panel` and rest on source adjudication alone.

**Warrants and convertibles are out of the eq class** (owner question, settled 2026-11-28): an equity swap (or forward, or purchased option) is a contract a firm enters to take or hedge equity exposure — derivative *usage*. A warrant or a conversion feature is an instrument the firm *issues* as financing; its derivative accounting follows from liability/equity classification, not from a risk-management decision, and the firm is the writer, not the user. They are different in kind, so: the eq row's state prices contracts only, and issuer instruments are recorded in the eq row's feature payload (`eq.issuer` — warrants / conversion feature, with its own sub-state) so the specimens are never lost. This matters mechanically: SPAC warrant liabilities are exactly what produced the panel's user=1-with-no-class-flags shape (Galena, Humacyte in the register), and folding them into eq would contaminate the class's pricing with capital-structure noise — the EQ lane's named contamination family, now with its boundary drawn. Whole-document capture completes one row per class for **all five** classes per filing; a filing already in the register with only the three panel classes is owed a completion pass for cr/eq, drawn from the register itself.

Every known carries the complete core; a row with an incomplete core is rejected at write time (DISAMBIGUATION-PLAN.md, register schema).

Core fields (all mandatory):
- cik, fiscal_year, risk_class (one row per class; a source look completes one row per class for the filing)
- state (ACTIVE_YE / INACTIVE / EXITED_YE / UNRESOLVED+reason) and dedesignated flag
- accession, document, location_in_filing (section/note + textual locator)
- evidence_document: which document of the filing's set carried the evidence this row rests on — `primary` or `ex13`. **Per row, default `primary`**; a row whose state was read from the exhibit carries `ex13`, so the register can price how much of the gold set (and later, of the classification) rests on exhibit-carried evidence.
- panel_reading (user/fx/ir/cp flags or blank), tree_reading (tier + pass that decided, or "not run")
- resolving_lane, resolver, resolution_date
- supersedes (register id of the entry this replaces, or null)

Feature payload: namespaced keys (lane.*), tri-state (found / found-absent / not-assessed-by-absence), registered in register/FEATURES.md before use.

## Adjudication protocol — the gold set must not be phrase-blind (owner, 2026-11-28)

The register is the ground truth every phrase set is priced against, so its own construction must not be phrase-driven: an adjudicator who *finds* derivatives by searching a rigid phrase list produces a gold set that can only ever confirm that list — the tail forms (novel wordings, era-specific vocabulary, instruments named by description rather than by name) become invisible, and every recall figure priced against the register is silently inflated. The risk concentrates in INACTIVE verdicts and in the pre-2001 era, where reporting is sparse, unanchored (no Item 7A), and phrased in the era's own vocabulary. The protocol:

1. **Read first; the verdict comes from the read.** Each filing is read whole-document, in order — notes, MD&A, and (post-FAS 133) Item 7A in full; pre-2001, the whole text, since no section anchor exists to shortcut to. The state and its evidence locator are recorded from the read.
2. **Search is a completeness check after the read, never the instrument of the read.** After reading, the adjudicator runs a deliberately over-broad stem sweep (deriv-, hedg-, swap-, the class stems, fair value, notional) over the body. A sweep hit the read did not cover must be eyeballed and, if it carries evidence, the row is corrected. The sweep can only add findings; it can never create or remove a verdict on its own, and a verdict resting on the sweep alone is invalid.
3. **INACTIVE is an attestation, not an absence of hits.** An INACTIVE row certifies the full read happened (the core's "looked, no evidence" semantics). Each filing's rows carry a payload key `read.coverage` (registered in FEATURES.md): `whole` (full read + sweep) — the only value that licenses INACTIVE — or `partial` with the reason, which caps the filing's rows at UNRESOLVED for any class the uncovered part could speak to.
4. **The tail is hunted deliberately.** Per batch, the adjudicator names what tail forms the batch surfaced (description-named instruments, era vocabulary, zero-cost and vernacular forms) in the batch report; each new form is a battery expansion candidate for the lanes, so the gold set functions as a discovery instrument, not only a label store. Pre-2001 batches additionally read against the era's own mined vocabulary (from the era's fixtures), never against a post-133 list imported into the era.
5. **The gold set is itself priced.** A blind re-read audit — a second reader, no phrase list, no first verdict shown — re-reads a rotating sample of INACTIVE filings; the register's own false-negative rate is reported with the coverage state. A gold set that has never been audited for its misses is an unpriced instrument, and recall priced against it is provisional until the audit runs.

## Document-set rule for delegating primaries (owner correction, 2026-11-28)

The candidate unit is the filing's document set, and that binds adjudication, not only harvest: when a primary delegates its substance to an EX-13 (annual report to shareholders incorporated by reference), **the look routes to the exhibit** — the state is read from the EX-13, where the disclosure actually lives. A delegating primary is never UNRESOLVED merely because the primary is a stub. UNRESOLVED is correct only when the exhibit itself cannot be obtained or read, and the row's note must then name the exhibit, the attempt made, and where the look is routed (lane 02's capture list) — an UNRESOLVED that does not name its missing document is an incomplete row.
