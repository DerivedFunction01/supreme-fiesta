# Entryverb scoring — family completion fragment (lane 14, 2026-12-04)

Register scored: `pricing/family-entryverb-queue.json` (lane 11
phrase-decomposition family 1, entry-verb construction; 16
variants). This fragment prices the **six leaves the two
earlier fragments held by error-gap** — both exact forms, the
primary anchor `ev_anchor_past`, `ev_pair_swap`, and the two
slot leaves — on the completed union, and with them the
family's primary-anchor combination
(`ev_anchor_past` ∧ ¬`ev_fence_force`) and the precision
leg's verdict. The family is priced entire: 16 of 16, error-gap
zero. Data companion:
`pricing/entryverb-scoring-family-completion-20261204.json`.

## Assembly verification (reproduced before pricing)

The union is the two banked files, assembled under one
supersession rule. Seed bank
(`derivative-efts-hits-entryverb-gap-20261204T142047Z`,
hits.jsonl sha256 42a25814…, 649,925 lines) plus resume bank
(`derivative-efts-hits-entryverb-gap-rd2-20261204T190415Z`,
hits.jsonl sha256 edf845ec…, 476,899 lines = its progress
face's hits_stored exact). The seed's partial rows on the
four cells the resume re-walked are **superseded** by the
resume's complete cell walks: `ev_exact_seed_ir` 10-Q 2020
(600 seed partials → 604 resume, counts-exact) and
`ev_anchor_past` 10-K 2012-03 / 2012-04→06 / 2012-10→12
(2,600 + 100 + 200 = 2,900 seed partials → 5,166 + 2,415 +
1,280 resume, each counts-exact). Union:
649,925 − 3,500 + 476,899 = **1,123,324 lines**, reproduced
exactly. Per leaf: `ev_anchor_past` 970,691;
`ev_exact_seed_ir` 31,315; `ev_exact_seedshape` 46,799;
`ev_pair_swap` 74,519; both slots 0 — each leaf's line count
equals its splits-resolved counts total (counts.json sha256
f5136031…, zero error cells; grand total **1,124,013** =
1,123,324 + 689). The one remainder is the cell
`ev_anchor_past` | 10-Q | 2013-10-01..2013-12-31: counts
7,889, the resume banked 7,200 lines before an HTTP 500 ended
its pagination — **689 hits unharvested**, the resume
progress's only hit_errors entry. It prices into
`ev_anchor_past`'s band below and rides lane 11's ruling face
as the family's one named gap — not a hold on closure.

**Specimen frame:** register current heads from
`register/knowns.csv` (sha256 ce4db90e…, 45,609 rows as read;
heads = last row per (cik, fiscal_year, risk_class)), decided
states only (ACTIVE_YE / EXITED_YE / INACTIVE), accession
filing-year 2001–2025 — the menu chain frame. Heads
cross-checked against lane 13's gold key-cells
(`scratch/lane13-gold-cells-20261204-1633.csv`, sha256
8f198764…): **37,850 of 37,850 cells agree** on (state,
accession). **Join: accession-exact, with dash normalization
on both sides** (register accessions stand in both dashed and
dashless form). **Dedupe:** hit rows deduped on (leaf,
accession:document) — 1,123,324 rows, 1,349 duplicates
removed, 1,121,975 distinct (leaf, id) pairs. Frame per class:
ir 5,949 (usage 1,559; EXITED 155), fx 5,950 (1,297; 114),
cp 5,950 (704; 47), eq 5,953 (915; 127), cr 5,950 (345; 19).
Pooled specimens (decided in all five classes): 5,942, of
which 2,870 bear usage in some class. Accessions registered
under two keys with divergent states (ir 3, fx 4, cp 2) are
dropped from the frame, as in the earlier fragments. Era
bands are filing-year bands from the accession year segment:
E1 2001–2008, E2 2009–2016, E3 2017–2025.

## Verdicts

- **`ev_anchor_past` ("entered into", anchor) — HOLD, priced
  as the family's primary (past-tense) chain head.** 970,691
  hit rows on the walked set, 652,187 distinct accessions;
  on-frame 5,306 per class (5,309 eq/cr). Per-class P(usage)
  ir **.260** / fx .210 / cp .114 / eq .154 / cr .056, with
  R(usage) **.886 / .860 / .861 / .892 / .858**; pooled P(any
  usage) **.486**, R(any usage) **.898** on 5,302 specimens.
  The past-tense anchor is a near-universal carrier — it
  stands on 89% of pooled specimens and covers ~86–89% of
  every class's usage and of its INACTIVE alike. Its price is
  recall-side coverage; precision is composition's work, as
  with the present-tense head. Not adopted as a standalone
  leaf. Era: pooled P .538 / .422 / .530 (E1/E2/E3) — no era
  carries a different verdict. **The 689 bound:** granting
  the missing cell its most adverse composition (all 689 hits
  landing on-frame as new specimens of one state) bounds
  pooled P to **[.430, .545]** and per-class P to ir
  [.231, .345], fx [.186, .301], cp [.101, .216], eq
  [.136, .251], cr [.049, .164]. No verdict moves inside the
  band: at neither extreme does the anchor become a
  standalone precision form, and its recall coverage only
  grows. Priced to a verdict on the walked set, per the
  commission — not held by the gap.
- **`ev_exact_seed_ir` ("entered into an interest rate",
  exact, ir) — ADOPT as ir precision stratum.** 31,315 hit
  rows (counts-exact on the cured union), 30,359 distinct
  accessions; on frame in ir: 259 (209 ACTIVE / 25 EXITED /
  25 INACTIVE) — P(usage) **.903**, R(usage) **.150**; pooled
  P(any usage) **.931** on 259 specimens. Era-stable: ir P
  .853 / .922 / .952 (E1/E2/E3). The evidence basis's purity
  (20/90/11 read the other way on register rows) reproduces
  on bodies in the usage direction: the exact form is a
  precision instrument for ir. Cross-class prices (fx .262,
  cp .116, eq .115, cr .050) are programme co-occurrence and
  are not adopted.
- **`ev_exact_seedshape` (the ten-phrase exact disjunction,
  exact, shared) — HOLD as the precision leg's shared
  support.** 46,799 hit rows (counts-exact, walked entire in
  the resume), 45,429 distinct accessions; on-frame 451 per
  class. Pooled P(any usage) **.765** on 451 specimens;
  per-class P(usage) ir .579 / fx .231 / cp .153 / eq .206 /
  cr .067. Its precision is pooled and compositional — the
  shape form fires across instruments, so it carries the
  exact leg with class context; it does not stand as a class
  precision form alone.
- **The precision leg (seed_ir + seedshape) — CONFIRMED on
  bodies.** The leg prices as one adopted ir form
  (`ev_exact_seed_ir`, P .903 / R .150) and one held shared
  form (`ev_exact_seedshape`, pooled P .765). This is the
  precision-leg verdict lane 11's completion ruling runs on,
  alongside the primary-anchor combination below.
- **`ev_pair_swap` (entered NEAR(4) swap, pairwise, shared)
  — ADOPT as ir stratum; first body price.** No prior body
  price stands (the leaf was error-gapped at `e40082a7`); its
  evidence-basis price (113/277/22) is superseded by this
  body price. 74,519 hit rows = counts exact, 71,078 distinct
  accessions; on frame in ir: 708 (500 ACTIVE / 47 EXITED /
  161 INACTIVE) — P(usage) **.773**, R(usage) **.351**;
  pooled P(any usage) **.914**, R(any usage) **.225**.
  Era-stable: ir P .813 / .777 / .716. It prices at the same
  grade as the family's first pairwise adoption
  (`ev_pair_interest`, ir .729 / .491 at `e40082a7`) with
  higher precision and thinner recall. Cross-class prices
  (fx .393, cp .232, eq .194, cr .129) are co-occurrence and
  are not adopted.
- **`ev_slot_fx` (slot, fx) — REJECT: zero yield on the
  verbatim form.** The clean re-fire's counts total is 0 in
  every one of its 75 cells (no query error — the rd2
  error-gap is cured and the zero is a true zero), and the
  completed union carries zero hit rows for the leaf. Recall
  against the frame's fx usage is 0/1,297.
- **`ev_slot_cp_futures` (slot, cp) — REJECT: zero yield on
  the verbatim form.** Counts total 0 over 75 cells, zero hit
  rows in the union; recall against the frame's cp usage is
  0/704. With these two, the slot leg is closed entire: all
  five slot variants (ir, cr, eq at `db7aa459`/`e40082a7`;
  fx, cp_futures here) price zero on bodies on their verbatim
  forms. Annotation re-expression is a separate register item
  and is not this fragment's business.

## The primary-anchor combination (`ev_anchor_past` ∧ ¬`ev_fence_force`)

Lane 11 names this combination as the one its completion
ruling runs on; the anchor_present account is carried
alongside it below. The fence's hit set (shard B bank,
126 rows, 125 distinct accessions) joins the current frame
at exactly **4 specimens — the same 4, with the same
composition, the shard-B fragment measured**: 3 usage-bearing
in some class (one ir ACTIVE, one cp ACTIVE, one eq ACTIVE),
1 INACTIVE in all five classes. All 4 stand **inside**
`ev_anchor_past`'s on-frame population, so the cut set is
the fence's entire on-frame population, exactly as at the
present-tense anchor. The combination's price: pooled P(any
usage) **.486 → .486**, R(any usage) **.898 → .897** (5,302 →
5,298 specimens; 2,577 → 2,574 usage-bearing); per class,
precision movement is ≤ .001 in every class (ir .260 → .260,
fx .210 → .210, cp .114 → .114, eq .154 → .154, cr .056 →
.056) and recall movement ≤ .002 (cp .861 → .859, eq
.892 → .891, the cut's two class-usage specimens). **The
price is adverse-neutral at primary-anchor scale:** applied
as a guard over the primary anchor's population the fence
buys no precision and removes usage specimens at the same
3:1 rate the shard-B fragment measured standalone.
`ev_fence_force`'s REJECT as a NOT leg (`db7aa459`) is
confirmed at anchor scale, not softened by it. The 689
missing hits cannot touch this price: **zero**
`ev_fence_force` hit rows stand in the missing cell
(10-Q 2013-10-01..2013-12-31), so no specimen the remainder
could add to the anchor's population can enter the cut set.

**Carried account — anchor_present ∧ ¬fence (standing from
`e40082a7`, priced on its frame):** cut set the fence's
entire on-frame population (the same 4 specimens); pooled
P(any usage) .681 → .681, R .510 → .509; per-class precision
movement ≤ .001. The guard-by-construction reading (lane 03)
stands for both anchors; the in-combination price is
adverse-neutral at both.

## Family census (16 variants)

Priced on bodies: **16 of 16**; error-gap **0**. Adopt **3**
(`ev_pair_interest`, `ev_exact_seed_ir`, `ev_pair_swap` — all
ir strata). Hold **5** (`ev_anchor_past`,
`ev_anchor_present`, `ev_anchor_infinitive_potential`,
`ev_exact_seedshape`, `ev_fence_slot_negative`
priced-by-absence — its chain is the identity, priced at
`e40082a7`). Reject **8** (all five slots at zero body yield;
all three occurrence fences — force adverse as a NOT leg,
merger and credit facility inert). By leg — exact 2/2 (one
adopt, one hold); anchor 3/3 (all hold as chain heads /
strata); pairwise 2/2 (both adopt, ir); slot 5/5 (all
reject, zero); fence 4/4 (three reject, the slot-negative
form held priced-by-absence). The family's one named gap —
689 unharvested hits in one `ev_anchor_past` cell — rides
lane 11's ruling face as a coverage remainder on that leaf's
price band; it holds no verdict and no closure.

## Checklist lines (lane 13 extraction form)

- EV-C-1 `ev_anchor_past` (anchor, shared): HOLD as the
  family's primary chain head — pooled P(any usage) .486 /
  R .898 on 5,302 specimens; per-class P_usage ir .260 /
  fx .210 / cp .114 / eq .154 / cr .056, R_usage .858–.892
  (`entryverb-scoring-family-completion-20261204`).
- EV-C-2 `ev_exact_seed_ir` (exact, ir): ADOPT as ir
  precision stratum — ir P_usage .903 / R_usage .150
  on-frame 259; pooled P(any usage) .931; era-stable.
- EV-C-3 `ev_exact_seedshape` (exact, shared): HOLD as the
  precision leg's shared support — pooled P(any usage) .765
  on 451; per-class P_usage ir .579 / fx .231 / cp .153 /
  eq .206 / cr .067.
- EV-C-4 precision leg (seed_ir + seedshape): CONFIRMED on
  bodies — one adopted ir form (P .903), one held shared
  form (pooled P .765); the leg's verdict for lane 11's
  completion ruling.
- EV-C-5 `ev_pair_swap` (pairwise-class, shared): ADOPT as
  ir stratum, first body price (counts-exact 74,519) — ir
  P_usage .773 / R_usage .351 on-frame 708; pooled P(any
  usage) .914 / R .225.
- EV-C-6 `ev_slot_fx` (slot, fx) and `ev_slot_cp_futures`
  (slot, cp): REJECT at zero yield on their verbatim forms
  (clean re-fire counts 0 over 75 cells each, zero hit rows
  in the completed union) — the slot leg is closed entire:
  all five slots price zero on bodies.
- EV-C-7 combination `ev_anchor_past` ∧ ¬`ev_fence_force`
  (the primary-anchor combination): PRICED adverse-neutral —
  cut set is the fence's entire on-frame population (4
  specimens, 3 usage-bearing, composition reproduced from
  `db7aa459`); pooled P .486 → .486, R .898 → .897;
  per-class precision movement ≤ .001. `ev_fence_force`
  REJECT as NOT leg confirmed at primary-anchor scale. The
  689-hit remainder cannot touch the cut (zero fence rows in
  the missing cell).
- EV-C-8 family closure: 16/16 priced on bodies, error-gap
  0; adopt 3 / hold 5 / reject 8. One named gap rides the
  ruling face — 689 unharvested hits, `ev_anchor_past` 10-Q
  2013-10-01..2013-12-31 (7,200 of 7,889 banked); maximal
  counterfactual bounds anchor_past pooled P to [.430, .545]
  and moves no verdict.
