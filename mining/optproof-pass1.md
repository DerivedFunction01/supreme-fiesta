# Mine-path optimization proof — four variants, settled

**Verdict: the optimized path is result-preserving.** On
identical inputs, base vs optimized produce identical output
on every determined section, on both input forms:

| pair | verdict |
|---|---|
| base-raw vs opt-raw | **IDENTICAL** — all 40 sections |
| base-store vs opt-store | **IDENTICAL** — all 40 sections |
| base-raw vs base-store | divergent only in `raw_docs`, `raw_occ`, `raw_panel` |
| opt-raw vs opt-store | divergent only in `raw_docs`, `raw_occ`, `raw_panel` |
| base-raw vs opt-store | divergent only in `raw_docs`, `raw_occ`, `raw_panel` |

The raw-vs-store movement is the store mode's named
exception, not a divergence: in store mode the raw census
sections price over the canonical cleaned text rather than
the raw body (the code's own standing comment), so `raw_*`
sections differ between input forms under BOTH code paths
identically, and no other section moves in any pair.

The proof compares parsed-JSON deep equality per top-level
section (`mining/optproof-verdict.json`, sha256 c7ffbc17…;
the four outputs `mining/optproof-out-*.json`, 474,234 B
each). Run `derivative-mining-optproof2-20261130T083154Z`
on hp-envy, exit 0; variants run with PYTHONHASHSEED=0 over
identical inputs (fixture.sqlite + the pre-2001 manifest +
knowns at the register's then-HEAD).

What was proved. The optimized path is master 9e49210's
shared mine path (vocabulary-filtered token-to-positions
index in one tokenization pass, Aho-Corasick phrase matching,
crossed-viable pruning before materializing) plus the
compressed-store load path (60cc7ef: `--texts-db` reads
`text_zstd` and decompresses in the load path). The base path
is 9e49210^ with the same compressed-store load added by hand
in its five touch points, so the store variants compare like
for like. The raw variants drive the raw fixture store; the
store variants add the processed store of record
(sha256 081e6b04…, lane 09's compressed cut).

Battery note. Both paths consumed the same leaf battery:
build_leaves at ea61cff (319 leaves, all dicts) — the last
all-dict battery and a state of the module in the base tree's
own ancestry. The current battery (433 leaves) could not be
used: its later families append 5-field tuples to LEAVES
(first introduced 794f9a3), which the dict-form loader cannot
read at any era — a defect lane 02 has since cured at source
(52141d5, all-dict, provenance invariant). The cure postdates
this proof's fire; the proof's question (does the optimized
machinery change any output) is independent of the battery's
size, and the pin is a valid historical base.

Fire history, for the record: fire 1 (074650Z) died on the
run.sh manifest-verification bug (`git ls-tree` without
`-r`); fires 2–3 (080155Z, 082926Z) died on the battery
defect above (fire 3 restaged the same broken module from
the era tree — the era tree already carried it); fire 4
(083154Z) is this proof.
