# Catch-up 285 — 1044167 supersession cured; count corrected

1 re-entry, 5 events; register at 17,619 events.
Decided filings 2,613 — now verified by a full
heads recomputation from knowns.csv (file order,
last event per key), not by catch-up arithmetic.
The actuator's 12:34 pass reported a +1
discrepancy (its recomputation 2,612 against
this seat's 2,613); the recomputation was right.
Mechanism: catch-up 282's completion entry
landed IN PLACE on the key's first event set
(the round-1a read's slots), leaving the wave-20
UNRESOLVED set (later in both orders) governing
the heads — a DEPOSITED line and a rising export
total did not prove the supersession governs.
The re-entry appended the completion after the
UNRESOLVED set; heads now read INACTIVE entire
in the store (entry-id order) and in the CSV
(file order). Catch-ups 281-284's decided counts
overstated by one from this cause; the corrected
chain is 2,595 (280) -> 2,603 (281) -> 2,603
(282, content entered, head not governing) ->
2,611 (283) -> 2,612 (284) -> 2,613 (285).
Standing lesson, entered into intake practice:
after entering a superseding completion over an
UNRESOLVED shell that itself superseded an
earlier decided read, verify the heads in both
orders before counting the key decided.
A census of all 95 keys carrying more than ten
events found no second instance: the only other
UNRESOLVED heads in that set are deliberate
correction reversions standing as named gaps
(1485003 2024, 1581908 2017, 773141 2019).
