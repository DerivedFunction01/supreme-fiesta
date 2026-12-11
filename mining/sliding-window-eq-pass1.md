# Sliding-window cross-class pass — eq (lane 03, 2026-12-01)

## Findings

- Run `derivative-mining-slidex2-eq-20261202T024551Z`, local-main
  re-fire, exit 0. Window wall 31.4 s. Outputs:
  `mining/sliding-window-eq.json`, `mining/sliding-templates-eq.json`.
  (The azure fire T014538Z was reaped wedged at the in-session
  parts-clone step, identically to cr's; both re-fired local.)
- **eq produces candidate structure of IR's shape**: 4,153 anchor
  candidates — reproducing the earlier pass's eq figure exactly
  (4,153). Anchor set: derivative, forward, forwards, option,
  swap, warrant.
- Template leg: **3,607 phrase templates + 160 pair templates**;
  substitution set = the eq battery's 12 instrument forms (all
  multiword; pair-near-single-token 0 by construction), giving
  43,284 phrase-template × name generations and 1,920 cascade pair
  generations.

## Era × population body support (bodies)

| cell | ACTIVE_YE | INACTIVE |
|---|---|---|
| pre2001 | 10 | 65 |
| fas133 | 5 | 49 |
| fas161 | 2 | 42 |
| offsetting | 6 | 34 |
| asu | 8 | 32 |

Modern-era ACTIVE_YE cells are thin (2–8 bodies) against
pre-2001's 10 and the INACTIVE side's 32–65 — thin reads as thin,
not absence. Candidate set routed to lane 15 (eq) and lane 13's
intake at these file locations.
