# CP cascade — pass 4: convergence reconciliation (lane 06)

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory checked, first edition dated **2026-11-29**
(`harvest/acct-cik-inventory-2026-11-29.md`). Gaps found: two —
**cattle** and **coffee**, carried by both acct-cik's cp_regex
vocabulary and the programme's commodity-specific list
(cp.com_*, 16 leaves), were absent from this lane's priced
specific set. No other CP list or vocabulary gap against the
inventory: the programme list's remaining members stand in both
(acct-cik's as pattern components, the programme's as counted
leaves), gasoline and heating oil are programme-only as the
inventory itself records, and this lane's priced set additionally
carries lane-side specifics the inventory does not list (diesel,
butane, ethane, ethanol, kerosene, petroleum, distillates, lng,
lpg, steel, rubber) — extensions priced in pass 2, not gaps.

Cure and its price: cattle and coffee are added to the specific
set (agriculture group) and the full pass-2 pricing re-run —
venue run `derivative-cp-pass9-20261129-20261129T140657Z`, MSI,
exit 0, 222/222 bodies; script `pricing/cp_pass9.py`, data
`pricing/cp-pass9-results.json`. **The price delta on the
register base is zero**: every specific form (any-specific,
energy, metals, ags NEAR8; the list form; U and U+list) is
numerically identical to pass 2 — neither term fires at an
instrument in any of the 222 register bodies. The reconciliation
is therefore closed at the list level with a null register
price, and the two terms earn their place where the inventory
says they live: as hunt-draw row sources over the EFTS hit
store, where cattle/coffee filers appear outside the register's
present base. The extraction seed sets (`cp_extract*.py`) are
updated to match.
