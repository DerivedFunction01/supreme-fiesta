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

## Document-set rule for delegating primaries (owner correction, 2026-11-28)

The candidate unit is the filing's document set, and that binds adjudication, not only harvest: when a primary delegates its substance to an EX-13 (annual report to shareholders incorporated by reference), **the look routes to the exhibit** — the state is read from the EX-13, where the disclosure actually lives. A delegating primary is never UNRESOLVED merely because the primary is a stub. UNRESOLVED is correct only when the exhibit itself cannot be obtained or read, and the row's note must then name the exhibit, the attempt made, and where the look is routed (lane 02's capture list) — an UNRESOLVED that does not name its missing document is an incomplete row.
