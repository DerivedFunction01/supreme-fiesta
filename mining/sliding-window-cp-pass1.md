# Sliding-window cross-class pass — cp (lane 03, 2026-12-01)

## Findings

- Run `derivative-mining-slidex2-cp-20261202T015410Z`, local-main,
  exit 0. Window wall 30.4 s. Outputs: `mining/sliding-window-cp.json`,
  `mining/sliding-templates-cp.json`.
- **cp produces candidate structure of IR's shape**: 3,531 anchor
  candidates (pass-1 form, both fixture stores, era × population) —
  reproducing the earlier pass's cp figure exactly (3,531).
- Template leg: **3,198 phrase templates + 159 pair templates** with
  the instrument abstracted. Substitution set of record: the named
  373-name file (`mining/cp-substitution-set.json` — hand-17 ∪ the
  38-name corpus∩register stratum ∪ the acct-cik register's canonical
  names), giving 1,192,854 phrase-template × name generations,
  52,788 pair templates near a single-token name, and 59,307 cascade
  pair generations. Lane 14's generator set re-substitutes
  deterministically when it lands.

## Era × population body support (bodies)

| cell | ACTIVE_YE | INACTIVE |
|---|---|---|
| pre2001 | 44 | 31 |
| fas133 | 8 | 46 |
| fas161 | 9 | 35 |
| offsetting | 8 | 33 |
| asu | 2 | 39 |

The asu ACTIVE_YE cell is 2 bodies — the thinnest cell in the pass;
it reads as thin, not absence. Anchor set (from the battery):
collar, derivative, forwards, futures, swap. Candidate set routed to
lane 06 (cp) and lane 13's intake at these file locations.
