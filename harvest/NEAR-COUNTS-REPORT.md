# NEAR counts report (lane 02) — the quoted-operand mechanism

Findings first. **A NEAR composition with a quoted phrase in
either operand returns empty on EFTS by construction.** The
separation in the counted record is exact: of the battery's 181
NEAR leaves, the 63 whose operands are both bare tokens counted
nonzero, and the 118 whose query carries a quoted phrase in an
operand counted exactly zero — 181 of 181, no exceptions in
either direction. Spot checks corroborate from the other side
(runs derivative-efts-grain-20261130T0328Z / -T0331Z):
`"credit default swap"` alone returns 4,322 under forms=10-K;
every quoted-operand composition over it returns 0, in both
query forms and at NEAR(20) and NEAR(50). Phrase queries alone
work; NEAR over bare tokens works; NEAR over a quoted phrase
does not fire.

Consequence: **the 118 quoted-operand NEAR leaves are
unmeasured, not zero.** Their populations exist (the bare
anchors count in the thousands); the query form cannot see
them. Any hit set fired on these leaves would be empty by
construction, and any price or draw resting on their recorded
zeros rests on the mechanism, not on the population.

## Battery accounting

- Battery: 433 leaves. Validly counted: **315** (315 leaves
  whose counts measure their populations: all non-NEAR leaves,
  plus the 63 bare-operand NEAR leaves).
- Recorded in the master (`harvest/efts-counts.json`): 386
  leaves (385 battery + the ir.ndvp_probe leaf), of which **70
  are quoted-operand NEAR leaves recorded as zeros** — those
  zeros are reclassified by this report as mechanism zeros.
  The master's recorded values are not altered here; the
  reclassification is the register's to enter.
- **nd3l (48 CR leaves, run
  derivative-efts-counts-nd3l-20261130T023701Z, complete exit
  0; collected counts at scratch/efts-counts/counts-nd3l.json,
  sha256 c0606390c8b789d04bd2fca7aa2204a4dfb0962736ae7d683a50d7b6d5c59721):
  NOT merged.** All 48 are quoted-operand compositions
  (`"credit default swap" NEAR(n) "<subject> <verb>"`); their
  3,600 cells counted 0 under the mechanism. Merging them would
  record the mechanism as a population. The opal verification
  copy is moot for these leaves: the collect job failed on its
  venue timeout (run derivative-counts-collect-opal-20261130T022728Z),
  and a byte-verification would verify transcription, not
  measurement — both runs fired the same form.
- Provenance therefore does not reach zero (a): the 48 CR
  leaves stand uncounted in any valid form, and the provenance
  rebuild waits on their re-expression (below).

## The named first-draw cells (lane 13's naming of record)

1. **CR × FAS 133 grain** (cds_phrase NEAR notional / fair
   value @20): **unmeasured** — cr.nd_cds_near_notional,
   cr.nd_cds_near_fv and their plural forms are quoted-operand
   leaves, recorded zeros under the mechanism.
2. **IR × callable swaps and IR × CMS swaps**: **unmeasured** —
   all 32 compositions (callable / callables / cm / cms ×
   NEAR20 / NEAR35 × designated / fv / notional / outstanding)
   carry a quoted first operand and counted zero. The bare
   swap-anchor compositions beside them counted: swap NEAR(35)
   designated 75,802; notional 96,052; outstanding 74,317;
   swap NEAR(20) designated 62,942; notional 86,226;
   outstanding 56,236 (the NEAR20 set counted both ways, as the
   build required); the "fair value" second-operand legs are
   mechanism zeros in both families.
3. **EXITED × ir and EXITED × fx**: the EXITED seed leaves
   remain spec-gated and unbuilt (lane 10's seed account, lane
   13's spec); nothing in this report changes their standing.
   The ir/fx bare-operand counts they will compose against
   stand counted as above.
4. **FX × participating forward**: **unmeasured as a NEAR
   family** — all 8 compositions (participating forward(s)
   NEAR8 / NEAR20 × fv / notional) are quoted-operand zeros.
   The phrase-form tail leaves counted ("participating
   forward" as a phrase is in the master). FX otherwise rides
   the landed prefix extension with no substitution note, as
   established; the extension's prices are document-side and
   stand. The FX NEAR leaves that counted are the bare-operand
   ones (4 of 13 fx NEAR leaves nonzero).

## CP — the prefixed reprice delta (copy to lane 06)

On the counts side there is no prefixed CP subject-verb count
to reprice against: no CP ndv leaf stands in the counted
master, and the CP NEAR leaves split by the mechanism — bare
forms counted (commodity NEAR(10) contract 28,752; NEAR(20)
designated 25,238; NEAR(20) notional 15,165; derivative
NEAR(15) commodity 73,731) and the quoted-operand form did not
(commodity NEAR(20) "fair value" — mechanism zero). The delta
is therefore stated as a form, not a number: **any prefixed CP
composition built with quoted subject phrases will count zero
on EFTS regardless of its population; the countable
re-expression is bare-operand NEAR plus phrase legs under AND
(the cascade's boolean form), and the anchor set's
document-side prices (b73b96e) stand untouched by the counts.**
Lane 06 prices its tail pairings against the bare counts above
until a re-expressed prefixed family is adopted.

## What this gates, and the path

- **Hits fire for the 315 validly counted leaves only.** The
  118 mechanism-zero leaves are excluded from hit tranches
  until re-expressed; an empty hit set from them would be a
  form artifact, not evidence of absence.
- **The re-expression is the priced candidate, not built
  here**: rewrite each quoted-operand NEAR leaf as a boolean
  cascade — the instrument phrase as an AND leg, the
  destination/subject content as bare-token NEAR or AND legs —
  preserving the leaf's priced semantics per family, counts
  first on the re-expressed set, hits after. Adoption is the
  register's act (lane 13) with the family owners (lane 14 for
  CR, lane 04 IR, lane 05 FX, lane 06 CP); the CR family is the
  largest block (48 + 11 leaves) and carries the first-draw
  cell.
- The counts master's recorded zeros for the 70 in-master
  leaves stand as recorded until the register enters the
  reclassification; this report is the evidence for it.
