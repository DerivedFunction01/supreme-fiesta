# Spec — rendered from data

This prose is rendered from states.yaml and eras.yaml by
derivative_user/domain/spec/render.py. Do not edit by hand; change the data.

## States

- pending — Pending: Named in scope, not yet queued for work.
- claimed — Claimed: Drawn into a work packet by a claim.
- open — Open: Under active work or review.
- decided — Decided: A decision is recorded; completion not yet authorized.
- done — Done (terminal): Complete under an authorization; the cell is closed.

## Flags

- dedesignated — Dedesignated: Retired from active scope by ruling; records remain readable, no new work is drawn against the cell.

## Eras

- early — Early era: year < boundary_year (parameter: boundary_year)
- late — Late era: year >= boundary_year (parameter: boundary_year)
