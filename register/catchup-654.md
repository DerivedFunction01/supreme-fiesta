# Catch-up 654 — Main's COLLECT discharged: the whole unentered stock since catch-up 650 entered (92 deposits)

Decided filings: 4,600 → 4,682. Events: 28,789 → 29,249.

Main's 22:34 actuator COLLECT named 52 unentered
deposits since catch-up 650 (cb2a7760) at its measure
(4,567 decided). The stock kept growing as the lanes
deposited through the evening — catch-ups 651–653
entered 52 keys of it — and this pass swept the
remainder entire: every deposit file committed after
cb2a7760 (lanes 07/08/12/14) whose key carried no
register rows, plus the three uncommitted lane-14
deposits standing in the tree. 92 deposits entered by
the incremental machinery only, no failures: lane 07
×38, lane 12 ×16, lane 14 ×28, lane 08 ×10 (the
Round-2 EXITED tranche entire, including 70858_2003
and 709283_2013 on their released claims and new
document sets). Tallies: 130 ACTIVE_YE / 12 EXITED_YE
/ 271 INACTIVE / 47 UNRESOLVED; 82 keys decided whole,
10 to the completion stock.

The 22:19 pass's caution is discharged on the
evidence: the nine lane-14 keys it timed out on
(78128_2002, 78749_2001, 789933_2001, 797917_2002,
800181_2002, 814585_2005, 83246_2007, 856200_2005,
86104_2003) stood at zero entries and zero heads
before this pass — the timed-out entry had no external
effect — and each entered exactly once here. No key
in this pass double-entered: every key was verified
row-free against the store before its deposit ran.
