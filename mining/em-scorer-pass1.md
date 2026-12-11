# Second math proposal, item 1 — latent-class EM scorer, pass 1 (2026-11-29)

Findings first: **as a selection instrument the EM scorer ranks
safely and decides nothing** — its posteriors separate the
pricing halves sharply (most mass at 0.0 / ≥0.99), its INACTIVE
direction is strong in nearly every cell (P .79–1.0), and its
ACTIVE direction is class-shaped exactly where the programme
already knows the signal is thin: EQ prices worst in every era
(P .0–.33 toward ACTIVE), CP is mid (.5–.72), CR's ACTIVE side is
specimen-scale (tp 0–3 in the post-2001 cells). Nothing here is a
verdict instrument: the scorer is selection-only under the
adopted form — it ranks, draws, and prioritizes; no acceptance
counts toward any floor except through a blind read.

## Instrument

Dawid–Skene over family cliques, per era × class, never pooled:
a clique is a leaf family (class prefix + head token of the stem,
leading `near_` stripped); an annotator emits 1 when any member
leaf fires. Both directions are fit (z=1 ⇔ ACTIVE_YE; z=1 ⇔
INACTIVE; EXITED is the other side in both). The derivation half
is clamped for initialization (add-½ smoothing); the pricing
half is unlabeled in the fit and scored at posterior ≥ 0.5.
Pre-2001 firings come from held bodies; post-2001 firings from
the EFTS shard matrix, restricted to shard-observed accessions
(an absent accession is unobserved, not a zero-hit filing), each
post-2001 cell carrying its `gold_rows_total` and `joined_share`
(fas133 .32, fas161 .22, offsetting .59, asu .55 — the shard
coverage bound prices every post-2001 number below).

## Prices (P / R toward the direction; pricing-half units)

Pre-2001 (bodies): ir ACTIVE .75/1.0, INACTIVE 1.0/.826 ·
fx .652/1.0, .947/.783 · cp .720/.818, .778/.875 ·
cr .429/1.0 (tp 3), .947/1.0 · eq .333/.800 (tp 4), .960/.727.

FAS 133 (joined .32): ir .688/1.0, .875/.824 · fx .75/.75,
.789/.833 · cp .5/.5, .84/.913 · cr .0/— (tp 0, fn 0 — the
pricing half holds no ACTIVE cr to find), .926/.926 ·
eq .25/.333, .88/.88.

FAS 161 (joined .22): ir .636/1.0, .867/.867 · fx 1.0/1.0,
.833/.938 · cp .556/1.0, .739/.944 · cr 1.0/1.0 (tp 2),
.952/1.0 · eq .0/.0 (tp 0), 1.0/.619.

Offsetting (joined .59): ir .857/.857, .833/.714 · fx .714/1.0,
.938/.938 · cp .6/.75, .857/.706 · cr .0/.0 (tp 0), .905/.95 ·
eq .2/.333, .833/.882.

ASU (joined .55): ir .7/1.0, 1.0/.786 · fx .5/1.0, 1.0/.941 ·
cp —/0.0 (tp 0, fn 1), .952/.952 · cr 1.0/.5 (tp 1), 1.0/.95 ·
eq .25/.2, .833/.882.

## Reading

Beside the form-(a) benchmark's pre-2001 lines (FX lexical and
strong — tfidf complement NB P 1.0 / R .933 toward ACTIVE; CP
separating on no space), the EM's clique space prices FX ACTIVE
weaker (.652/1.0 — recall-perfect, precision-thin) and CP ACTIVE
at .720/.818, the strongest CP ACTIVE number any lane-03
instrument has produced — still a selection number, not a
separation claim: the clique annotators are leaf families, so
the EM prices the leaf battery's joint behaviour, and CP's
mid-price says the battery's cliques vote more coherently than
any single leaf or phrase space separates. EQ's ACTIVE side is
the standing hole in every era under this instrument too
(fourth family of instruments to price EQ ACTIVE thin from the
leaf side; the held-form warrant readings live in prose, not in
leaf firings). The post-2001 cells price the joined subset
only; their joined shares are the coverage bound, and the
corpus pass now in flight is what widens the body side behind
them.
