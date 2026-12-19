import io, json, re, sqlite3, sys
import zstandard

ROOT = "/home/hatch/workspace/derivative-user-lifecycle"
STORES = [f"{ROOT}/store/pre2001/fixture.sqlite", f"{ROOT}/store/post2001/fixture.sqlite",
          f"{ROOT}/store/post2001/processed.sqlite"]

T = {
 "T1": ("0000912057-00-011377", 1999, ["does not currently use derivative"]),
 "T2": ("0000002070-96-000011", 1996, ["interest rate protection"]),
 "T3": ("0000950115-99-000457", 1998, ["interest rate swap related to", "entered into an interest rate swap"]),
 "T4": ("0000002969-99-000034", 1999, ["variable-to-variable", "variable to variable interest rate swap"]),
 "T5": ("0000950134-98-001995", 1997, ["accounted for as hedges", "recognized over the life of the agreements", "swap agreements are accrued", "A summary of"]),
 "T6": ("0000912057-96-021141", 1996, ["interest rate collar"]),
 "T7": ("0000042888-03-000007", 2002, ["no transition adjustment", "transition adjustment"]),
 "T8": ("0000023194-02-000012", 2001, ["has been designated as a cash flow hedge", "designated as a cash flow hedge"]),
 "T9": ("0000950116-04-001952", 2003, ["rate cap agreements designated", "summarizes the terms and fair values"]),
 "T10": ("0000950116-05-001016", 2004, ["treasury locks", "Treasury locks"]),
 "T11": ("0000891020-03-002804", 2003, ["does not occur", "notional amount of"]),
 "T12": ("0001047469-10-001435", 2009, ["Derivatives Designated as Hedging Instruments", "location and fair value of derivative"]),
 "T13": ("0000897723-11-000023", 2011, ["pays independent swap counterparties", "interest rate swap with a single counterparty"]),
 "T14": ("0000737468-10-000010", 2009, ["utilizes interest rate swap contracts", "interest rate swap contracts"]),
 "T15": ("0000899751-12-000018", 2011, ["has not designated this agreement", "cross currency swap transaction", "cross-currency swap"]),
 "T16": ("0000910606-13-000009", 2012, ["comprised of interest rate swaps designated", "does not use derivatives for trading"]),
 "T17": ("0000037808-20-000004", 2019, ["not offset in the", "master netting arrangement"]),
 "T18": ("0000046080-20-000028", 2019, ["forward-starting interest rate swap", "forward starting interest rate swap"]),
 "T19": ("0000313143-23-000014", 2022, ["blended fixed interest rate", "additional interest rate swaps"]),
 "T20": ("0000026172-17-000007", 2016, ["settled its", "interest rate swap which had previously converted"]),
}

def load_body(accession):
    """Return (store, raw_text) from the fixture stores."""
    for store in STORES:
        c = sqlite3.connect(store)
        tables = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
        if "cases" in tables:
            row = c.execute("select body_sha256, form from cases where accession=?", (accession,)).fetchone()
            if row:
                blob = c.execute("select compressed_body from body_blobs where body_sha256=?", (row[0],)).fetchone()
                if blob:
                    raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(blob[0])).read()
                    return store, row[1], raw.decode("utf-8", errors="replace")
        if "texts" in tables:
            row = c.execute("select text_zstd from texts where accession=?", (accession,)).fetchone()
            if row:
                raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(row[0])).read()
                return store, None, raw.decode("utf-8", errors="replace")
        c.close()
    return None, None, None

def to_text(raw):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'")
           .replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">"))
    return re.sub(r"\s+", " ", t)

def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“\(])", text)
    return [p.strip() for p in parts if len(p.strip()) > 25]

out = {}
for tid, (acc, fy, anchors) in T.items():
    store, form, raw = load_body(acc)
    rec = {"accession": acc, "fy": fy, "store": store, "form_col": form}
    if raw is None:
        rec["error"] = "accession not in any local fixture store"
        out[tid] = rec
        print(tid, acc, "NOT IN STORES")
        continue
    text = to_text(raw)
    sents = sentences(text)
    rec["n_sentences"] = len(sents)
    hit = None
    for a in anchors:
        for i, s in enumerate(sents):
            if a.lower() in s.lower():
                hit = {"anchor": a, "idx": i, "sentence": s}
                break
        if hit:
            break
    rec["hit"] = hit
    if hit:
        i = hit["idx"]
        rec["context"] = sents[max(0, i - 1): i + 3]
        print(tid, acc, "HIT:", hit["sentence"][:120])
    else:
        print(tid, acc, "body found, no anchor hit; store:", store)
    out[tid] = rec

json.dump(out, open("/home/hatch/workspace/ir99-research/extracted2.json", "w"), indent=1)
