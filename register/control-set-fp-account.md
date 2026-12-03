# Control set — per-era false-positive account (lane 13)

Deposit: run derivative-stream-controls-20261203T051813Z
(local-main, exit 0), staging pair banked at
pipeline/venue/results/derivative-stream-controls-20261203T051813Z/
(stream-out-w0.jsonl 75 records sha256 prefix
dfd610dacdd7; stream-out-w1.jsonl 75 records,
11565beef163), produced in the form named at
catch-up 666's commission (derivative-stream-*
family, staging pair, spans unfiltered, no waiver).
Population: the 150 controls of
register/control-set-of-record.csv (005c9766),
30 per era, all verified zero-hit filings — every
span fired over them is span supply over a
non-user filing, the stage leg's false-positive
floor. All 150 accessions join to the set; zero
error records.

Findings:

- No zero-span control occurred: all 150 filings
  carry spans (no filing_only records in the pair).
  Total span supply 11,345 spans.
- Span supply per filing falls steeply by era:
  pre2001 4,299 spans (143.3 / filing), fas133
  2,798 (93.3), fas161 1,551 (51.7), offsetting
  1,296 (43.2), asu 1,401 (46.7).
- Anchored spans (≥1 anchor term co-present —
  designated / notional / fair value / outstanding
  / counterpart): 1,751 of 11,345 (15.4%) —
  pre2001 931, fas133 514, fas161 201, offsetting
  60, asu 45.
- The hardest false-positive mass — spans carrying
  both an anchor and a deriv/hedg signal — is 142
  spans, concentrated in fas133 (80) and pre2001
  (46), thin in fas161 (13) and offsetting (3),
  and zero in asu. Any stage-leg rule that fires
  on anchor+signal co-presence alone prices these
  142 as its measured FP floor on this population.
- Zero-signal spans (the extractor's own no-signal
  mark) rise by era — pre2001 230, fas133 303,
  fas161 410, offsetting 442, asu 429 — the modern
  eras' supply is larger in marked-noise share even
  as its raw volume falls.

Account rendered on the deposit as banked; the
underlying pair stands at the results path above
for any re-cut.
