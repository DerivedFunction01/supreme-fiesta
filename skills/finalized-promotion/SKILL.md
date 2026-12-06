# Finalized promotion

Purpose: promote a draft module from the scratch branch to the
finalized branch as a gated act.

Procedure:
1. Rewrite the draft in generic form: no live programme specifics, no
   infrastructure paths, no identity or denylist literals, no scratch
   residue.
2. Branch off finalized; add the module under derivative_user/ in
   its layer (foundation, domain, infra, engine, or apps), its tests
   under tests/ mirroring the layers, and any skill or documentation
   updates.
3. Run the gate (check.py) with the denylist provisioned untracked;
   a red gate stops the promotion.
4. Inspect the promotion commit's author line against the denylist
   before push; commits carry a neutral builder identity.
5. Land the gated tree to finalized, record the landed SHA, and flip
   the scratch draft's manifest line to promoted.

Limits: never copy fixtures into this tree; consumption is through a
pinned fixtures checkout only. Never patch forward a direct commit
that bypassed the gate — revert it and re-promote.
