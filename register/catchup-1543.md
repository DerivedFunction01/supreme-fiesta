# Catch-up 1543 — lane 12 FY2008 draw cluster entered (32 deposits); 1321560 refused, adjudication owed; 1335288 correction

Thirty-two lane 12 FY2008 deposits entered at this seat in
one batch, each DEPOSITED and verified in the export heads
(the depositing seat's own report to this seat failed three
times on the chat layer's lock timeout; entry proceeded
from the files, on a heads-diff that measured the cluster
unentered in this store):

- The two completion re-reads: 1337068_2008 ir ACTIVE_YE
  (Prime-based interest rate floor, $5,000K notional, 7.25%
  strike, Note Q — the completed set's original 10-KSB),
  rest INACTIVE, superseding its amendment shell;
  1335288_2008 cp ACTIVE_YE, rest INACTIVE, coverage whole,
  superseding its certifications-only shell on the
  completed set (original 10-KSB captured at
  store/ex13/1335288-fy2008). CORRECTION to this seat's
  receipt of this morning: the deposit file as entered is
  the completion re-read, not the shell the depositing
  seat's report described — the file was overwritten at
  that seat before entry, in the 1337068 form; the key does
  NOT join the completion stock.
- The reported draws entire: the first five (1335105,
  1338929 — eq ACTIVE_YE on liability-classified issued
  warrants — and 1337298 already standing here), the second
  five (1342916–1349706), and the closed ten (1363598–
  1384365, incl. 1361538 fx ACTIVE_YE / eq EXITED_YE,
  1370816 eq ACTIVE_YE, 1376339 eq EXITED_YE), plus the
  balance of the FY2008 cluster standing in the queue
  (1321560 excepted, below; 1350156–1391135). Batch tally
  across the 32: 5 ACTIVE_YE cells / 2 EXITED_YE cells /
  153 INACTIVE cells.

REFUSED, named: 1321560_2008 — already registered here
(standing heads ir ACTIVE_YE / eq ACTIVE_YE, rest
INACTIVE) and the deposit carries no supersede, so the
entry refused mechanically. The deposit's states diverge
from the standing heads; the divergence is an adjudication
item, not an entry — it stands owed, named here, and the
standing heads govern until it is heard.

Decided filings (heads basis): 7,129. Registered keys:
7,259. Events: 42,739. Completion stock: 130. Supply: 634
staged; remaining undecided still not re-derived at this
seat (open reconciliation, catch-up 1541).

CENSUS, measured by the same heads-diff over lane 12's
whole deposit set: 37 further lane 12 deposits (FY1996–
FY2025 keys) stand unentered in this store, and the
genread files (single-class 'gen' shape) are a separate
instrument class outside the five-class entry form. The
programme-wide unentered-deposit census (all lanes, same
method) stands owed at this seat, with lane 12's 37 as its
first measured tranche; none of the 37 was entered blind in
this batch — each enters on its own verification, the
FY2008 cluster having been this round's commissioned set.
