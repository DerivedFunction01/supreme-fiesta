# Growth queue — priced entries (lane 13, 2026-11-29)

**Findings first.** The mechanical queue (`acct-cik-growth-queue.csv`)
names gaps; this companion prices the **precision side** of the
acct-cik families no lane owns, each entry naming both sides — the
recall leaf family as it lands, and the role it plays as evidence or
context inside the cascades — so adoption is one decision per family.
Prices rest on register specimens and rules already on record; a
family with no register specimen behind its precision role is marked
unpriced rather than asserted. The derivation principle governs
throughout: these families spot and propose; verdicts ride on the
combinations named.

| Family (acct-cik source) | Recall side (leaves as they land) | Precision role (priced) | Basis |
|---|---|---|---|
| **Trading statement** (`trading_regex`, trading-purpose forms) | trading-purpose leaves per class, loose | **Position evidence in combination**: (trading statement ∧ class instrument ∧ subject attribution). A held-for-trading / trading-activities statement over the filer's own book asserts positions held — present use by stance. Refused in combination when the trading vocabulary attaches to regulation (CFTC/CPO frame) or to client assets | Virginia Power 103682 FY1997 cp ACTIVE_YE grounded on the wholesale power group's trading book; AMG 1004434 / Brightrock 1059689 CFTC-frame specimens read context. Era split: pre-133 "trading" is desk language, post-133 "held for trading" is a classification term — evidence-side in both eras under the same combination |
| **PnL / AOCI** (`acct_std` outcome surfaces; `prefilter_evidence` FINANCIAL_OUTCOME_VERBS, REM_TERM_PHRASES) | outcome-statement leaves (AOCI balances, reclassification lines, derivative gain/loss lines) | **Corroboration only, never grounding alone.** AOCI half **decided**: R-D2 v2 (corroborates present use only for a live hedge; discontinued-hedge reclassification is historical_only; the mechanical residue signature — reclassification nonzero ∧ current-period OCI zero — is lane 10's A1∧A2∧A3 form, the in-flight precision instrument over this surface). Earnings-line half priced by symmetry: a nonzero current-period derivative gain/loss line corroborates; a nil line corroborates absence (AMG FY2003: derivative OCI change nil, corroborating INACTIVE) | R-D2 v2 and its Darling specimen; lane 10's signature; AMG 1004434 FY2003 |
| **Accounting-standard statements** (`acct_std`, adoption/ASU prose) | standard-citation leaves | **Context / refuser.** Adoption prose never grounds use in any era (the pre-2001 SFAS 133 boilerplate mass is the era's false-friend shape); in combination it lowers (standard-adoption NEAR instrument term is a priced negative signal), never raises | SPEC §3 era account; the boilerplate FP stage's priced form; the stratum pass's Callaway specimen class |
| **Balance-sheet locations** (`prefilter_evidence` BALANCE_SHEET_LOCATIONS, fair-value hierarchy terms) | location leaves (derivative asset/liability lines, FV table rows) | **Anchor-family evidence in combination**: (location ∧ instrument/class term, same span, at the anchor date) is position evidence — the location form is how positions surface in statements. Location vocabulary alone (policy prose, hierarchy definitions) is context | 1529377 FY2012: the "Derivative liability" balance-sheet line at year-end is the position's statement surface (its class disposition is the R-B7 question, separately held); the battery's fairvalue anchor already prices this family in cascade form |
| **Notional terms** (`prefilter_evidence` NOTIONAL_TERMS) | notional leaves | **Anchor of record.** A notional figure attached to a class instrument is position evidence in combination; NEAR-20 priced for the pre-133 era. Bare notional vocabulary (definitions, policy) is context | Lane 03's pre-133 mining pass (NEAR 20 for notional/fair-value anchors); the cascade's anchor pricing throughout |
| **Contract forms** (`contract.py` — ISDA, master agreement, netting) | — (no recall leaves sought) | **Context, priced CLOSED.** Documentation context, never evidence; the ISDA naming closed 2026-11-29 (zero table-window fires across all four universes). Entered so the family is not re-opened as a gap | The ISDA convergence naming closure, register/CORE.md |
| **Exclusion / hypothetical / regulatory** (`exclusion_regex`, `hypo`, `regul`) | refuser leaves | **The negative side of combinations**: hypothetical and illustrative forms veto present use in combination; the regulatory frame is R-B11's context side (priced in the stance form). These families never ground a state | R-B11 stance pricing (frame vs stance); the register's false-friend classes |
| **Reference / exhibit nouns** (`refer.py`) | — | **Document structure, not vocabulary.** Exhibit references route document resolution (the EX-13 form); no class evidence in either direction. Priced as structure so no lane prices it as a term family | SPEC §6 document-resolution form |

**Unpriced remainder.** `misc_regex` and `table_definitions` carry no
register specimen behind a precision role yet; they enter the queue
unpriced, priced per (term × class × era) when a specimen prices one,
under the standing loose-entry discipline. `verb_core`'s negation
apparatus and `prefilter_tagging`'s not-authorised set are the
absence-side families — their precision role is the INACTIVE side's
combination input (negation ∧ instrument term), priced with lane 11's
non-use passes rather than here, since the register's absence prices
live there.
