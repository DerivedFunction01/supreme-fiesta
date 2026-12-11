# Finalized tree

The deliverable tree of the derivative-user front-side panel: finalized
modules, proven scanner-clean, in generic form.

Layout:
- llm/, register/, spec/, stores/, families/ — the shared-system packages land at the top level, one package per system.
- check.py — the gate: format, lint, policy scanners, targeted tests.
- tools/scanners/ — the policy scanners the gate runs.
- skills/ — the skills home; one directory per skill.
- tests/ — tests for the modules and the scanners. Fixtures are not
  vendored here; tests consume them through a pinned fixtures checkout
  (see the fixtures branch layout and BRANCHES.md).

Rules of this tree:
- No scratch, run output, captured specimens, real filing bodies, live
  vocabularies or hit stores.
- No infrastructure path references, no identity literals, no denylist
  literals; the denylist is provisioned untracked, never committed.
- Live programme specifics enter only as fixtures on the fixtures
  branch, or via untracked config.
- A commit lands only gate-green, under a neutral builder identity.
