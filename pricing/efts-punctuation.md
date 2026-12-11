# EFTS punctuation capture — probe record (lane 02)

Findings first. EFTS's tokenizer treats most punctuation as
**not token content**: smart and straight quotes, en dash,
percent sign, ampersand, non-breaking space, and ellipsis carry
no token weight — a phrase matches with the character exact,
replaced by a space, or (quotes) straightened, and the specimen
returns in every form. A second class is **token structure**:
the hyphen and the slash are token separators (the phrase dies
if the tokens are joined), digit-group commas and the decimal
point are token-internal (the phrase dies if they are altered).
Two classes **break the phrase match outright**: the apostrophe
— smart and straight alike — and non-ASCII letters, neither of
which is captured as-is. Three classes stand inconclusive or
confounded on their specimens and are named as such below, not
verdicted.

Method: per class, a phrase verified present on the bytes of a
held document; three query forms against EFTS, CIK-pinned —
(a) the phrase exactly as it stands, (b) the character replaced
by its plain/space equivalent, (c) the ASCII cousin where one
applies. A form's page is complete where page = total; an
absence on a complete page is a true negative, an absence on a
partial page is inconclusive. Runs: derivative-efts-punct-
20261130T074926Z (the record; an earlier fire,
…T041343Z, is void entire — every request failed on a
browser-style User-Agent with a pinned Host header, totals
null throughout; cured to the battery's declared UA and
re-fired, named here so the void run is never read as data).

## Per class

- **Smart double quotes “ ”** — specimen 0001140361-23-017732,
  "definition of “large accelerated filer,” “accelerated":
  exact 80/80 returned; space 80/80; straight-quote 100/100.
  **Normalized away** — quotes are not indexed as content in
  either glyph form.
- **Smart apostrophe ’** — specimen as above, "(Registrant’s
  Telephone Number, Including": exact total 4, page complete,
  specimen **absent**; straight-apostrophe total 13, page
  complete, specimen **absent**; space form total 333,
  inconclusive by pagination. **The apostrophe breaks the
  phrase match in both glyph forms** — the presumed exception,
  confirmed on this specimen: EFTS's token for the possessive
  does not match a quoted phrase carrying the apostrophe.
- **Em dash —** — specimen confounded (its window also carries
  a smart apostrophe and "Estée"): all forms total 2, page
  complete, specimen absent in all. **No em-dash verdict is
  separable from this specimen**; the absence is consistent
  with the apostrophe break, not evidence about the dash.
- **En dash –** — "ASC 350-20 – Intangibles-Goodwill and
  Other,": all three forms 8/8 returned. **Normalized away.**
- **Hyphen -** — specimen is a taxonomy member string
  ("us-gaap:SeriesAPreferredStockMember", header text, named
  as such): exact 11/11 returned; space 11/11; removed 0.
  **A separator**: spacing preserves the match, joining the
  tokens kills it.
- **Percent %** — "increased to 15.75% as of December": exact
  2/2 returned; space 2/2; spelled "percent" 0. **Not a
  token** — and the spelled word is a different token, which
  breaks the phrase.
- **Comma in digit groups** — "48,721,223 shares": exact 3/3
  returned; comma removed 0; comma spaced 0. **Token-
  internal, captured as-is** — the grouped number is one
  token and any alteration breaks it.
- **Decimal point** — "par value $0.01 per share": exact
  total 360, inconclusive by pagination; point removed 0;
  point spaced 0. **Token-internal** on the alteration
  readings (breaking "0.01" kills the phrase outright); the
  exact form's presence is unmeasured on this specimen.
- **Dollar $** — same specimen as decimal: all forms total
  360, pages partial. **Inconclusive entire** — the $ reading
  is inseparable from the decimal specimen and pagination.
- **Ampersand &** — "Administrative Offices & Branch": exact
  9/9 returned; space 9/9; spelled "and" total 1, page
  complete, specimen absent. **Not a token**; the spelled
  word substitutes a real token and breaks the match.
- **Slash /** — "loan portfolio and/or allowance": exact
  23/23 returned; space 23/23; removed 0. **A separator**,
  as the hyphen.
- **Parentheses** — "(Exact name of registrant": all forms
  total 380, pages partial. **Inconclusive by pagination
  entire.**
- **Non-ASCII letters (é)** — "The Estée Lauder Companies
  Inc.": exact total 10, page complete, specimen **absent**;
  letter→space total 1315, specimen returned on the page;
  cousin (e) total 3144, inconclusive by pagination.
  **Not captured as-is**: the accented letter does not match
  its own phrase; dropping it to a space lets the
  surrounding tokens carry the match.
- **Non-breaking space** — "13,380,516 ␣ shares of the":
  exact 4/4 returned; space 4/4. **Normalizes to a space.**
- **Ellipsis …** — "pursuant to …. [need details]": exact
  8/8 returned; space 8/8; "..." 8/8. **Not token
  significant** in any form.

## Reading for leaf construction

Phrase legs may carry quotes, dashes, %, &, and ellipses
freely — the index drops them, so their presence in a quoted
phrase is safe and their absence equivalent. Possessives and
accented names are the hazard class: a quoted phrase whose
discriminating token carries an apostrophe or a non-ASCII
letter will not match its own text; leaves route around such
tokens (choose a window without them) rather than through
them. Numbers are exact-form tokens: digit-group commas and
decimal points must stand in a phrase exactly as printed.
