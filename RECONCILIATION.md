# Reconciliation — lane goals, plans, and calibration basis (coordinator, 2026-11-29)

**Findings first.** All fifteen lane goal files exist and carry the uniform standing-rules form (SPEC §7/§8 + the CORE deposit rule); no lane's commission contradicts the SPEC, and the eight active lanes' work matches their goal files. The drift found is of three kinds, in ascending order of weight: **(1) stale state sections** — lane 13's goal file and the programme GOAL.md still described the register at 511 rows / 102 filings with the pre-2001 era empty, and register/CORE.md's counts-frame paragraph still reads 92 counted filings with no pre-2001 counts; all three are corrected or routed below. **(2) Missing state sections** — active lanes 06, 09, and 11 have landed passes that their goal files do not record (06 and 11 corrected here from their hand-backs of record; 09 and 04 record theirs at their next hand-back, named below). **(3) The calibration basis is thin almost everywhere** — the census in §2 shows only two ACTIVE_YE cells in the whole register at the SPEC §4 floor of 30 per state per era. That is the substantive finding: at current gold volume, most era × class prices are specimen readings, and the lanes' calibration work is re-founded on the hunt-and-verify rule in §3 until the cells fill or the decision pipeline arrives.

## 1. Per-lane verdicts

- **01 coordinator** — goal file minimal but accurate; a programme-state section is added by this reconciliation (staffing, bar, trigger, this record).
- **02 harvest & store** — reconciled. Its progress log is the fullest lane record in the repo and every standing form (shard granularity by venue fragility class, index-comparison capture, hit ≠ usage, crypto caution) is carried in it. One refresh owed by the lane: the "Document-set capture owed" section still lists only ADM/Brinker (both discharged); the live owed set (4 EX-13s, 4 original bodies, 10 period-pinned correctives, 7 audit retrievals) stands in its recent commissions and should be folded into that section.
- **03 fixture mining** — reconciled; state sections current through the pre-2001 pass and the ISDA cross-price. Owes a re-run of the pre-2001 pass when lane 02's chain-head captures land (already its named next step).
- **04 IR cascade** — commission and owner scoping (pass-2 correction, pass-3 anchor re-pricing) current; **no state section records where pass 3 stands** — `pricing/ir_pass3.py` sits untracked in the tree. The lane records its pass-3 state in its goal file at its next hand-back.
- **05 FX cascade** — unstaffed; commission is current and sufficient to staff as-is. Waiting work: no FX tree pricing exists at all, and the bar pass has already named FX misses (7084 FY2002, the R-D4 era-prose class; 1193125 FY2010, cross-span join).
- **06 CP cascade** — reconciled with a state section added here from its hand-backs (enlarged pass landed: frontier A∩R .917/.532 → A+P .808/.677 → U .675/.839, no .90 joint point, CP not closed; VaR and total-return leaves adopted; SFAS-133 transition leaves rejected as keeps; pass 2 = decision-stage form over A+P+R). Its counts dependency is discharged (counts.csv 259 rows, pre-2001 frame 71 filings).
- **07 prose eras** — unstaffed; commission current. Its territory is partially covered meanwhile (lane 03's pre-133 mining, lane 13's era reads); the FAS 133 era's prose frontier (R-D4) has no owning lane until this staffs.
- **08 table eras** — unstaffed; commission current. Offsetting/ASU table shapes are read today only inside lane 13's whole-document reads; no table-era pricing lane exists.
- **09 boilerplate** — staffed and working (its `boil.*` FEATURES entries and `pricing/boil_pass1.py` are in the tree) but **no pass report has landed and its goal file carries no state**. Its first hand-back, with the goal-file state section, is owed; two priced inputs already wait on it (lane 06's SFAS-133 transition NOT-context candidate; the R-D3 boilerplate/potential boundary, the trigger's named verified-error carrier).
- **10 termination** — unstaffed; commission current, and it owns the register's thinnest state: EXITED_YE stands at 14 cells across all eras (see §2). The run gate's trigger-(b) floor question cannot be settled without this lane's set or an EXITED-targeted draw.
- **11 non-use** — reconciled with a state section added here from its hand-backs (pass 1: NU forms priced over 1,014 chain-head rows; pass 2: ZERO priced as a false-friend family, R-B3 v2; blind re-read audit specced and staffed at lane 13, wave 1 landed at 0 false negatives).
- **12 market-risk & credit** — unstaffed; commission current. Item 7A is now measured territory (lane 03: 7% of pre-133 tokens, no signature concentration) but unpriced as a set; CREDITDQ unpriced.
- **13 gold register** — execution form, adjudication summary, and standing sections are current and are the programme's best-kept lane record. **Two stale passages corrected by this reconciliation**: the "Strata priorities" paragraph (511 rows / pre-2001 empty / UNRESOLVED 3 filings) and the Phase-2 paragraph (single consolidated session; an enlarged-panel price described as landed — it has not; the trigger is now CSV-RUN-PLAN §2 (a)–(e) including the §0 accession join). One further stale passage is the lane's own to amend: register/CORE.md's hit-counts state ("92 counted filings against 102 adjudicated; the pre-2001 era has no counted filings at all") — counts.csv stands at 259 rows with 71 pre-2001 filings.
- **14 CR cascade** — reconciled; pass-3 binding inputs recorded in its goal file. A state line for pass 2 is added here (T_full 13/13 gold ACTIVE_YE at P .813; participation general form carries the family; FAS 133-era CR recall unpriced — zero gold positives, homed as a draw debt at lane 13).
- **15 EQ cascade** — unstaffed; commission current. `pricing/eq-pass1.md` exists from the pre-lane pricing, and EQ cells are thin in every era (fas161 ACTIVE 1); the lane staffs onto a priced pass-1 and a named contamination family (equity-comp; issuer instruments under `eq.issuer`).

Staffing state against SPEC §8's band (10–15 active lanes): **8 execution lanes + the coordinator seat = 9 threads**. The six unstaffed lanes are commissions-in-waiting with current goal files; each names work already waiting on it (above). Staffing them is the owner's call on this record; nothing in their goal files blocks it.

Cross-check note: SPEC §8 designs lanes 07/08 as a standing cross-check on the class lanes (era slices reading the same filings; disagreements enter the register). With both unstaffed, that check is currently performed only by lane 13's whole reads and the blind audit. It is a named absence, not a silent one.

## 2. Calibration-basis census (register/knowns.csv, 1,217 rows / 223 filings; counts.csv 259 rows)

ACTIVE_YE / INACTIVE / EXITED_YE per era × class (UNRESOLVED omitted; 40 of its 51 rows are the eight shard-0 document-set filings in fas133):

| era | ir | fx | cp | cr | eq |
|---|---|---|---|---|---|
| pre-2001 | 27/41/2 | **30**/41/0 | **43**/27/2 | 5/66/0 | 10/60/1 |
| FAS 133 | 15/29/1 | 13/28/3 | 7/37/0 | **0**/44/0 | 4/40/0 |
| FAS 161 | 11/25/1 | 10/27/0 | 9/28/0 | 3/34/0 | 1/36/0 |
| offsetting | 14/26/0 | 9/31/0 | 8/32/0 | 2/38/0 | 6/33/1 |
| ASU | 12/26/2 | 9/31/0 | 1/39/0 | 3/37/0 | 9/30/1 |

Against SPEC §4's floor (≥30 adjudicated members per state per era to admit a verdict): **only pre-2001 fx (30) and cp (43) ACTIVE cells stand at floor**. Every other ACTIVE cell is below it — CR in the FAS 133 era is zero, CP in the ASU era and EQ in the FAS 161 era are one each. EXITED_YE totals **14 cells across all eras and classes** (largest single cell: 3). INACTIVE is the only well-populated state (25–66 per cell). Consequences already visible in the lanes' own reports, now stated as the programme's basis: lane 06 names its FAS 133 (4) and ASU (1) CP readings specimen readings; lane 14 quotes no FAS 133 CR recall; the bar pass's EXITED_YE floor question is this census's exit row. **No lane calibrates — thresholds, bars, frontier or exhaustion claims — against a sub-floor cell.** Prices on sub-floor cells are specimen readings and are named as such in every report that carries them.

## 3. Two standing rules from this reconciliation (owner direction, 2026-11-29; carried into SPEC §7)

**Thin-cell rule — hunt and verify until the pipeline arrives.** A lane whose calibration cell is below the floor does not wait for gold to accumulate by chance and does not calibrate against the small set it has. It hunts the cell's specimens out of lane 02's EFTS leaf hit sets (the starved/hard-cell draw form of CSV-RUN-PLAN §6, generalised to every lane's calibration), in the scarcity order already standing (CP and CR positives first, then the tail forms; EXITED_YE cells are hunted as their own stratum). Drawn specimens enter **unseen-unverified** — no label, stage output recorded as prediction only — and are converted to gold only by a blind manual pass under the register's protocol (lane 13's readers, or the owning lane reading whole under CORE.md where SPEC §7's specialist rule applies). This is the bridge form: it holds until the decision-model pipeline (the Phase-2 run) arrives, and the run's verification draws inherit the same form. Lane 13's draw specification carries the hunt cells; the register's era census is re-read at each wave so a cell leaves the hunt list only on its counted population, not on a report's impression.

**Conflict-driven gold expansion.** The gold set grows where the evidence disagrees, not only where the draw schedule points. A conflict from any of three sources is a specimen order, never a local fix-up:
- **CSV** — the panel against a lane's or the register's reading (including the panel's own internal conflicts: the 750 conflicting-flag keys of CSV-RUN-PLAN §0 are a named conflict stratum, drawn from like any other);
- **decision models** — a stage decision against gold (already an audit trigger under CORE.md: the span is re-read and the label stands corrected, stands confirmed, or is recorded ambiguous), a stage decision against the EFTS hit sets (verified in full, never sampled), or keepers disagreeing with each other on the same span;
- **EFTS** — hit sets or counts against a reading they should not be able to produce (a kept tree firing where the register reads INACTIVE, a zero-hit cell a lane's form expects to fire, counts that break a fitted threshold).

Form: the lane that meets the conflict names it (accession, class, both readings, source) and either reads the filing whole under CORE.md itself — where the conflict is inside its own exploration set — or routes it to lane 13, where it touches a register row, another lane's set, or the panel itself. The resolution deposits into the register with the conflict's source named in the row's note, and the outcome is priced back into the raising lane's next pass report (a conflict resolved without changing any price is still reported — it is calibration evidence). Lane 13 holds the conflict queue in its lane record: conflicts raised, reads staffed, resolutions deposited. Gold expansion by conflict is continuous and stands alongside the wave draws; it does not wait for the run, and the run does not substitute for it.

## 4. Corrections made by this reconciliation

- `lanes/13-gold-register.md` — stale strata-priorities paragraph replaced with the §2 census state; Phase-2 paragraph replaced with the current trigger form.
- `lanes/01-coordinator.md` — programme-state section added.
- `lanes/06-cp-cascade.md`, `lanes/11-nonuse.md` — state sections added from hand-backs of record.
- `lanes/14-cr-cascade.md` — pass-2 state line added.
- `SPEC.md` §7 — the two rules of §3 entered as standing bullets.
- Programme `GOAL.md` — current-state section rewritten to the register's counted state (1,217 rows / 223 filings; counts 259; staffing 8 + coordinator; audit wave 1 landed).

Routed, not edited here: register/CORE.md's counts-frame paragraph (lane 13 amends its own contract); lane 02's capture-owed section refresh; lanes 04 and 09 state sections at their next hand-backs.

## 5. What remains the owner's

Two items only, both already his on earlier records: the **acceptance bar** (0.80 stands in force; the 0.70 question is ruled on the enlarged sample's reader-verified band pass, which is in flight at lane 13) and the **budget tier** at the run gate (trigger (e), priced in CSV-RUN-PLAN §5). Everything else in this record is executed or routed.
