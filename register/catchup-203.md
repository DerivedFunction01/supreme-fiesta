# Catch-up 203 — machinery: the claim script enforces unique filings (owner order 2026-12-01)

No entries. register/reg.py's audit-claim — the one verb
that could issue a read of an already-registered filing,
and the channel the verification pass used — now refuses
any key whose five standing heads are all decided:
"REFUSED: <cik> FY<year> is fully decided — duplicate
reads are closed (owner order 2026-12-01); audit-claims
serve completions of UNRESOLVED keys only". An audit-claim
still issues for a completion: a key with at least one
class standing UNRESOLVED or unentered on an incomplete
document set (the 1062438 and routing-lock form). The
plain claim verb is unchanged (it has always refused
registered keys), so every read issuance in the programme
now passes a mechanical uniqueness gate at the register,
whoever's script asks. Proven on a scratch copy of the
register before landing: a decided key (1018724 FY2009)
refused with the new line, an UNRESOLVED key (1062438
FY2013) audit-claimed clean, the live register untouched.
Deposits are unchanged: a performed read still enters
only through lane 13's intake, which checks heads before
entry — issuance is what the gate closes.
