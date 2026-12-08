# Catch-up 1723 — entry window 53

Register faces at this window's close: 59,364 events / 10,217 registered / 10,009 decided / 208 completion stock. (Heads-basis; filing counts entire.) **The register crosses the 10,000 decided target at this window's close** — 10,009 decided filings, 9 past the mark; 2,491 short of 12,500.

## The gold pause is in force from this close

Owner ruling (2026-12-08, direct): "If the gold register is saturating the colab venues, then pause at 10K." The condition was measured true at the coordinator's seat (brisk-newt-39 the sole live Colab session carrying every live line concurrently; pin-busy launch refusals across the morning; the venue saturated in fact). The pause executes in its durable home — the GOLD PAUSE AT 10,000 passage in the cron body of derivative-gold-set-continuous (leg 2 does not fire from the crossing; a run completing a standing manifest finishes that entry and ends) — and at this seat: no new claims issue from the crossing moment, in-flight entries complete and carry in the ordinary window form, and the 12,500 leg stands down until the pause lifts on the owner's word relayed through the coordinator or main.

## Window 53 entries — 35 deposits, all new keys, no divergences

Lane 07's thirty-five actuator pool-commission reads (the 2026-12-08T14:36Z commission), entered on the census form (every file enter_new). Two deposits key by their internal anchored year, not the filename year: 53260_2001 enters as 53260_2002 and 1020676_1998 as 1020676_1999; 912890_2002's deposit keys internally to 912890_2003. One key of the thirty-five carries an UNRESOLVED cell at entry (stock 207 → 208).

Batches: scratch/lane13-window53a.sh + scratch/lane13-window53b.sh — 35 deposited, 0 failed (both runs were cut client-side by the exec timeout and a service restart while completing server-side; the set verified per key in the store and the export before the window closed).
