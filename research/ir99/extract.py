import glob, json, os, re, sys

BASE = "/home/hatch/workspace/derivative-user-lifecycle/store/filings"

# template -> (accession, fy, distinctive anchor substrings in priority order)
T = {
 "T1": ("0000912057-00-011377", 1999, ["does not currently use derivative"]),
 "T2": ("0000002070-96-000011", 1996, ["interest rate protection"]),
 "T3": ("0000950115-99-000457", 1998, ["interest rate swap related to", "entered into an interest rate swap"]),
 "T4": ("0000002969-99-000034", 1999, ["variable-to-variable", "variable to variable"]),
 "T5": ("0000950134-98-001995", 1997, ["accounted for as hedges", "summary of", "swap agreements are accrued"]),
 "T6": ("0000912057-96-021141", 1996, ["interest rate collar"]),
 "T7": ("0000042888-03-000007", 2002, ["no transition adjustment", "transition adjustment"]),
 "T8": ("0000023194-02-000012", 2001, ["has been designated as a cash flow hedge", "designated as a cash flow hedge"]),
 "T9": ("0000950116-04-001952", 2003, ["rate cap agreements designated", "summarizes the terms and fair values"]),
 "T10": ("0000950116-05-001016", 2004, ["treasury locks", "Treasury locks"]),
 "T11": ("0000891020-03-002804", 2003, ["does not occur", "notional amount of"]),
 "T12": ("0001047469-10-001435", 2009, ["Derivatives Designated as Hedging Instruments", "location and fair value of derivative"]),
 "T13": ("0000897723-11-000023", 2011, ["pays independent swap counterparties", "entered into an interest rate swap with a single counterparty"]),
 "T14": ("0000737468-10-000010", 2009, ["utilizes interest rate swap contracts", "interest rate swap contracts to help"]),
 "T15": ("0000899751-12-000018", 2011, ["has not designated this agreement", "cross currency swap transaction"]),
 "T16": ("0000910606-13-000009", 2012, ["comprised of interest rate swaps designated", "does not use derivatives for trading"]),
 "T17": ("0000037808-20-000004", 2019, ["not offset in the", "master netting arrangements"]),
 "T18": ("0000046080-20-000028", 2019, ["forward-starting interest rate swap", "forward starting interest rate swap"]),
 "T19": ("0000313143-23-000014", 2022, ["blended fixed interest rate", "additional interest rate swaps"]),
 "T20": ("0000026172-17-000007", 2016, ["settled its", "interest rate swap which had previously converted"]),
}

def find_file(accession):
    hits = glob.glob(os.path.join(BASE, "*", accession + ".txt"))
    return hits[0] if hits else None

def sentences(text):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])", text)
    return [p.strip() for p in parts if p.strip()]

out = {}
for tid, (acc, fy, anchors) in T.items():
    f = find_file(acc)
    rec = {"accession": acc, "fy": fy, "file": f}
    if not f:
        rec["error"] = "no plain-text body in store/filings"
        out[tid] = rec
        continue
    text = open(f, encoding="utf-8", errors="replace").read()
    sents = sentences(text)
    rec["n_sentences"] = len(sents)
    found = []
    for a in anchors:
        for i, s in enumerate(sents):
            if a.lower() in s.lower():
                found.append({"anchor": a, "idx": i, "sentence": s})
                break
        if found:
            break
    rec["hit"] = found
    # context: the hit sentence plus neighbours
    if found:
        i = found[0]["idx"]
        rec["context"] = sents[max(0, i-1): i+2]
    out[tid] = rec

print(json.dumps(out, indent=1)[:200])
json.dump(out, open("/home/hatch/workspace/ir99-research/extracted.json", "w"), indent=1)
for tid, rec in out.items():
    h = rec.get("hit") or []
    print(tid, rec["accession"], "FILE" if rec.get("file") else "NOFILE",
          ("HIT: " + h[0]["sentence"][:110]) if h else "no anchor hit")
