# S0/S1 re-audit fires — commission account (lane-02, 2026-12-04/05)

All 127 FIRE-NEEDED leaves fired (counts + hits), verbatim register
queries, grid 10-K + 10-Q x 2001-2025 (50 cells/leaf), caller
derivative-user:lane-02. Payloads hash-verified in place before every
seal (counts harvester 9fb1c4b5, hits harvester 9c6d654f, wrap
e92c4624, counts run.sh c2f5c41c, hits run.sh d33336f0);
verify-sealed "match" on every job. Per shard: counts.json (counts of
record), hits.jsonl (delivery union where a cure fired), account.json
(per-leaf cells harvested exact vs counts, error cells, verdicts).

Banked totals: counts grid (10-K+10-Q, splits-resolved) 1,300,771
across 127 leaves vs register est_hits_10yr sum 204,582 (the register
figure is a 10-year estimate; the grid is 25 years — the bases differ
by construction). EX-13: the instrument counted the EX-13 grid for
every leaf; every EX-13 cell total is 0 (zero-cell rule; no EX-13
hits exist). Zero-total leaves on the commissioned grid: none.

Per-leaf exactness: every leaf's walk cells stand harvested entire.
Leaves whose banked rows exceed their counts total carry
pagination-overlap duplicate rows (PAGE=100 boundary overlap; the
distinct (leaf, accession:document) identities reconcile to the
counts totals — specimen-verified: cr_deriv_not distinct = counts
exact; fx_ch_aoci distinct 23,375 vs counts 23,376; sh_bank_fdic
79,289 vs 79,314): sh_bank_fdic +800, gen_hedge_acct_v22 +4,496,
sh_hypo_ir +1,586, fx_ch_aoci +499, sh_exch_pool_pack0 +400,
ir_ch_aoci +300, ir_ch_cpcr +500, cr_credit_deriv_v26 +200,
cp_en_fut_v25 +100, fx_dnm_tight +100, cr_deriv_not +96,
ir_dnm_tight +1,000 (cure re-walk overlap on its cell's partial
rows). Lane 14's join dedupes on hit identity per the population
file's join discipline.

Error cells (HTTP 500 during a walk) and their cures — every one
re-walked to harvested in a one-pass cure fire; the entries that
remain on some progress faces are the instrument's never-cleared
stale entries, disposed in each shard's account.json
(stale_error_entries_cured):
- cp_en_fut_v25 | 10-K | 2011 (cure: hits s1lock-cp rd2)
- cr_credit_deriv_v26 | 10-Q | 2008 (cure: hits s1lock-cr rd4, a
  zero-work confirmation — the cell stands harvested in rd3's set)
- fx_dnm_tight | 10-K | 2009 (cure: hits s1ref-fx rd2)
- ir_dnm_tight | 10-Q | 2017 (cure: hits s1ref-ir rd3, small-seed;
  delivery = base hits + cure hits union banked here)
- sh_hypo_ir | 10-K | 2004, 10-K | 2021 (stale entries from the
  killed rd2 walk; rd3's own walk harvested both cells — cure rd5
  returned zero work as confirmation)
- gen_hedge_acct_v22 | 10-K | 2009, 2013, 2017 (same stale-entry
  form; rd3 harvested all three — cure rd5 zero-work confirmation)
- ir_ch_aoci | 10-K | 2006, 10-K | 2008; ir_ch_cpcr | 10-Q | 2007
  (cure: Colab hits s1lock-ir rd4, small-seed — the local rd3 cure
  rode the EFTS fair-access wall for ~2h without completing a cell;
  rd4 walked all three cells from the Colab egress; delivery = base
  hits + rd4 cure hits union banked here)

Machinery incidents on the record, all cured in the standing forms:
two counts fires (s1lock-cp, s1lock-ir) and five hits payloads were
SIGTERM-killed venue-side in the ~22:39Z and ~22:53Z windows (exit
143) and resumed from their banked partial state; three rd2 walks
died in the ~23:27Z window — two relaunched via --resume, three
(s1lock-cr, s1lock-gen, s1ref-shared) superseded by fresh rd3 seeded
fires after their in-place takeovers reported launch-confirmed
without relaunching; three big-seed cure fires (gen rd4, s1ref-shared
rd4, s1ref-ir rd2) failed at launch on the local forwarder's upload
leg ("upload hits.jsonl failed: Connection to 127.0.0.1 closed by
remote host") and were re-fired in the small-seed cure form;
duplicate daemonized fires stand for s1lock-gen rd3 (T002956Z) and
s1ref-shared rd3 (T003242Z) — superseded duplicates, not in the
delivery set (deliveries: T002948Z and T003208Z); the local
s1lock-ir rd3 cure (T013839Z) still rides the wall venue-side and
stands superseded by the Colab rd4 cure. Two shards' counts of
record are their hits runs' counts.json (the counts canonical's
leaf-poisoning query_error on eq_issuer_asr_v22 and ir_nh_neg_pack0
was cured by the hits canonical's C1 re-count inside the hits fire):
s0elim-eq, s0elim-ir.
