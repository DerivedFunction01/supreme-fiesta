# Sliding-window counter, ir swaps — pass 1 account

## Findings

1. **The positional profile is the deliverable's primary object**: per era x population (ACTIVE vs INACTIVE ir), the word distribution by offset -20..+20 around each 'swap' anchor occurrence, with each word's dominant offset and concentration share — in mining/sliding-window-ir.json ('profile'). Construction material reads off concentrated offsets; ambient prose smears.
2. **1,572 anchor-compounded candidates** emit in the annotated inventory form (construction, attributes supplied, lock slot with the locked share per construction, geometry contiguous/interrupted, profile basis per token), over populations: asu/ACTIVE_YE 13, asu/INACTIVE 26, fas133/ACTIVE_YE 21, fas133/INACTIVE 33, fas161/ACTIVE_YE 13, fas161/INACTIVE 29, offsetting/ACTIVE_YE 14, offsetting/INACTIVE 27, pre2001/ACTIVE_YE 29, pre2001/INACTIVE 45.
3. **Stream account** (the counter's normalized stream: years/amounts/numbers/dollars per the owner's direction, zero literal): amt0000 975903, num0000 14805, yr0000 236189, literal 0 6550. Dollar coverage: claimed — $-figures in comma/decimal forms, accounting parens, scale-digit forms, and $ + number + scale-word compounds as one span; miss class — word-form amounts ('several million'), unclaimed by design (72 of 80 scale-word contexts at the recognizer's price).

## Basis

Instrument mining/sliding_window.py (profile amendment + stream normalization at be8e853). Anchor: token 'swap' (post-inflection) in gold ir bodies from both fixture stores; window +-20 for the profile and pair gaps, contiguous n-grams 2-6 containing the anchor; emission floor ACTIVE body support >= 3. Run: the amended fire on local-main (gitback lane-03-slide-readback); the pre-amendment run stands superseded. Wall 30.8 s. Output routes to lane 04 (level-1 set authoring) and lane 13's intake; candidates are context/population material under the cascade-leaf rule until priced in a usage construction.
