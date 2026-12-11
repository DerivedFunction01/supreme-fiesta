# Sliding-window cross-class pass — fx (lane 03, 2026-12-01)

## Findings

- Run `derivative-mining-slidex2-fx-20261202T013714Z`, local-main,
  exit 0. Window wall 31.2 s. Outputs: `mining/sliding-window-fx.json`,
  `mining/sliding-templates-fx.json`.
- **fx produces candidate structure of IR's shape**: 8,058 anchor
  candidates (pass-1 form: ±20 positional profile around the class
  anchor set, n-grams 2–6 containing an anchor, normalized stream,
  both fixture stores, era × population). The count reproduces the
  earlier landed pass's fx figure exactly (8,058) on the enlarged
  post-2001 basis.
- Template leg: **6,241 phrase templates** emitted with the instrument
  abstracted to the placeholder; substitution set = the class battery's
  17 instrument forms (all multiword; single-token size 0), giving
  106,097 phrase-template × name generations and 3,400 cascade pair
  generations; pair templates near a single-token name: 0 (no
  single-token instrument form exists in the fx battery — the pair
  leg's near form is empty for fx by construction, not by absence).

## Era × population body support (bodies)

| cell | ACTIVE_YE | INACTIVE |
|---|---|---|
| pre2001 | 30 | 46 |
| fas133 | 16 | 35 |
| fas161 | 12 | 32 |
| offsetting | 9 | 32 |
| asu | 10 | 31 |

Modern-era ACTIVE_YE cells are the thin side (9–16 bodies vs
pre-2001's 30) — thin reads as thin, not absence; the post-2001
fixture's 450 bodies are the enlarged basis over pass 1's panel.

Anchor set (from the battery, `class_anchor_tokens`): derivative,
forward, forwards, hedge, option, swap. Candidate set routed to
lane 05 (fx) and lane 13's intake at these file locations.
