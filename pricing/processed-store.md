# Processed-text store — build, equivalence proof, divergence list, measured saving

Built at the store owner's seat under the owner's direction (process the text once, store it, fixture off that). Run `deriv-processed-build-20261129T221506Z` on hp-envy, exit 0 (script `pricing/processed_build.py`, data `pricing/processed-bench-data.json`). The store: `processed.sqlite`, table `texts(accession PRIMARY KEY, body_sha256, text)` with an index on `body_sha256`, plus a `meta` table carrying the source store's sha256 and the canonical processing identity. It is a derived fixture, regenerable from the raw fixture store by the build script; the raw store stays the source of record underneath.

**Canonical processing** is `pricing/boil_pass1.py`'s `html_to_text`, imported by the build so the code path is the consumers' own: decode UTF-8 with errors="replace", HTMLParser extraction with `convert_charrefs=True` (script/style content dropped; block tags p/div/tr/br/li/h1–h4/td/th contribute a newline; inline tags contribute nothing), parts joined and whitespace collapsed to a single line, case preserved.

## Equivalence — the proof burden, met

Every stored text was verified against an independent recompute from its raw blob, byte-for-byte via sha256: **1,000 checked, 0 mismatches.** The named pass (below) additionally produced identical hit totals from both stores.

## The divergence list

- **Lane 03's mining line — cleaner identical, token shape divergent downstream.** Lane 03 supplied its cleaner (`mining/mine_full.py html_to_text`) rather than having it discovered; compared surface by surface (decode-with-replace, script/style drop, block-tag newline set, inline-tag concatenation, entity resolution, whitespace collapse, case preservation) it is the same form as the canonical cleaner, including the concatenation case reproducing under the same parser mechanics. The divergence is at the token layer: lane 03's `TOKEN_RE` (`[a-z][a-z'\-]*`) vs boil's (`[a-z]+(?:[-'][a-z]+)?`). Tokens are not stored; the store carries text only, and lane 03's proof design holds its own tokenizer constant over both stores, so the store's text is the only variable its proof measures. Adoption for lane 03 follows its proof re-run, from its seat.
- **The guards scripts (this lane's own) — divergent, not re-based.** `pricing/guards_pass1.py` / `guards_pass2.py` / `guards_pass3.py` price over decode-only raw text — no HTML stripping, no whitespace collapse — so their ±200-char windows and occurrence offsets are computed over markup-carrying text. Their prices stand on that text form; the guards line does not silently adopt the processed store, and any future re-price over processed text is a new price, not a continuation.
- **The store bench's scan workload — a bench form, not a consumer.** `pricing/store_bench.py` scanned decode-only text; that is why its full-scan totals (694/911/67) differ from the named pass below (928/920/68), which scans canonical text from both stores. Each comparison is internally consistent; the two are not interchangeable.
- **Canonical consumers:** `boil_pass1.py` and `boil_pass2.py` (which imports the cleaner) produce exactly the stored form today; their adoption is a load-path swap with no output change, on the proof above.

## Measures

- **Size: the store is 2.10× the raw store** — 318,267,392 bytes against 151,502,848 (315,039,501 text characters over 1,000 bodies). Plain text pays for the prep it removes; as transport it splits into 38 parts against the raw store's 19. This is the store's standing price, stated, not smoothed.
- **Point fetch: 1.44 ms against 267.34 ms median (50 accessions)** — ~186× faster than today's fetch + decompress + clean pipeline per body.
- **Named pass — the saving: 26.9 s against 260.1 s (9.7×).** The boil pipeline's prep (decompress + `html_to_text`) plus the 3-form scan over all 1,000 bodies, identical totals both ways (std815 928, cftc 920, isda 68). Of the raw pipeline's 260 s, the prep is ~233 s — the repeated decompress-and-clean the direction named, now paid once at build time (227.6 s) instead of once per pass per consumer.
- **Availability:** the store rides the transport repo on branch `lane-09-processed` (`payload/processed/`, 8 MiB parts + manifest with its sha256), cut venue-side from the build; the venue-resident build copy is trim-exposed and is not the copy of record.
