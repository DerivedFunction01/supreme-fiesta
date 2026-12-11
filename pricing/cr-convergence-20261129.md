# Lane 14 — convergence look record, 2026-11-29 (first look)

The look's findings live here, not in the lane goal file (pointer-only form, SPEC §8). The standing form and the comparison set of record live in `lanes/14-cr-cascade.md`.

**Inventory checked:** `battery/cr.json` — the acct-cik `defs/cr_regex.py` extract (context-term triple + generated instrument patterns), with `battery/core.json` and `battery/gen.json` read as the set's substrate and context layer. Lane 02's dated inventory artefact had not landed under its own name at look time; the battery extract stood as the version of record, and the look re-runs against the dated artefact when it lands.

**Gaps, inventory → lane** (battery carries, the lane's priced tree lacks):
- `reference obligations` — battery strict pairs reference entity|obligations; the tree prices entities only.
- The full credit-linked noun set — battery: debts / loans / borrowings / bonds / senior notes / notes / debentures; the tree's leaf covers notes only.
- `recovery rates` — battery soft tier; untested as a CR leaf.
- `credit slope / curve / tranche` — battery soft/context forms; untested as CR leaves.

**Gaps, lane → inventory** (the lane's priced vocabulary, absent from every battery module):
- **CMBX** — a priced carrier in pass 2 (Annaly FY2020); no battery module lists it.
- **The participation family** — `risk participation agreements`, `swap participations`, `swap guarantees`; sourced from register specimens, priced in pass 2; no battery module lists any of them.
- The bare `cds` acronym — absent from the battery; the tree prices it weakest of its strict leaves and a pre-133 stripper candidate, consistent with the absence.

**Disposition:** no gap changes a priced form by itself. Each inventory → lane gap enters pass 3 as a candidate priced per (term × class × era), entering loose; each lane → inventory gap stands as a named absence in the inventory. Prices are in `pricing/cr-pass2.md`; this record carries the look, not the prices.
