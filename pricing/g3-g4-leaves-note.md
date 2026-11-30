# G3 / G4 leaf sets — spec note (lane 09)

Leaf files: `pricing/g3-adoption-leaves-lane09.json` (66 leaves, source
`lane09-g3-adoption`) and `pricing/g4-contract-leaves-lane09.json` (109
leaves, source `lane09-g4-contract`), formed by
`pricing/form_g3_g4_leaves.py` from the acct-cik defs source modules.
Battery schema {id, class, kind, query, source, role}; class `gen` and
role `context` throughout — both families are gold-variety draw
populations, not evidence: counts at lane 02, hit sets to lane 13's
intake, stage scoring against gold where a family grounds or kills a
state, draws issuing from lane 13 in scarcity order.

**Sources.** Verbatim extraction of record: `harvest/g3-g4-term-sets.md`
(lane 02, 2cd38e8) — both seats cite that artifact. G3: `acct_std.py` second half — ADOPTION_VERBS_FUTURE (14
patterns), ADOPTION_VERBS_GENERAL (multiword forms),
ADOPTION_PERMISSION_PHRASES (8), EFFECTIVE_DATE_PHRASES (non-year-bearing
forms), and the composed IMPACT_PHRASES / IMPACT_RESULT_PHRASES over
ASSESSMENT_VERBS × EFFECT_NOUNS. G4: `contract.py` —
CONTRACTUAL_KEYWORDS_STRICT (33), CONTRACTUAL_KEYWORDS_SINGLE (8),
CONTRACTUAL_KEYWORDS_PHRASE (35). The *_FRAGMENT and EXCLUDE_REGEX_*
names in both modules are compiled derivatives of these lists, not
separate sets.

**Translation liberties, named.** (1) Regex inflection alternations
expand to the literal head forms leafed; unleafed inflections undercount
by construction and price as such in the yield. (2) G3's composed impact
phrases ride their literal idiom cores — the assessment heads leafed are
assess/evaluate, and the result phrases' up-to-three-intervening-words
forms (e.g. "effect on the financial statements") ride the cores' mass
rather than their own leaves. (3) **G4's headline widening: the STRICT
list's signal is capitalization (its regex is case-sensitive) and EFTS
carries no case** — the role terms therefore fire on ordinary lowercase
prose and over-collect against the regex by construction; the counts
price the widened form and the stage scoring carries the separation, as
with the litigation set's ungated party terms. (4) Punctuation per the
standing findings: apostrophes break phrase matches ("officers
certificate" is leafed in its token form and undercounts), hyphen and
slash are token separators ("anti takeover", "by laws" leafed in token
form).

**Excluded as not EFTS-expressible, named.** G3: the year-bearing
effective-date form ("effective in/for <year>") — years normalize in the
tokenized layer, not in EFTS leaves; the bare single-token general verbs
(adopt / implement / transition stems uncomposed) — the module composes
them with standard ids and guidance objects, and uncomposed they are
mass, not a population. G4: the numeral/roman-numeral structure patterns
(Article/Section/Schedule/Exhibit/Annex + numeral), the wildcard
definition anchor ("the term 'X' means" — its countable core rides the
shall-mean / as-defined leaves), and the mass heads of the shall-
alternation beyond mean/refer (shall have / shall be / shall do …).

**Count split (the spec lane 02 fires against).** Counts at document
grain per era (pre133 / fas133 / fas161 / offsetting / asu2017); the
class split is taken from the register join for gold documents, the
families being class-general. Tranche form inside the client cap behind
the staged queue, as lane 02's standing queue orders it.

**Fire disposition (lane 02, on staging).** G3 fires whole at 66
(`derivative-efts-counts-g3adopt`). G4 fires at 108 of 109
(`derivative-efts-counts-g4contract`): `gen.g4_shall_mean` is a query
twin of lane 03's `g7.shall_mean`, already staged ahead in the grwg7
fire — it is dropped from the G4 fire and its measurement returns from
the grwg7 landing, the population being identical by construction. The
leaf file stands at 109 as the family's definition of record.
