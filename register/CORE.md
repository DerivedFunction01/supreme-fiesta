# Knowns register — core contract

Every known carries the complete core; a row with an incomplete core is rejected at write time (DISAMBIGUATION-PLAN.md, register schema).

Core fields (all mandatory):
- cik, fiscal_year, risk_class (one row per class; a source look completes one row per class for the filing)
- state (ACTIVE_YE / INACTIVE / EXITED_YE / UNRESOLVED+reason) and dedesignated flag
- accession, document, location_in_filing (section/note + textual locator)
- panel_reading (user/fx/ir/cp flags or blank), tree_reading (tier + pass that decided, or "not run")
- resolving_lane, resolver, resolution_date
- supersedes (register id of the entry this replaces, or null)

Feature payload: namespaced keys (lane.*), tri-state (found / found-absent / not-assessed-by-absence), registered in register/FEATURES.md before use.
