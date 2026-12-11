# CP cascade — pass 6: lane 03's KMeans candidates in combination pricing (lane 06)

Candidates routed from lane 03's KMeans pass 1 (`mining/kmeans-pass1.md`):
**`rate swaps`** and **`fair values`**, emitted from the pure ACTIVE
clusters. Under the combination principle they price here as inputs
to combination pricing; nothing is adopted on a single price. Lane
03's shared held-out pricing over all 25 emitted candidates runs in
its own pass-2 harness — this pass is the CP lane's combination-side
account of the two candidates addressed to it.

Pass of record: `derivative-cp-pass11b-20261129-20261129T143438Z`,
MSI, exit 0, 222/222 bodies (script `pricing/cp_pass11.py`, data
`pricing/cp-pass11-results.json`). Fire history, stated whole: the
first fire (T141907Z) failed at upload (transport reset, before
execution); the second (T142015Z) stuck in `starting` through a
venue drop and stands as this pass's lost fire, watched per the
restart-reconcile form; the reproduction (T143438Z) completed in
normal time and is the pass of record.

Singles, as inputs (negation-filtered, gold): `rate swaps` pooled
P .365 / R .435, pre-2001 P .731 / R .422; `fair values` pooled
P .290 / R .790, pre-2001 P .723 / R .756. Neither single is a CP
verdict; both fire on prose that is not CP's own — `rate swaps` on
interest-rate statements everywhere, `fair values` on generic
valuation prose.

Combinations (filtered, gold):

| combination | pooled P / R | pre-2001 P / R |
|---|---|---|
| U + list (frontier) | .632 / .887 | .833 / .889 |
| U + list + era pair (pass-5 frontier) | .532 / .935 | .843 / .956 |
| U + list + `rate swaps` | .467 / .903 | .788 / .911 |
| U + list + `fair values` | .317 / .919 | .732 / .911 |
| U + list + KMeans pair | .314 / .935 | .737 / .933 |
| era pair + KMeans pair | .321 / .968 | .746 / .978 |

**Verdict: neither candidate earns a combination seat in the CP
tree.** Every priced combination that includes either candidate
loses precision faster than it buys recall, pooled and pre-2001
alike; over the era-pair frontier the pair adds one pre-2001 true
positive for seven false positives. The result is the
combination-side confirmation of lane 03's own finding: the CP
ACTIVE family's surface vocabulary is the IR/FX swap prose of
multi-class users, and commodity vocabulary sits in utility
filings on both sides of the state line — so cluster-pure ACTIVE
vocabulary is not, without more, CP-discriminating vocabulary.
The candidates stand as priced inputs with a negative combination
verdict on this base; if lane 03's held-out pricing over the 25
returns a different reading for these two, the combination price
here is the CP-side figure it has to answer.

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory re-checked, first edition dated 2026-11-29
(unchanged since pass 4). Gaps found: none new.
