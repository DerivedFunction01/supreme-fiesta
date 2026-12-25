# Per-filing classifier — loop guards

The operational guards for iterative rounds under `classifier/`:
the anti-no-op discipline that keeps a round's claimed progress
verifiable, the escalation that answers a plateau, and the
data-hygiene discipline that keeps prices and audits honest.
The guards sit beside `classifier/SCHEMA.md` and
`classifier/RULES.md` and override neither. Where a guard
duplicates a standing rule, the guard names the rule and the
rule governs; the guard states the failure and the measure, and
points at the rule for the act. A guard's thresholds are
declared in the round's own accounting at fire time; no
threshold stands as a literal here.

Each guard is stated as the failure it prevents, the measure
that detects it, and the act it compels.

## Proof of work

**Isolated parent diff.** A round compared against a working
tree, or against a re-export shim that imports the working tree,
reports the tree's own drift as the round's delta — or reports
no delta because the comparison read the candidate itself. The
measure: the round's accounting names the parent it diffed
against and the isolated form the diff ran in, an archive or a
worktree of the parent, never the live tree. The act: a round
whose diff base is missing or unreadable fails loudly and folds
nothing; the comparison is re-run against the parent before any
price is read.

**Unique round identity.** Two rounds standing under one
`round_id` make the ledger's history ambiguous: a later round's
price can be read as an earlier round's. The measure is
uniqueness of `round_id` over the whole ledger, enforced by the
ledger module (`classifier/rounds_ledger.py`): validation names
a duplicate wherever it stands, and an append whose `round_id`
already stands is refused. The act: a round that cannot take a
fresh `round_id` does not append.

**Payload digest deduplication.** A probe or sweep payload
copied from a prior round presents old evidence as the round's
own work. The measure: the round computes digests of its
payloads and compares them against the payloads of every prior
round in the ledger's history, not only the preceding round;
the digests compared stand in the round's accounting. The act:
a payload whose digest matches a prior round's is not evidence
for this round; the round re-derives it, or records the reuse
as reuse.

**Live parity.** The apparatus's summaries drift from the
records they summarize, and rounds price against the summary.
The measure: the census reconciles against the live form
records — the check entry's forms-census-parity check — and the
ledger reconciles, a round's decisions equalling its frame's
filings × classes with gen records counted beside, never
inside (`classifier/SCHEMA.md` §11). The act: a parity failure
is cured at its origin before the round's prices are read.

**Handoff integrity.** An artifact handed across seats — a
bundle, an archive, an export — is read as evidence for a base
it does not stand on. The measure: the artifact carries its
base identity and verifies against that base before anything is
read from it. The act: an artifact that does not verify against
its stated base is not evidence; the handoff is re-made.

## Plateau and starvation escalation

**Saturated repetition.** Consecutive rounds repeat a saturated
micro-move — the same family tightened, the same slice
re-probed — while the named measures do not move, and rounds
accumulate without the face moving. The measure is the ledger's
own history, read across consecutive rounds: probe hit rates
that stay at the floor, control recall that stays flat, a class
that adds no surviving form, added true positives that land on
one split only. The bounds that name saturation are the round's
declared bounds, read from its accounting. The act: on
saturation the next round is a structural pivot — a new form
family, a section or table scope, an era-coverage move, or a
lexicon audit — not another turn of the saturated move.

**Coverage balance.** Rounds over-anchor on one era branch or
one class's example set, and the unworked branches and families
stand invisible behind the worked one's prices. The measure:
form coverage and prices read per era branch and per class,
from the ledger and the census, across all five branches and
each class's instrument families, unanchored phrasing included.
The act: a round whose frame leaves a branch or a family
unexamined names that absence in its accounting; a coverage gap
is a probe space, priced by probe before any full run under
`classifier/RULES.md` rule 21.

## Edit and evaluation discipline

**Composed pricing only.** A candidate priced solo reports a
gain the composed set does not carry: overlap with standing
forms masks or inflates it. The act is the standing rules': a
candidate's price is its price inside the full composed form
set under campaign counting (`classifier/RULES.md` rules 19 and
22); a solo price is not evidence and folds nothing.

**Boilerplate and local carve-outs stay separate families.** A
broad boilerplate negative converted wholesale into narrow
local windows spikes false positives, and the spike is misread
as the windows' own price. The measure: the error census keeps
boilerplate and context prose apart from local span-scoped
carve-outs — the false-positive buckets of
`classifier/SCHEMA.md` §11 — so each family's price reads on
its own. The act: a conversion between the families is priced
as its own change, in combination, never folded as a by-product
of a tightening. Negation itself is span-scoped or it does not
ship (`classifier/RULES.md` rule 9).

**Reverted candidates are not re-tested.** A later round
re-tests a change already recorded reverted or
priced-not-adopted, on unchanged inputs, and spends the round
re-deriving a settled price. The measure: the ledger's
`fold_ins` record (`classifier/SCHEMA.md` §11) is read before a
candidate is framed; identity of the change and of its inputs
is the comparison. The act: an identical candidate on unchanged
inputs stands on its recorded price; it is re-framed only when
an input it depends on has changed, and the change is named.

**Headroom before pruning.** Net pruning on a class still short
of the bar trades unenumerated recall for precision, and the
loss surfaces rounds later. The act is the adoption gate's
(`classifier/RULES.md` rule 19): a loss neither enumerated nor
priced does not fold, on any class, whatever its recall.

## Audit and data hygiene

**String labels compared as strings.** A decided state tested by
numeric truthiness or numeric membership passes silently: a
string label is never a number, so the test cannot fail and the
error it guarded stands unheld. The measure: pricing and audit
code compares state labels as the strings of
`classifier/SCHEMA.md` §6, explicitly. The act: a script found
testing labels numerically is defective; its prices do not
stand and are recomputed.

**Hydration before gap attribution.** A false negative is
attributed to a vocabulary or form gap when the filing's body
never entered its index — empty or unhydrated text — and the
lexicon grows to chase an ingestion defect. The measure: before
a miss enters the false-negative buckets of
`classifier/SCHEMA.md` §11, the round verifies the filing's body
stood in its index, by the index record's token count and
postings (`classifier/SCHEMA.md` §2); ingestion and parser
defects are censused as their own family, apart from the miss
families. The act: a miss whose body was absent is an ingestion
defect, cured at ingestion; it is never priced as a vocabulary
gap.

**Metrics recomputed from counts; verdicts are exit codes.** A
price carried from a summary headline, or a rate computed from
other rates, drifts from the counts it claims; a check reported
passed on its headline while its exit stood red. The measure:
precision and recall recompute from integer TP/FP/FN counts —
the ledger module's form in `classifier/rounds_ledger.py` — and
a check's verdict is its exit code and its returned problems,
read directly. The act: a number that cannot be recomputed from
its counts does not stand; a headline is never a verdict.

**Portable configuration.** A local path, a credential, or a
placeholder contact string hardcoded in the apparatus breaks on
any other seat and can leak a placeholder to a live service.
The act: configuration resolves from CLI flags or environment
variables in the module that consumes it — the User-Agent
resolution in `classifier/build_run.py`, the cache resolution
in `register/gold_catalog.py`. A placeholder standing in the
apparatus is a defect, cured by replacing it with its
resolution.

**Lean handoffs.** A regenerable store, or an externally hosted
dataset, cached inside a bundle or an archive makes the handoff
carry weight its base cannot verify, and rots against its
source. The measure: a handoff artifact carries code and
records; anything regenerable is named by its regeneration
source instead. The act: regenerable content found in a handoff
is removed and replaced by its source pointer.

## Structural anti-regression guards

**Bound vs. inert form ratio and promotion accounting.** A large
standing form count can mask a small active surface when most
records compile unbound. The measure: every round reports the
bound vs. inert compiled form counts and ratio alongside
`loose -> adopted` and priced form counts, computed directly from
the compiled form set (`classifier/formset.py`) via
`classifier/check.py`'s `form-feature-usage` diagnostic. The act:
inert forms are never counted as active coverage; promotions and
pricing state move visibly with every round's accounting.

**Literal-negation-only diffs.** A round that adds only literal
negation strings (`0` recall phrases and `0` newly bound forms)
trims surface false positives without expanding recall or binding
the inert inventory. The measure: every candidate diff reports
new recall phrases, newly bound forms, and literal negations
separately. The act: flag literal-negation-only diffs in the
round's accounting and pivot toward recall/binding leverage
rather than serial negation trimming.

**Dead or silent no-op features.** Declared schema features that
compile without runtime effect give the appearance of expressiveness
while changing zero decisions. The measure: `classifier/check.py`'s
non-breaking `form-feature-usage` diagnostic reports live counts
of `fy_window` set with `legs: []`, active uses of `sections`,
`scope: "section"`, `slots`, `dictionary`, and `DEDESIGNATED`,
live counts for `near_chain`, `between`, `boilerplate`, and
`temporal` (`classifier/SCHEMA.md` §§14–15), and whether
`classifier/sections.py`'s `section_spans` preserves
`table`/`prose` block kind labels. The act: any silent no-op or
unused-primitive count is surfaced as a warning in the check output
and tracked as a structural cure rather than assumed active.

**Unverified legacy candidate seeds.** Legacy rule sets such as
`acct-CIK` are old and flawed (true in some places, wrong in
others), whereas `generator2` templates and rules are backed by
fixtures and eras (`classifier/SCHEMA.md` §15.4). The measure:
form provenance names whether a pattern originated from a
fixture-and-era-backed source or an unverified legacy seed. The act:
any pattern mined from `acct-CIK` enters strictly as an unverified
candidate seed and must be priced and tested against the
fixture-and-era-backed gold set before adoption — never treated as
authoritative ground truth.

**Per-class control agreement alongside locked subsets.** Aggregate
control pass rates hide a single class regressing inside the
blind-control pool. The measure: every round reports per-class
control agreement rates alongside the locked control subset
denominators and per-class certifying-direction disagreements
(`classifier/SCHEMA.md` §9). The act: a round reports per-class
agreement and certifying disagreements together with its locked
subset counts — never an aggregate-only control headline.

**Non-vacuous diagnostic gates.** A check that runs without
inspecting its standing input can report green while coverage is
empty. The measure: structural diagnostics emit the live counts
they inspected on every run. The act: verify counts are non-zero
or explicitly flagged as warnings whenever a surface stands empty.

## Async probes

**Heartbeat freshness is read from the run record.** A probe's
liveness kept in a second heartbeat the classifier maintains
beside the backend's run record gives the loop two faces for one
fact, and they drift: the probe reads alive on the stale face
while its run has settled, or dead while it advances. The
measure: freshness is the run record's own evidence stamps —
its heartbeat and progress face, read through the runner's poll
(`classifier/SCHEMA.md` §12) — and no other artifact is consulted
for the fact. The act: a liveness claim sourced anywhere else
does not stand; the poll is re-read.

**An unevidenced probe reads UNKNOWN.** A probe with neither
fresh evidence nor a terminal record carried as in flight holds
the loop's accounting open on a run that may never settle, and
its results are awaited as if they were coming. The measure:
the poll's state — no fresh evidence stamp and no terminal
record is UNKNOWN by the contract's form (§12). The act: an
UNKNOWN probe is decided on the backend's liveness window, by
its machinery's verdict; it is never carried as in flight past
that window, and its run home is read for a terminal record
before any re-fire is framed.

**A stale result is refused at the fold.** A probe's prices,
honestly computed against the form set and tip it fired on,
fold into a round declaring a newer set, and the round's numbers
silently mix two sets. The measure: the stale check at the fold
(`classifier/SCHEMA.md` §12) — the result manifest's snapshot
against the standing compiled version, the active tip, and the
round's declared frame. The act: a mismatch refuses the fold by
name and the refusal is recorded in the round's dispositions
(§11); the result stands as evidence, is never folded on its
prices alone, and never overwrites the newer set's numbers.

**Transactional live state, diffable canonical ledger.** Concurrent
parallel workers appending directly to a shared JSONL file cause
torn writes, lock contention, and quadratic scans; committing a
binary SQLite database breaks git diffs and bloats bundles. The
measure: runtime job, proposal, heartbeat, and batch-leaf state
lives in untracked SQLite WAL storage behind a single wrapper
(`classifier/SCHEMA.md` §13), while committed round records remain
canonical JSONL in `classifier/rounds/ledger.jsonl`. The act:
workers write only through the wrapper or isolated per-proposal
staging directories; binary `.db` files are never tracked.
