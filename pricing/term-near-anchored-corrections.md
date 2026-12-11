# Termination NEAR — anchored-form corrections (lane 10)

Owner rule, retroactive (2026-11-30; SPEC §7): EFTS search terms
must anchor to a derivative or hedging term (instrument noun,
class/underlying term, "derivative(s)", hedging form, "notional").
A probe, count, or harvest query with no anchored term is a
generic search and measures nothing about usage or non-usage; any
pass claiming completion on generic searches is unmarked and
re-run in anchored form.

Audit of this seat's EFTS-touching work under the rule:

- Term-pass-1, term-pass-2, the AOCI signature, the t+1 yield:
  body-side prices over held bodies and landed tables — **no EFTS
  searches of this seat's**; out of the rule's scope.
- The seeded 24 (§7 leaves): unfired asks behind the probe gate —
  no completion stands to unmark. One pre-fire correction stands
  against them: the causation leaves as authored compose
  (payoff group) NEAR(50) (closure group) with **no derivative
  anchor operand**; they may not fire in that form (below).
- Tranche 1 (counted; yield account a1632d5 / a30c558): 14 of 20
  leaves are anchored (swap / forward / currency / futures /
  commodity / cds operands). **6 are unanchored and are UNMARKED
  here** — their counts and gold-overlap prices measured generic
  populations and their priced standings are struck:
  term.t1.gen_expired_unexercised, term.t1.gen_terminated_outstanding,
  term.t1.gen_reclassified_discontinued, term.t1.gen_settled_cash
  (no anchor operand at all), and term.t1.ir_rights_exercised,
  term.t1.eq_repurchase_completed (their subject tokens — rights,
  repurchase — are not derivative anchors under the rule's list;
  the specimens behind them are derivative instruments, the bare
  tokens are not).
- Tranche 2 (staged at lane 02, unfired at this writing): its 84
  anchor-paired leaves stand. Its **23 class-general pairs
  ("<form> NEAR(10) outstanding") and the "close out" phrase leaf
  are unanchored** — "outstanding" is not an anchor under the
  rule — and are struck from the tranche before firing, replaced
  below.

## Anchored re-expressions (the re-run)

Tranche 1R — the unmarked tranche-1 leaves re-expressed anchored.
Where an anchored pair already stands in tranche 1 or 2, the
re-run rides it and no new leaf is authored (named per leaf):

- gen_expired_unexercised → rides tranche 2's anchored pairs
  (swap / cds / futures / forward NEAR(10) expired). No new leaf.
- gen_terminated_outstanding → ("term.t1r.gen_derivatives_terminated", "gen", "near", "derivatives NEAR(10) terminated", "anchored re-run of term.t1.gen_terminated_outstanding (owner rule 2026-11-30)", "evidence")
- gen_reclassified_discontinued → ("term.t1r.gen_hedge_reclassified", "gen", "near", "hedge NEAR(15) reclassified", "anchored re-run of term.t1.gen_reclassified_discontinued", "evidence")
- gen_settled_cash → ("term.t1r.gen_derivatives_settled", "gen", "near", "derivatives NEAR(10) settled", "anchored re-run of term.t1.gen_settled_cash", "evidence")
- ir_rights_exercised → ("term.t1r.ir_swap_exercised", "ir", "near", "swap NEAR(15) exercised", "anchored re-run of term.t1.ir_rights_exercised", "evidence")
- eq_repurchase_completed → ("term.t1r.eq_forward_repurchase", "eq", "near", "forward NEAR(15) repurchase", "anchored re-run of term.t1.eq_repurchase_completed (the ASR is a forward contract)", "evidence")

Tranche 2 substitutions — the 23 class-general pairs re-expressed
with the anchor "derivatives" as the first operand, same forms,
same width: ("term.t2r.gen_derivatives_<form>", "gen", "near",
"derivatives NEAR(10) <form>") for <form> in expire, settle,
mature, terminate, unwind, liquidate, conclude, expired, settled,
matured, terminated, unwound, liquidated, concluded, ended,
expiration, settlement, termination, closing, unwinding,
liquidation, conclusion, ending. And the phrase leaf is struck,
replaced by ("term.t2r.gen_derivatives_closed", "gen", "near",
"derivatives NEAR(10) closed", "anchored replacement for the
struck 'close out' phrase leaf", "evidence").

Seeded-24 pre-fire correction: the causation leaves re-express
anchored before any firing — (class anchor) NEAR(50) (closure
group) with the payoff leg as a third condition at the stage, or
(anchor) NEAR(20) (payoff token) as the counted pair; the
unanchored (payoff NEAR closure) composition does not fire.

The re-run leaves (5 in 1R + 24 in 2R = 29 new leaves, plus the
rides named) go to lane 02 in the standing tranche form (counts +
scoreable hit sets); the unmarked leaves' standings stay struck
in the yield account whatever the re-run prices.

## Carriage at lane 02 (its return, 2026-11-30)

The corrections stand executed at lane 02: tranche 2's staged
set is the 84 anchor-paired leaves (the 24 struck leaves removed
pre-fire; nothing had fired, no counts to unmark). The re-run is
staged as derivative-efts-counts-termntR with **28** leaves: the
29th, term.t1r.eq_forward_repurchase, is not re-fired under its
id — the identical query is already in flight as
eq.ntr_forward_repurchase in lane 15's anchored tranche
(derivative-efts-counts-eqnt1r), and its measurement returns from
that landing in the standing twin form. gen_expired_unexercised
rides tranche 2's anchored expired pairs as named. The seeded
causation correction is recorded at lane 02 (the unanchored
composition may not fire when the probe gate opens). The six
unmarked leaves' counts stand in the master as corpus measures
with their priced standings struck at lane 02 in the same form.

## Amendment applied (owner, 2026-11-30): risk class phrases anchor

The anchor set is widened: a risk class phrase anchors ("equity
risk", "commodity prices", and their kin across the five
classes), alongside the original set. The widened test applied to
every disposition above: **no disposition changes.** None of the
six unmarked tranche-1 leaves, none of tranche 2's 24 struck
leaves, and none of the seeded causation leaves carries a risk
class phrase as an operand — their non-anchor operands are
expired/unexercised, outstanding, reclassified/discontinued,
settled/cash, rights, repurchase, payoff, and the closure pool,
none of which is a class's risk language. The unmarked standings
stay struck and the re-run stands as authored.
