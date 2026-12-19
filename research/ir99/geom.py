import io, re, sqlite3
import zstandard
ROOT = "/home/hatch/workspace/derivative-user-lifecycle"
c = sqlite3.connect(f"{ROOT}/store/post2001/fixture.sqlite")
row = c.execute("select body_sha256 from cases where accession='0000023194-02-000012'").fetchone()
blob = c.execute("select compressed_body from body_blobs where body_sha256=?", (row[0],)).fetchone()
raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(blob[0])).read().decode("utf-8", "replace")
t = re.sub(r"(?s)<[^>]+>", " ", raw).replace("&#146;", "'")
t = re.sub(r"\s+", " ", t)
i = t.lower().find("the interest rate swap has been designated")
print("T8-IR:", t[i-50:i+320] if i >= 0 else "NOT FOUND")

print("\n=== GEOMETRY (token = lowercase alphanumeric run; $ amounts keep their numeric token) ===")
S = {
 "T2":  ("protection", "The Company maintains interest rate protection, which allows for a maximum interest rate of 9.6% on $15,000,000 of notional principal debt."),
 "T3a": ("swap", "The Company has entered into an interest rate swap related to its $3,905 note to reduce exposure to interest rate fluctuations."),
 "T3b": ("swap", "As of December 31, 1998 the notional amount of the swap agreement was $3,929."),
 "T4":  ("swap", "The company has also entered into variable to variable interest rate swap contracts to effectively convert the stated variable interest rates on $60.0 million of the medium-term notes, Series C, to an average interest rate slightly above the three-month U.S. dollar LIBOR rate."),
 "T6":  ("collar", "The Dutch guilder-denominated collar has a notional principal of $117, a cap of 7.0% and a floor of 3.5%."),
 "T9":  ("swap", "At December 31, 2003, the Company had interest rate swap agreements for notional principal amounts aggregating $175 million."),
 "T11": ("swap", "At August 31, 2003 exchange rates, interest rate swap agreements had a notional amount of $87.1 million and mature between August 2006 and March 2013."),
 "T13a": ("swap", "The Company has $500 million of fixed-rate senior notes outstanding as of October 1, 2011 and has entered into an interest rate swap with a single counterparty to hedge its exposure to changes in the fair value of the notes resulting from fluctuations in interest rates."),
 "T13b": ("swap", "The swap agreement, with a notional amount of $500 million and an expiration date of May 15, 2019, was entered into contemporaneously with the 2019 Notes and effectively converts these notes from fixed-rate debt to variable-rate debt."),
 "T18": ("swap", "Prior to the May 2014 debt issuance, the Company entered into forward-starting interest rate swap agreements with a total notional value of $500.0 million to hedge the anticipated underlying U.S. Treasury interest rate."),
 "T19": ("swaps", "In September 2022, the Company entered into four additional interest rate swaps, which when combined with the Amended Swaps, result in an average blended fixed interest rate of 3.57 % plus the applicable rate on 70 % of the notional value of the unsecured term loan until mid-June 2023 and 4.12 % plus the applicable rate thereafter on 80 % of the notional until the maturity date in June 2025."),
}
AMT = re.compile(r"^\d[\d,]*(\.\d+)?$")
for tid, (head, s) in S.items():
    toks = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", s.lower().replace(",", ""))
    try: ip = toks.index(head)
    except ValueError: ip = -1
    # amount token: first bare numeric token that follows a $ in the original (positions align: numbers survive tokenization in order)
    nums = [(j, t) for j, t in enumerate(toks) if AMT.match(t)]
    ap = nums[0][0] if nums else -1
    # notional position
    np_ = toks.index("notional") if "notional" in toks else -1
    print(f"{tid}: tokens={len(toks)} instrument@{ip} first_amount@{ap} ({toks[ap] if ap>=0 else '-'}) |inst-amt|={abs(ip-ap) if ip>=0 and ap>=0 else '-'} notional@{np_} |inst-notional|={abs(ip-np_) if ip>=0 and np_>=0 else '-'}")
