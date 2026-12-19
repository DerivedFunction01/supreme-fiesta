import io, re, sqlite3
import zstandard
ROOT = "/home/hatch/workspace/derivative-user-lifecycle"
c = sqlite3.connect(f"{ROOT}/store/post2001/fixture.sqlite")
row = c.execute("select body_sha256 from cases where accession='0000026172-17-000007'").fetchone()
blob = c.execute("select compressed_body from body_blobs where body_sha256=?", (row[0],)).fetchone()
raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(blob[0])).read().decode("utf-8", "replace")
t = re.sub(r"(?s)<[^>]+>", " ", raw)
for a, b in [("&nbsp;"," "),("&amp;","&"),("&#39;","'"),("&#160;"," "),("&#32;"," ")]:
    t = t.replace(a, b)
t = re.sub(r"\s+", " ", t)
for m in re.finditer(r"[^.]*(?:interest rate swap|fixed-to-floating|fixed to floating)[^.]*\.", t):
    s = m.group(0).strip()
    if len(s) > 40: print("-", s[:600], "\n")
