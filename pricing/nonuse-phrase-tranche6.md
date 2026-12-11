# Lane 11 — NU phrase tranche 6: the contiguous constructions in phrase form

Under the owner's rule (SPEC §7, 2026-11-30): **phrase form
first; NEAR is the list fallback.** A grammatically zero-distance
construction — frame and instrument contiguous — is an exact
phrase leaf; NEAR is spent only on the interrupted construction,
where grammar inserts material between frame and instrument (a
list of instruments is the named case), and its width prices the
interruption. The nonuse constructions are the standing instance:
the generator's forms are sentences ("had no interest rate swaps
outstanding"), so their EFTS form is the phrase. This tranche
issues the family's contiguous constructions in phrase form; the
standing NEAR leaves for the same constructions remain as the
fallback for their interrupted variants, on the anchor rule's
terms.

Every phrase below is attested — in the generator's templates
(`defs/template_definitions.py`, NO_INSTRUMENTS_TEMPLATES and the
comparative_no_outstanding family) or in a register specimen
named beside it. Nothing is authored from the geometry alone;
that was the withdrawn leaves' defect.

```python
# ---- NU phrase tranche 6 (lane 11; source "lane11-phrase-t6", kind "phrase")
# NU-2 core, descriptor-first ("no outstanding {instrument}")
("ir.nu_ph_no_outstanding_swaps", "ir", "phrase", "\"no outstanding swaps\"", "lane11-phrase-t6", "evidence"),
("fx.nu_ph_no_outstanding_forwards", "fx", "phrase", "\"no outstanding forwards\"", "lane11-phrase-t6", "evidence"),
("cp.nu_ph_no_outstanding_futures", "cp", "phrase", "\"no outstanding futures\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_no_outstanding_contracts", "gen", "phrase", "\"no outstanding contracts\"", "lane11-phrase-t6", "evidence"),
# NU-2 flipped ("no {instrument} outstanding")
("ir.nu_ph_no_swaps_outstanding", "ir", "phrase", "\"no swaps outstanding\"", "lane11-phrase-t6", "evidence"),
("fx.nu_ph_no_forwards_outstanding", "fx", "phrase", "\"no forwards outstanding\"", "lane11-phrase-t6", "evidence"),
("cp.nu_ph_no_futures_outstanding", "cp", "phrase", "\"no futures outstanding\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_no_contracts_outstanding", "gen", "phrase", "\"no contracts outstanding\"", "lane11-phrase-t6", "evidence"),
# NU-2 full instrument phrase, ir (both orders; the flipped order is
# attested verbatim at 717806 FY2010, Note 20)
("ir.nu_ph_no_outstanding_irs", "ir", "phrase", "\"no outstanding interest rate swaps\"", "lane11-phrase-t6", "evidence"),
("ir.nu_ph_no_irs_were_outstanding", "ir", "phrase", "\"no interest rate swaps were outstanding\"", "lane11-phrase-t6", "evidence"),
# NU-1 contiguous denials
("gen.nu_ph_held_no_derivative_instruments", "gen", "phrase", "\"held no derivative instruments\"", "lane11-phrase-t6", "evidence"),  # attested 717806 FY2010, Note 2
("gen.nu_ph_do_not_hold_derivative", "gen", "phrase", "\"do not hold derivative\"", "lane11-phrase-t6", "evidence"),  # attested 230557 FY2008, Item 7A stem
("gen.nu_ph_held_no_derivative_positions", "gen", "phrase", "\"held no derivative positions\"", "lane11-phrase-t6", "evidence"),  # generator template form
("gen.nu_ph_had_no_derivative_positions", "gen", "phrase", "\"had no derivative positions\"", "lane11-phrase-t6", "evidence"),  # generator template form
("gen.nu_ph_did_not_hold_any_derivative_instruments", "gen", "phrase", "\"did not hold any derivative instruments\"", "lane11-phrase-t6", "evidence"),  # generator template form
```

Fifteen leaves. The interrupted variants of these same
constructions — an instrument list standing between the frame
and the class instrument ("had no swaps, forwards or futures
outstanding") — are the NEAR leaves' population, already fired
in tranches 1–2 in anchored form; no NEAR width in this family
is re-derived by this tranche.

## Yield

Stands open with the ask fired in the standing two-condition
form (counts by year + hit sets in `store/efts`, scoreable).
The phrase populations price the contiguous share of each
construction against its NEAR fallback's population — the ratio
is the interruption rate, reported per construction when the
return lands.

## Lock addendum — the present-usage anchor (owner rule, SPEC §7, 2026-11-30)

A good contiguous phrase is locked in by a present-usage anchor:
the filing's own year in the assertion's date position, or a
present-usage word (now, currently, presently, and their kin).
Without its lock a phrase candidate is a population leaf, not
the locked form — so tranche 6's fifteen phrases stand as
population leaves, and the locked forms stage here as this
family's lock-slot fillers. Lane 02 settles the lock's EFTS
realization; the candidates are authored in full-phrase form,
and where lane 02 realizes the lock by composition (the tranche
6 phrase composed with the lock word, or with the filing's own
year in date position), the same candidates are its input.

Present-tense frame forms (the construction's own present tense
is the lock):

```python
# ---- NU phrase tranche 6, lock slot (lane 11; source "lane11-phrase-t6")
("ir.nu_ph_has_no_outstanding_swaps", "ir", "phrase", "\"has no outstanding swaps\"", "lane11-phrase-t6", "evidence"),
("fx.nu_ph_has_no_outstanding_forwards", "fx", "phrase", "\"has no outstanding forwards\"", "lane11-phrase-t6", "evidence"),
("cp.nu_ph_has_no_outstanding_futures", "cp", "phrase", "\"has no outstanding futures\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_has_no_outstanding_contracts", "gen", "phrase", "\"has no outstanding contracts\"", "lane11-phrase-t6", "evidence"),
("ir.nu_ph_has_no_swaps_outstanding", "ir", "phrase", "\"has no swaps outstanding\"", "lane11-phrase-t6", "evidence"),
("fx.nu_ph_has_no_forwards_outstanding", "fx", "phrase", "\"has no forwards outstanding\"", "lane11-phrase-t6", "evidence"),
("cp.nu_ph_has_no_futures_outstanding", "cp", "phrase", "\"has no futures outstanding\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_has_no_contracts_outstanding", "gen", "phrase", "\"has no contracts outstanding\"", "lane11-phrase-t6", "evidence"),
("ir.nu_ph_has_no_outstanding_irs", "ir", "phrase", "\"has no outstanding interest rate swaps\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_has_no_derivative_instruments", "gen", "phrase", "\"has no derivative instruments\"", "lane11-phrase-t6", "evidence"),
```

Currently-locked forms (the lock word composed into the phrase):

```python
("ir.nu_ph_currently_has_no_outstanding_swaps", "ir", "phrase", "\"currently has no outstanding swaps\"", "lane11-phrase-t6", "evidence"),
("fx.nu_ph_currently_has_no_outstanding_forwards", "fx", "phrase", "\"currently has no outstanding forwards\"", "lane11-phrase-t6", "evidence"),
("cp.nu_ph_currently_has_no_outstanding_futures", "cp", "phrase", "\"currently has no outstanding futures\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_currently_has_no_outstanding_contracts", "gen", "phrase", "\"currently has no outstanding contracts\"", "lane11-phrase-t6", "evidence"),
("gen.nu_ph_currently_has_no_derivative_instruments", "gen", "phrase", "\"currently has no derivative instruments\"", "lane11-phrase-t6", "evidence"),
```

The year-lock form is named, not leafed: the tranche 6 phrases
composed with the filing's own year in the assertion's date
position ("at December 31, {year}, … no outstanding swaps") is
the Item 7A / note form of the same lock, and its realization is
necessarily compositional — it rides lane 02's settlement with
the rest. Fifteen lock candidates; their yield reports with the
tranche's, per construction, as the locked share of the phrase
population.
