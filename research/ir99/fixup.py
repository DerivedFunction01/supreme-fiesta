import io, json, re, sqlite3
import zstandard
ROOT = "/home/hatch/workspace/derivative-user-lifecycle"
def load(acc):
    for store in [f"{ROOT}/store/pre2001/fixture.sqlite", f"{ROOT}/store/post2001/fixture.sqlite", f"{ROOT}/store/post2001/processed.sqlite"]:
        c = sqlite3.connect(store)
        tables = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
        if "cases" in tables:
            row = c.execute("select body_sha256 from cases where accession=?", (acc,)).fetchone()
            if row:
                blob = c.execute("select compressed_body from body_blobs where body_sha256=?", (row[0],)).fetchone()
                if blob:
                    return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(blob[0])).read().decode("utf-8", "replace")
        if "texts" in tables:
            row = c.execute("select text_zstd from texts where accession=?", (acc,)).fetchone()
            if row:
                return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(row[0])).read().decode("utf-8", "replace")
    return None
def to_text(raw):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    for a, b in [("&nbsp;"," "),("&amp;","&"),("&#39;","'"),("&quot;",'"'),("&#160;"," ")]:
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)
def window(text, needle, width=700):
    i = text.lower().find(needle.lower())
    if i < 0: return None
    return text[max(0, i-200): i+width]
jobs = {
 "T1": ("0000912057-00-011377", "interest rate swaps, to manage"),
 "T1b": ("0000912057-00-011377", "does not currently use"),
 "T14": ("0000737468-10-000010", "commercial loan borrowers"),
 "T17": ("0000037808-20-000004", "not offset in the consolidated balance sheets"),
 "T17b": ("0000037808-20-000004", "subject to master netting"),
 "T20": ("0000026172-17-000007", "settled"),
 "T7": ("0000042888-03-000007", "no transition adjustment"),
}
for k, (acc, needle) in jobs.items():
    raw = load(acc)
    if raw is None:
        print(k, "NO BODY"); continue
    w = window(to_text(raw), needle)
    print("="*20, k, acc, "needle:", needle)
    print(w if w else "NEEDLE NOT FOUND")
