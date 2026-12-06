# Rules register

Rules version: 1

The versioned rules register for decision prompts. The llm prompt
assembly reads this text; its hash is part of every call's assembly
version, so a decision is reproducible to the rules it was made
under. Rules here are generic; a programme's priced thresholds live
in its own register.

1. Decide from the spans given, at their natural length. A span that
   does not carry the evidence does not support the decision,
   however suggestive its neighbours are.
2. The anchor names the period the spans are read against. A span
   outside the anchor's period is evidence about another period.
3. Report a probability per type. A probability that is degenerate
   — the same for every type, or carried by no span — is not a
   decision and must not be routed as one.
4. Where two readings of a span are both supported, prefer the
   reading the span's own words support over the reading its
   position suggests.
