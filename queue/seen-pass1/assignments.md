# Reader assignments — round 1 (issued 2026-11-29, lane 13)

**Protocol (all rounds).** Blind reads under the register's protocol:
the packet is the document of record (body + accession + FY + CIK —
no stage output, no panel reading, no stratum information travels
with it). Read the filing whole; deposit per filing × class in the
register's audit form (state, evidence with locator, `read.coverage`)
**through lane 13**, which enters the rows. A read that disagrees
with a stage label or a conflict reading is a finding, not an error —
name it in the deposit. Keepers per read are accounted per stratum
and reported with each round.

## Round 1a — residue packets (55 filings, staged)

`packets/` in this directory. Order inside the round follows the
scarcity order — filings carrying cr or cp residue cells first
(cr residue: 1 cell; cp: 17), then ir/fx/eq. Distribution across the
standing reader lanes (04 / 06 / 09 / 11 / 14, with 05 / 10 / 15 on
the same standing work): take packets in listed order from
`residue.jsonl`'s filing set, first-come by lane, one filing per
reader at a time; a lane that finishes takes the next unassigned
filing and says so in its deposit note. **Claim at claim time, not
deposit time**: a lane names its claimed filing to lane 13 when it
takes the packet, before reading — two lanes read 1004434_2003 in
round 1a's first hour because claims were only visible at deposit;
the duplicate converted to a verification read, but the claim line
is the cheap cure. **A claim verifies against HEAD**: pull first,
and the claim's grep runs against the register tip, not the lane's
local checkout — a claim made on a stale tree is a queue-integrity
defect of the same class as no claim (coordinator ruling,
2026-11-29, on lane 14's stale-checkout crossings). **The check is
two-source, both directions (coordinator disposition, 2026-11-29)**:
claims verify against the register **and** the deposits dir at
HEAD, and the open head is named from the register and the deposits
dir together — a register-only head lists already-deposited filings
as open, and a register-only claim check misses deposits standing
unentered; the one-source check, at either seat, was the defect.
`reg.py open-head` carries the two-source form (OPEN / CLAIMED /
DEPOSITED, awaiting entry). **The claim
mechanism is now the register CLI** (`register/reg.py`, landed
2026-11-29): `reg.py check CIK FY` reads the one store at its
canonical path, and `reg.py claim CIK FY --lane N` takes the claim
atomically — first claim wins in the store, and a lane's local
checkout is no longer in the claim path at all. Deposits still land
as files; lane 13 enters them through the same CLI. **Canonical-path
form (binding on every seat)**: lanes work from lagging clones of
the repo, so the CLI is invoked at its canonical path with the
store named explicitly —
`REG_DB=/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb python3 /home/hatch/workspace/derivative-user-lifecycle/register/reg.py check CIK FY`
— a clone-local `reg.py` or a clone-local store is not the register,
and a check run against one answers from the wrong state. Lane 06 takes cp-residue
filings first (its conflict pass prices from them); lane 14 takes
the cr-residue filing; lane 11 takes filings whose residue touches
its EXITED/non-use forms where any stand.

## Status — rounds 1a and 1b CLOSED (2026-11-29)

All 55 filings read and entered (83/83 residue cells resolved;
register at 1,609 rows at the close). Round 1b closed as accounting
in the same movement (`conflict-resolutions.jsonl`: 53 of 54 entries
already carried their gold cp row; the Heinz entry re-pointed to
(46640,1997,cp)).

## Round 1c — residue packets, extension (84 filings, staged)

`packets/` in this directory (rebuilt at the extension: the round-1a
packets are withdrawn, their reads standing as gold). The completed
shards 1–3 pass leaves **134 open residue cells over 84 filings**
(fx 36, cp 34, ir 33, eq 31; the pass's one cr residue cell was in
round 1a's set and is resolved). Same protocol, same claim form
(store check + atomic claim at the canonical path, claim at claim
time). Order inside the round follows the scarcity order — cp-residue
filings first (lane 06's standing take), then eq, ir, fx; lane 14
takes from the same stock under the claim form. Per-stratum
accounting is owed with the round as with round 1a.

## Round 1b — CP conflict packets (29 filings, staged)

`conflict-packets/` + `conflicts.jsonl`. Read whole, cp class in
focus but all five classes deposit (a conflict read is a whole read).
The deposit names the conflict entry it resolves; the resolution
stands as the register row's superseding entry where it moves gold.

## Round 2 — unseen ledgers (named now, bodies via lane 02)

- The unseen ledger (`scratch/stream/enlarged/unseen-ledger.csv` at
  lane 13; 166 specimens, all UNSEEN — lane 09's boil draw and the
  EFTS-side draws): bodies are not in the stream's collected dirs;
  lane 02 supplies them from its store/capture pipeline, packets
  stage at lane 13 on landing, reads follow in draw order with the
  pairing rule's strata intact (feature-selected specimens read
  alongside their feature-negative and unselected pairs).
- Lane 11's EXITED draw (`pricing/nonuse-exited-draw.csv`, 300
  specimens): same body route; the draw's four hunt forms ride as
  composed. Its return settles the trigger-(b) EXITED floor
  question, so this round's deposits report EXITED keepers per read
  separately from the first round on.

## Accounting owed with each round

Per stratum: reads completed, keepers (non-INACTIVE cells) per read,
stage-label agreement on residue reads, conflict resolutions by
kind. Lane 13 consolidates and reports to the coordinator; the
loop's rate is these numbers, not a narrative.
