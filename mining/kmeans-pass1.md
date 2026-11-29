# Lane 03 — KMeans extraction pass 1 (extraction bake-off, instrument 1)

Findings first. On the two at-floor ACTIVE cells, spherical KMeans over
TF-IDF subject windows resolves **one pure ACTIVE family per cell, and
its discriminating vocabulary is already in the battery** — the
extraction confirms the mined leaf set more than it extends it. The
genuinely new yield is on the context side: the subject windows are
dominated by four recurring non-evidence families (equity-compensation
prose, PSLRA safe-harbor boilerplate, incorporation-by-reference text,
utility-industry prose), which recur across every basis independently
and are the stripper/context material the class lanes and lanes 09/11
price next. Three of the five CP-cell clusters are **mixed** — the
largest a 32-unit stock-option-prose cluster splitting 16 INACTIVE /
15 ACTIVE / 1 EXITED — named here as findings about the vocabulary,
not leaves: prose around the word "option" does not separate CP use
from non-use at any width this instrument can see.

## 1. Execution of record

Venue rule held; no local execution. Job
`derivative-mining-kmeans-20261129`, caller `derivative-user:lane-03`.

| fire | venue | result |
|---|---|---|
| `…T130835Z` | local-main (MSI) | failed at upload — MSI transport down (fleet-wide in the same window; unrelated MSI runs failed identically) |
| probe `…T131101Z` | hp-envy | complete — no post-2001 fixture copy exists on hp-envy (only the pre-2001 store) |
| `…T131222Z` | hp-envy | complete, exit 0, 17 s compute — **superseded before reporting** (filter defect below) |
| `…T131625Z` | hp-envy | complete, exit 0 — **run of record**; outputs via readback `…T132002Z`, `mining/kmeans-pass1.json` (129,890 B) |

Form (the commission's): TF-IDF over word n-grams (1–3) of the gold
spans — a span is the filing's derivative-subject text, ±40-token
windows around subject/instrument token positions in the held body —
L2-normalized spherical KMeans, truncated SVD first (vocab 6,000 >
1,200 on every basis; 25–68 dims kept), k scanned on a grid with
n/k ≥ ~8 enforced against the clustered basis, 20 restarts per k, the
ARI-medoid partition kept. Script: `mining/kmeans_extract.py`.

**Defect found and cured before reporting:** the first run's
battery-exclusion filter scraped leaf queries from `build_leaves.py`
by regex; quote-pairing drift under-read the battery (48 strings for
182 queries), so already-battery phrases ("interest rate swaps",
"derivative financial instruments") surfaced as candidates. Cured by
importing the `L` list as data and adding a content-edge hygiene rule
(a candidate phrase carries content at both edges); partitions were
identical across the two runs (same seeds, same data) — only the
candidate lists changed. The first run's outputs were not deposited.

**Coverage.** A bases: 69/71 (fx) and 70/72 (cp) units clustered; the
2 unclustered units in each are the same two ACTIVE_YE filings whose
bodies the pre-2001 store does not hold — CIK 19704 FY2000
(0000019704-00-000005) and CIK 46640 FY1997 (0000950132-98-000557),
part of lane 02's capture debt. B bases: only pre-2001 INACTIVE units
have reachable bodies today (27–64 per class clustered); the 651
post-2001 INACTIVE register rows are counted no-body drops, because
the post-2001 fixture copy sits on local-main behind the down
transport and no copy exists on hp-envy. **The B completion is a
re-fire of this same job (~20 s of compute) the moment a body route
opens** — MSI transport return, or the EQ store staged to hp-envy.
No unit in any basis had a held body with zero subject windows
(no-subject drops: 0 throughout) — every INACTIVE filing's span is
frame/policy language, never silence.

**Stability, stated plainly:** medoid mean-ARI runs 0.22–0.32 across
bases — at these basis sizes the partitions are seed-sensitive and
individual small clusters should not be over-read. The families named
below earn their standing differently: they recur across independent
bases (five INACTIVE bases and two cells, clustered separately),
which is stronger evidence than any single partition's ARI.

## 2. Basis A — pre-2001 fx cell (71 gold rows; k=6, ARI .32)

| cluster | n | states | purity | family | disposition |
|---|---|---|---|---|---|
| C5 | 22 | 21 ACTIVE / 1 INACT | .955 | currency/foreign/swaps position prose | the cell's ACTIVE family; discriminators all already battery or §9 forms — confirmation, no novel leaf |
| C2 | 30 | 24 INACT / 6 ACTIVE | .80 | equity-comp window mass (stock/option/plan/shares) | context family (§4); the 6 ACTIVE members' fx evidence sits outside their comp-dominated windows |
| C3 | 6 | 6 INACT | 1.0 | utility prose + PSLRA tail | context (§4) |
| C4 | 5 | 5 INACT | 1.0 | preferred-stock / ESOP / dividend prose | context (§4) |
| C1 | 4 | 3 INACT / 1 ACTIVE | .75 | incorporation-by-reference text | boilerplate (§4); a span-quality finding — the subject token sits in an incorporated-exhibit reference |
| C0 | 2 | 2 INACT | 1.0 | pension (projected benefit obligation) + certificates | context (§4) |

## 3. Basis A — pre-2001 cp cell (72 gold rows; k=5, ARI .28)

| cluster | n | states | purity | family | disposition |
|---|---|---|---|---|---|
| C1 | 32 | 16 INACT / 15 ACTIVE / 1 EXITED | .50 | **mixed** — equity-comp window mass | finding: option-plan prose cannot separate CP use from non-use; no candidates |
| C0 | 13 | 12 ACTIVE / 1 INACT | .923 | swap-book prose (currency swaps, portfolio, fair values) | ACTIVE family of a multi-class-user cell — its vocabulary is IR/FX swap language, not commodity language; candidates below |
| C3 | 12 | 7 INACT / 4 ACTIVE / 1 EXITED | .583 | **mixed** — currency/forward/facility prose | finding: forward/facility vocabulary straddles the CP state line pre-133; no candidates |
| C4 | 7 | 6 ACTIVE / 1 INACT | .857 | utility generation prose | industry composition of the draw; candidates culled as industry noise |
| C2 | 6 | 4 ACTIVE / 2 INACT | .667 | **mixed** — natural-gas utility prose | finding: gas vocabulary in utility filings straddles CP state; no candidates |

The CP cell's priced lesson is the mirror of pass 1's leaf mining:
pre-133 CP-ACTIVE filings are mostly multi-class users whose subject
prose is swap prose, and the commodity-specific vocabulary (gas,
power, fuel) sits in utility filings on both sides of the state line.
That is why `cp.near_comm_fv` carried the era in the leaf battery and
the class phrases carried the glue — and it is a specimen reading
under the thin-cell rule when cited (the cell is at floor for ACTIVE,
but these cluster readings are descriptive, not calibrations).

## 4. Bases B — the INACTIVE side per class (pre-2001 units clustered)

Per-basis detail is in `mining/kmeans-pass1.json` (k: ir 4 / fx 4 /
cp 3 / cr 7 / eq 7; ARI .22–.32). What the five independent bases
agree on matters more than any one partition:

- **Equity-compensation family — largest cluster in every B basis**
  (16–23 units each) and the A bases' C2/C1 mass. Top forms: stock,
  options, plan, shares, granted. Candidate context phrases in §5.
- **PSLRA safe-harbor family** — a small pure cluster in ir/fx/cr/eq
  (3 units each): projections, beliefs, expectations + the
  litigation-reform phrases. Boilerplate, lane 09's.
- **Incorporation-by-reference family** — exhibit-index text swept
  into spans (filed as exhibit / incorporated herein / by reference),
  present in ir/fx/cr/eq. Boilerplate and a span-construction note
  for every later instrument: windows can capture document-structure
  text when the subject token is an exhibit reference.
- **Utility/energy industry family** — nuclear/electric/generating/
  fuel/power in every basis (5–13 units): the pre-2001 draw's
  industry composition, not derivative vocabulary.
- **Cross-class derivative prose inside INACTIVE bases** — B-eq C0
  (12 units: foreign currency, rate swaps, interest rate swaps,
  forward contracts) and B-cr C5 (17 units: currency, swaps,
  financial instruments): filings INACTIVE *for that class* carrying
  live other-class derivative prose. The absence these bases price
  is class-relative — subject prose presence is not class use,
  which is the frame-vs-instrument point in extraction form.
- **Single-filer cluster** — B-cp C1 is one filer (IREX Corporation,
  4 rows): a filer-identity cluster, named so nobody prices it as a
  family.

## 5. Candidates emitted (post-cull; owners price them)

Cull classes applied to the raw top-term lists, named so the cull is
auditable: function-word fragments surviving the edge filter
("million million", "future operating"), proper/filer names
("irex corporation", "new york", "j e"), date fragments
("balance december", "fourth quarter"), and industry-accounting
terms with no class bearing ("federal income tax", "state income",
"investment tax"). Raw lists stand in the JSON.

**Evidence-form candidates (3):**
- `rate swaps` → lanes 04 (IR) and 06 (CP) — bare form; the battery
  carries only "interest rate swaps". Top term of the pure A-cp
  ACTIVE cluster and of B-eq's cross-class cluster.
- `fair values` → lane 06 — plural phrase form of the fair-value
  anchor, from the same A-cp cluster.
- `exchange rates` → lane 05 (FX) — context/evidence candidate from
  B-eq's cross-class cluster.

**Re-derived confirmation (not a new emission):** `forward contracts`
— already a §9 candidate from the manual pass — is independently the
top novel phrase of the pure A-cp ACTIVE cluster. Two instruments,
same form: the §9 deposit stands strengthened.

**Context-family phrases (22) — context/stripper material, never
evidence:**
- Equity-comp family → lanes 15 (its named contamination family) and
  11: `stock option`, `non-qualified stock option`, `preferred
  stock`, `employee stock ownership`, `income per common`,
  `cash dividends`, `outstanding common shares`.
- PSLRA safe-harbor family → lane 09: `private securities
  litigation`, `litigation reform act`, `securities litigation
  reform`, `private securities`, `consolidated results`,
  `future events`.
- Incorporation-by-reference family → lane 09: `reference to
  exhibit`, `filed as exhibit`, `incorporated herein`,
  `herein by reference`, `fiscal year ended`.
- Pension family → lane 11: `projected benefit obligation`,
  `projected benefit`, `benefit obligation`.
- Utility context → lanes 09/11 to price or drop: `regulatory
  assets`.

## 6. Bake-off table — instrument 1

| method | emitted | surviving | wall | cost / surviving |
|---|---|---|---|---|
| KMeans (spherical, TF-IDF 1–3, SVD) | 25 (3 evidence-form + 22 context) + 1 re-derived confirmation | priced under the shared harness in pass 2 — cluster purity is this pass's price of record (ACTIVE families .92–.96; context families pure-by-construction on INACTIVE bases) | 17 s compute (venue, excl. transport) | pending pass-2 pricing |

## 7. What is owed next

1. **B completion** — re-fire of this job when a post-2001 body route
   opens (MSI transport return or EQ store staged to hp-envy);
   ~20 s of compute, same script, same seeds.
2. **Pass 2 (gold legs)** per `mining/extraction-bakeoff-plan.md` —
   necessity ranking, combination discovery, PMI windows — which
   also runs the shared held-out pricing over this pass's 25 emitted
   candidates.
3. The two no-body ACTIVE filings (CIK 19704 FY2000, CIK 46640
   FY1997) join the A cells when lane 02's captures land; they ride
   the same re-fire as the chain-head re-run of the pre-2001 mining
   pass.
