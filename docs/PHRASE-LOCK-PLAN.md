# PHRASE-LOCK-PLAN — high-precision EFTS phrase sets for the activity boolean

Objective (owner, 2026-11-30): with high precision, find the firm-years with **at least activity** — the Campbell boolean (user / not-user at the activity level), not the ACTIVE_YE / INACTIVE / EXITED_YE trio. The instrument is a designed set of EFTS phrase and NEAR leaves, composed with AND, built from real constructions — the old2 template generator's sentences as inspiration, the mined templates from gold bodies as the corpus source — never from token pairs extracted out of a construction.

## The leaf-form grammar

Four forms, in the order they are tried:

1. **Phrase leaf.** A grammatically zero-distance construction is an exact phrase: "the notional value of interest rate swaps", "had interest rate swaps outstanding", "foreign currency cash flow hedge". No NEAR is spent on a contiguous construction.
2. **NEAR leg.** The fallback for the interrupted construction — grammar inserts material between frame and instrument (a list of instruments is the named case; auxiliaries, articles, and objects in closure constructions are the same case). The width prices the measured interruption, not the relationship. Every NEAR operand is derivative-anchored (SPEC §7 anchor rule).
3. **The lock composition (AND + NEAR).** A good contiguous phrase is locked in by a present-usage anchor — the filing's own year in the assertion's date position, or a present-usage word (now, currently, presently, kin). The lock does not live inside the phrase's own query (a quoted phrase cannot be a NEAR operand); it composes at the set level: `phrase-leaf AND (lock-token NEAR(w) phrase-head-token)`, both legs bare-valid EFTS forms, intersected as hit sets. The year leg and the present-usage-word leg are the two lock kinds; the register marks which lock a composed set carries.
4. **The still-active leg.** A second NEAR/phrase statement over the same filing, testing whether a live position assertion stands. It is the composition partner for closure sets (§3), and a standing activity probe in its own right.

## Construction families

Per class, per era, from the two sources (generator templates as inspiration; lane 03's mined templates from gold bodies):

- **Position assertions** — subject + possession verb + instrument, dated or present-locked: "[year], the notional value of [class instrument] …", "the Company had [instrument] outstanding", "currently has [instrument]".
- **Nonuse assertions** — the generator's denial constructions entire, in phrase form: "had no [instrument] outstanding", "does not currently use [instrument]".
- **Closure / termination assertions** — the same machinery on the exit side: subject (we / the Company / a noun) + closure verb (settled, terminated, matured, expired, unwound) composed with the instrument — in specimens the construction is interrupted (auxiliaries, objects, instrument lists intervene), so its form is the NEAR leg with the closure verb anchored to the instrument, locked by the year of the closure.
- **Dedesignation assertions** — the designation family's constructions, feeding the dedesignated flag axis, not a class cascade.

## The EXITED composition

An EXITED reading is a composition, never a single leaf: **closure set (year-locked) AND NOT still-active set**. The closure leg alone finds firms that settled *some* positions; the still-active leg (a present-usage-locked position assertion over the same class) is what separates a full exit from a partial one. Both legs are priced separately against gold before the composition is priced.

## The lock realization probe (first step, lane 02)

The AND + NEAR lock composition is the candidate realization; it is probed before any set is built on it, at the smallest population that can falsify it: on a named set of gold specimens per era, price (a) the phrase leaf unlocked, (b) the phrase leaf ∧ year-NEAR-head leg, (c) the phrase leaf ∧ present-usage-word-NEAR-head leg, (d) per-year enumerated phrase variants where the construction carries the year inside it. The lock that does not cut the mention population at specimen scale is not a lock, and the composition form is re-derived from the probe's numbers. Counts and hit sets in the standing two-condition form.

## Levels: remove and recover (owner, 2026-11-30)

The precision sets do not fire as one battery; they run as **levels** in a remove-and-recover cascade over the firm-year population — the classifier programme's form. Level 1 is the highest-precision compositions. A firm-year that passes a level is **locked in**: decided on the activity boolean for its class, recorded in the register with the level that claimed it, and removed from the population every later level faces. Level 2 works only on the residue and takes off the next slice; levels continue as mining supplies new compositions.

Admission is per level, per era × class, on the activity boolean: the level's **marginal precision is measured on the residue it faces**, not on the whole population — earlier levels remove the easy mass, so a level priced on the full population is priced on firm-years it will never see. No level may introduce false positives beyond its priced rate; a composition that cannot hold precision on the residue does not fire as a level — it demotes to the recall track (below) or is reworked. Levels are ordered by measured marginal precision; the expected order follows binding strength (locked phrase, then document-bound compositions, then AND + NEAR lock compositions, then filing-level AND), and measurement overrules the expectation. A locked-in cell is never re-decided by a later level; the residue after the last level is the decision stage's and the readers' population.

**The recall track is separate.** Some EFTS searches exist only to feed specimen diversity to the decision stage — the gold-variety draws, the stage's scored readings, the blind-read supply. They are recall instruments: firing one locks nothing in, prices nothing as a cascade, and its population is never a level's residue measure. The register marks every set's track (precision level / recall) and the two are never priced as each other.

## Evaluation

The composed sets price against gold per era × class on the **activity boolean only**: precision first (the design's claim is precision), recall stated beside it, J ranking per SPEC §7 where a cell stands at its floor. A set that cannot beat its own unlocked phrase leaf on precision does not compose; a level prices on its residue, per the levels section. The trio's adjudication stays with the decision stage; nothing in this plan relabels a firm-year except a level's lock-in on the activity boolean, recorded as such.

## Seed, then think, then mine (owner, 2026-11-30)

The sets are not authored leaf by leaf; they are **composed**. A single construction rarely carries a whole determination — it carries some attributes and lacks others. The plan's working unit is the construction annotated by the attributes it supplies:

- **activity** — a possession/usage assertion (have / hold / use / entered into), as opposed to a mention;
- **class** — the risk class, by class prefix, risk phrase, hedged item, purpose clause, or named underlying;
- **designation** — designated as / not designated as / unstated (both stated branches are activity: an undesignated derivative is still a derivative in use; the slot feeds the designation axis, never a nonuse reading);
- **polarity** — the negation slot inside the frame ("(no) … outstanding", "did not have any …");
- **lock** — the present-usage anchor (year in date position, or a present-usage word);
- **quantity** — a notional / fair-value / contract-count assertion (nonzero is a hard activity witness; the comparative zero assigns nonuse to the current year).

**Seed.** The known constructions — the generator's templates, the battery's proven phrases, the owner's named forms — are written as a seed inventory, each construction annotated with the attributes it supplies and the slots it lacks. Seed examples of record: the possession frame "have/hold/use … contracts (not) designated as" (activity + designation, class-blind); "notional value of [the/our] [risk class] …" (class + quantity, designation-blind).

**Think.** A determination closes when a composition supplies every attribute it needs, and the composition is set logic over the same filing: activity ∧ class closes the activity boolean for a class; activity ∧ class ∧ designation closes the designation reading; closure ∧ class ∧ ¬still-active closes EXITED. The seed's canonical composition: the class-blind designation frame ∩ the designation-blind notional-of-class frame = a designated user of that class — the pairing works because both halves are *assertions*, not mentions (a stated designation is an accounting assertion; that is why its precision is high). Compositions bind at three strengths, priced separately: same-sentence (NEAR), same-document (AND over document-grained hit sets), same-filing (AND). The think step enumerates, for each seed construction, its missing slots and the seed partners that fill them — the gaps in that table are the mining targets.

**Mine.** Lane 03's miner hunts the gold corpus for constructions supplying the missing slots — more class-suppliers (purpose clauses, hedged items, named underlyings), more designation frames, quantity frames, polarity variants — each candidate annotated in the seed's attribute form before it is counted. Mining targets are named by the think step's gap table, not by frequency.

## Steps and seats

0. **Lock realization probe** — lane 02 (mechanism + counts), specimens named by lane 13 from gold (named: 61 filings, `f02f216`). The grammar's forms 3–4 depend on its outcome.
1. **Seed inventory** — the generator's templates and the proven constructions inventoried as constructions (not terms), mapped to the four families, each annotated by supplied attributes and missing slots; lane 11 holds the generator census (nonuse family delivered, `16df2d3e`), lane 10 the closure family (delivered, `3f61887`), lane 14 the designation family, the class lanes their position families; lane 03's mined templates enter the same inventory as the corpus source.
2. **Think: the gap table** — per seed construction, its missing slots and composing partners, at the coordinator seat from the inventories; the gap table names the mining targets.
3. **Mine** — lane 03, against the gap table; candidates return in the seed's annotated form.
4. **Set authoring per family** — owning lanes author phrase leaves first, NEAR legs only on measured interruption, each leaf and each composition carrying its literal query, its lock slot, and its attribute vector in its record.
5. **Counts + hit sets** — lane 02, standing tranche form, counts first.
6. **Pricing against gold** — lane 13 at intake: unlocked vs locked priced as a pair, per era × class, on the activity boolean, each binding strength priced separately; sets enter the register marked by form (phrase / NEAR / locked, lock kind), attribute vector, and staging class (cascade candidate / context-population) per the standing rules.
