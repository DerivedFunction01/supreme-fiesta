# EQ priced positive-use anchor set — for the NEAR draw (lane 15 → lane 02, copy lane 13)

Supply under the NEAR-draw form (SPEC §7, commit 2c43015). Every form below carries an ACTIVE-side price from EQ pass 2 (`pricing/eq-pass2.md`, counts `pricing/eq-pass2-results.json`, script `pricing/eq_pass2.py` at the pass of record). **Basis and grain**: filing/body grain over the 675-body gold corpora (232 gold EQ rows present: 27 ACTIVE_YE / 193 INACTIVE / 3 EXITED_YE / 9 UNRESOLVED; population pre-2001-heavy by construction). Gold counts read ACTIVE / INACTIVE / EXITED. All prices are specimen readings — no ACTIVE era × eq cell reaches the §4 floor — and era profiles are stated where they bind. Form texts are verbatim from the priced script.

## Prefix form (owner amendment, SPEC §7 commit 0425471 — binding; this supply is in the prefixed form)

Every anchor below anchors **only with its prefix attached**: a first-person positive-usage prefix over a self-reference subject, stated once here and prefixed to each anchor phrase in the tables (the "prefixed anchor" column). The prefix's verb must follow the subject with nothing between, so a negated statement ("we do not use …", "the company has not entered into …") cannot match it; the same prefix binds destination phrases and every other anchor family in the draw.

- **Subjects**: `we` · `the company` · `the registrant`
- **Present-use verbs** (anchor ACTIVE-side position statements): `use` · `uses` · `utilize` · `utilizes` · `employ` · `employs` · `enter into` · `enters into` · `hold` · `holds` · `maintain` · `maintains`
- **Entry verbs** (anchor entry statements; for the EXITED hunt these are the operative forms): `entered into` · `purchased`
- **Prefix pattern**: `\b(?:we|the company|the registrant)\s+(?:use|uses|utilize|utilizes|employ|employs|enter into|enters into|hold|holds|maintain|maintains|entered into|purchased)\b`
- **Attachment**: prefix, then 0–4 words, then the anchor phrase (e.g. "we use certain equity derivatives", "the company entered into capped call transactions"). The verbs are the positive verbs of usage the EQ passes read in gold position statements ("we enter into", "we hold", "we use" and kin).
- **Price grain under prefixing**: prefixing only narrows a form, so each anchor's stated price is the prefixed leaf's upper bound; the prefixed leaves' own prices are taken by the draw's reads, not asserted here.

## Tier 1 — kept contract leaves (bare anchors; NEAR leaves build directly on these texts)

| form | text | gold A/I/E | pop (675) | grain / era note |
|---|---|---|---|---|
| equity_swap | `\bequity swaps?\b` | 7 / 0 / 0 | 25 | cleanest keep; 23/25 pop pre-2001 — the prose-era form |
| equity_contract | `\bequity contracts?\b` | 6 / 1 / 0 | 12 | kept across eras |
| index_instrument | `\b(?:s&p\s*(?:500\|400\|600\|1500)\|nasdaq(?:[ -]?100)?\|russell\s*\d+\|dow jones\|msci\|ftse\|nikkei\|hang seng\|stock index\|market index\|equity index)(?:\s+\w+){0,2}?\s+(?:options?\|futures\|swaps?\|forwards?)\b` or `\bindex (?:options?\|futures\|swaps?)\b` | 5 / 1 / 0 | 31 | itself a combination form (R-B12): index name + ≤2 words + instrument; ACTIVE pre-2001 3, FAS 161 1, offsetting 1 |
| equity_derivative | `\bequity derivatives?\b` | 4 / 1 / 0 | 20 | kept |
| trs | `\btotal[ -]return swaps?\b` | 2 / 1 / 0 | 5 | kept, thin |
| capped_call | `\bcapped calls?\b` | 1 / 0 / 0 | 5 | era profile ASU/offsetting only on this basis; specimen 1560327 FY2019, where the form is the filing's eq grounding |
| equity_hedge | `\bequity hedg\w+\b` | 1 / 0 / 0 | 2 | kept, thin; its gold fire is FAS 161 |

**Prefixed anchors, tier 1** (`PREFIX` = the pattern in the prefix section; `{0,4}` = 0–4 words between the prefix verb and the anchor phrase):

- `PREFIX\s+(?:\w+\s+){0,4}?equity swaps?\b`
- `PREFIX\s+(?:\w+\s+){0,4}?equity contracts?\b`
- `PREFIX\s+(?:\w+\s+){0,4}?` + the index_instrument combination text (the prefix attaches to the combination's instrument leg: "we hold equity index futures")
- `PREFIX\s+(?:\w+\s+){0,4}?equity derivatives?\b`
- `PREFIX\s+(?:\w+\s+){0,4}?total[ -]return swaps?\b`
- `PREFIX\s+(?:\w+\s+){0,4}?capped calls?\b` (entry verbs are its natural prefix: "entered into capped call transactions")
- `PREFIX\s+(?:\w+\s+){0,4}?equity hedg\w+\b`

## Tier 2 — combination spotters (ACTIVE-priced only in combination or under an anchor read; a NEAR leaf built on one carries the companion condition)

| form | text | gold A/I/E | condition |
|---|---|---|---|
| asr (bare) | `\baccelerated share repurchases?\b` | 1 / 3 / **2** | the EXITED-hunt anchor: both EXITED gold specimens in the corpora fire it (26172 FY2016, 60667 FY2024); the ACTIVE fire is a permission-only mention inside an index-ACTIVE filing — the anchor read decides the state (R-B10) |
| embedded_conv | `\bembedded conversion (?:options?\|features?\|derivatives?)\b` | 2 / 4 / 0 | convertible-complex spotter (R-B7): both ACTIVE fires ground on the hedge contracts entered alongside (1434621 FY2023, 1560327 FY2019); grounds only with an entered-contract companion |
| call_spread | `\bcall spreads?\b` | 1 / 0 / 0 | grounds inside the convertible-hedge complex (1434621 FY2023); combination-priced with the complex |
| conv_hedge | `\bconvertible (?:notes?\|debt\|securities) hedge\b\|\bnote hedge transactions?\b\|\bconvertible hedge transactions?\b` | 1 / 2 / 0 | kept with the year-anchoring caveat: INACTIVE fires are the subsequent-event / complex-context mechanism; anchor read required |

**Prefixed anchors, tier 2** (same attachment; the companion condition is unchanged — the prefix attaches to the spotter phrase, the companion grounds the complex):

- `PREFIX\s+(?:\w+\s+){0,4}?accelerated share repurchases?\b` (entry verbs operative for the EXITED hunt: "we entered into an accelerated share repurchase")
- `PREFIX\s+(?:\w+\s+){0,4}?embedded conversion (?:options?|features?|derivatives?)\b`
- `PREFIX\s+(?:\w+\s+){0,4}?call spreads?\b`
- `PREFIX\s+(?:\w+\s+){0,4}?` + the conv_hedge text

## Priced NEAR widths (the eq side's only NEAR pricings; token windows)

- **index NEAR (derivative|hedges|hedging) @ 20 tokens**: gold 11 / 8 / 0, pop 43 — weaker than `index_instrument`; context for the leaf, not an anchor upgrade.
- Priced negative at @20, do not build on them: ASR NEAR (outstanding|unsettled) — 0 ACTIVE / 2 INACTIVE, and the completion leaf `asr_completed` fired on **neither** EXITED specimen (their completion language is table-stated); warrant NEAR (held|asset|investment) — 12 / 42 / 0, does not separate held from issued warrants (R-D6 stays a read form); margin-loan NEAR derivative — eliminated with its family.

## Explicit non-anchors (no ACTIVE-side price — not needed-side grounding)

`fwd_own_shares` (0/1 — the §4 priced error, 71824 FY2000), `purchased_options_stock` (0/1 — carried pending a positive specimen), `variance_vol_swap` and `own_share_derivative` (unpriced on this basis; pass-1 population rates stand), the conversion-option and call/put-warrant literals (0/675 — dead as leaves; `eq.issuer` payload spotters only), bare index names and the equity-comp set (context components, never evidence in either direction).
