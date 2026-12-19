# Finalized promotion

## Purpose and when to use

- Use to promote a draft module from the scratch branch to the
  finalized branch as a gated act. Direct edits to finalized are not
  promotions; work that never stood as a scratch draft lands by its
  own route, not this one.

## Governing rules

- The promoted form is generic: no live programme specifics, no
  infrastructure paths, no identity or denylist literals, no scratch
  residue.
- The gate runs with the denylist provisioned untracked; a red gate
  stops the promotion.
- The promotion commit's author line is checked against the denylist
  before push; the author line must be an identity the denylist
  clears.
- Fixtures are never copied into this tree; consumption is through a
  pinned fixtures checkout only.

## Procedure

1. Rewrite the draft in generic form under the governing rules above.
2. Branch off finalized; add the module under derivative_user/ in
   its layer (foundation, domain, infra, engine, or apps), its tests
   under tests/ mirroring the layers, and any skill or documentation
   updates.
3. Run the gate (check.py) with the denylist provisioned untracked.
4. Inspect the promotion commit's author line against the denylist
   before push.
5. Land the gated tree to finalized and record the landed SHA.

## Verification

- The gate is green on the promotion tree, the landed SHA is recorded
  and read back from origin, and the author line stood cleared at the
  pre-push check.

## Anti-patterns

- Copying fixtures into the tree instead of consuming the pinned
  checkout.
- Patching forward a direct commit that bypassed the gate — revert
  it and re-promote.
- Landing on a red gate.
