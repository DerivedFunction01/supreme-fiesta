#!/usr/bin/env python3
"""Commodity-name generator — successor form of the hand-listed vocabulary
intake (pricing/vocabulary-intake.json, lane 14, d285131).

Owner direction (2026-12-01, via the coordinator): the commodity vocabulary
is GENERATED from enumerable universes, never hand-listed. Four sources,
each statable as exhausted:

  A. catalog   — exchange-listed underlyings from the published catalogs,
                 captured in pricing/commodity-catalog-snapshot.json
                 (CME Group slate incl. NYMEX/COMEX/CBOT, ICE Futures
                 U.S./Europe/Endex groups, cross-checked against the
                 closed enumeration at 17 CFR Part 43 App. B).
  B. corpus    — names mined from the fixture body stores: the 1-3 tokens
                 standing before a derivative-type term (futures /
                 forwards / swaps / options / contracts), plus the
                 "<type> on <name>" following form; counted per distinct
                 body. A NOMINATION source (see the generation rule).
  C. register  — the same mining over the register's own text
                 (register/knowns.csv and every deposit's evidence):
                 commodities named in gold filings' own words. Also a
                 NOMINATION source, and corroboration for generated
                 names.
  D. hit-return — the same mining over the snippet/context text stored
                 in lane 02's hit stores; every name it yields is attested
                 in a live EFTS return (EFTS-reachable by construction),
                 with the surfacing query and accession as provenance.
                 Fresh broad-form queries for this source ride lane 02's
                 harvest form; this leg consumes whatever snippet stores
                 exist at run time and reports which carried text.

A name enters the generated set when a membership source attests it:
the catalog lists it, the acct-cik register carries it, or a hit
return surfaces it. The mined sources
(corpus, register) NOMINATE: window mining over raw text is
structurally low-precision (measured at run1: 8,579 corpus candidates
past threshold, and even the corpus x register intersection's head is
function vocabulary — "any", "expected", "management", "exchange"),
so a mined candidate is a nomination for lane 03's mining seat to
verify against filing text, never a generated name; a stoplist arms
race to rescue it would be hand-listing by the back door. Mined
counts corroborate generated names in the artifact. Every name
carries its provenance. The filter is versioned below: function/generic
tokens never form names; a candidate carrying another risk class's head
(interest, currency, credit, equity, ...) is refused as class-foreign;
the standing exclusions hold — bare `oil`, bare `power`, bare `gas`
take no leaves (crude oil / electricity / natural gas composed forms
carry those underlyings).

Composition (standing forms only): name x the five derivative types at
NEAR(15). Single-token names take bare NEAR; multi-word names take the
flat cascade ("<name>" AND <head token> NEAR(15) <type>) — no grouping
parentheses anywhere (the EFTS mechanism rule). Era/persona splits are
priced at transfer, not assumed here.

Re-running against a refreshed snapshot or a grown store yields a diff
against the previous generated artifact (names added / retired), printed
in the run report. The hand list's 17 names are the seed validation:
each is checked against the generated set and a miss is reported as a
named generator gap with its cause, never silently back-filled.

Output: pricing/commodity-names-generated.json (names + composed leaves
in the intake JSON shape). Counts fire at lane 02 in the standing counts
form on the generated set, ungated; lane 13 stages survivors.
"""

import collections
import glob
import io
import json
import re
import sqlite3
import sys
import zlib
from pathlib import Path

import zstandard

ROOT = Path(__file__).resolve().parent.parent
TYPES = ["futures", "forwards", "swaps", "options", "contracts"]
WIDTH = 15
TYPE_SET = set(TYPES) | {"future", "forward", "swap", "option", "contract"}
TOK = re.compile(r"[a-z][a-z\-']+")

# ---- versioned filter (filter-v4) ----
# v4 (run1, as delivered): the acct-cik register (lane 03's re-trace)
# joins the catalogs as a membership source — 372 canonical names.
# v3 changes: generation is membership-only — catalog
# listing or hit-return attestation. The mined legs (corpus, register)
# nominate and corroborate; they never generate. Measured basis: at
# filter-v2 the corpus leg produced 8,579 candidates past threshold
# and the corpus x register intersection's head was function
# vocabulary; window mining's precision is structural, and curing it
# by stoplist would rebuild the hand list under another name.
# v2 changes over v1 (drafts, undelivered): the fixture bodies are
# zstd-compressed (v1's zlib fallback mined compressed byte soup and
# the filter rightly killed it — corpus leg read zero); register-only
# candidates no longer generate (the register's text is lane-authored
# evidence prose, whose meta-vocabulary — "zero no fx", "ye evidence" —
# otherwise floods the set); they are reported as nominations instead.
# Meta, position, currency and calendar tokens are refused outright.
STOP = set(
    "the a an of and or to in on for with as at by from into through during "
    "before after between among under over per via our its their these those "
    "this that such other certain various following related outstanding "
    "designated undesignated derivative derivatives financial commodity "
    "commodities company group corporation inc llc evidence hits hit zero "
    "ye file-wide file xbrl taxonomy item note table register lane accession "
    "deposit deposits census named standing priced attested attesting form "
    "forms line lines account accounts passage passages text words tokens "
    "token count counts leaves leaf december january february march april "
    "may june july august september october november year years ended ending "
    "period quarter month months day days written purchased sold bought "
    "purchase sale issued long short".split()
)
CLASS_FOREIGN = set(
    "interest rate currency currencies foreign credit equity stock share "
    "shares bond bonds treasury index indices loan loans mortgage security "
    "securities debt dollar dollars fund funds emission emissions allowance "
    "allowances yen zloty euro euros franc francs won rupee rupees peso "
    "pesos real rand krona krone sterling yuan renminbi ruble rouble lira "
    "dinar dirham riyal baht ringgit rupiah forint koruna japanese swiss "
    "british canadian australian mexican brazilian".split()
)
EXCLUDED_BARE = {"oil", "power", "gas"}  # composed forms carry them
HAND_LIST_17 = [
    "aluminum", "cattle", "coal", "coffee", "copper", "corn", "cotton",
    "crude oil", "electricity", "gasoline", "gold", "heating oil",
    "natural gas", "propane", "silver", "soybeans", "wheat",
]


def mine_windows(text):
    """Yield candidate names (1-3 tokens) standing in commodity position:
    immediately before a derivative-type term, or after '<type> on'."""
    toks = TOK.findall(re.sub(r"<[^>]+>", " ", text.lower()))
    for i, tok in enumerate(toks):
        if tok in TYPE_SET:
            for L in (1, 2, 3):
                if i >= L:
                    yield " ".join(toks[i - L : i])
            if tok not in ("contracts", "contract") and i + 2 < len(toks) and toks[i + 1] == "on":
                for L in (1, 2):
                    yield " ".join(toks[i + 2 : i + 2 + L])


def clean(name):
    """Apply filter-v2. Returns the canonical name or None (refused)."""
    parts = name.split()
    if any(p in STOP for p in parts):
        return None
    if any(p in CLASS_FOREIGN for p in parts):
        return None
    if any(p in TYPE_SET for p in parts):
        return None
    if name in EXCLUDED_BARE:
        return None
    if len(parts) == 1 and len(parts[0]) < 3:
        return None
    return name


def source_catalog():
    snap = json.loads((ROOT / "pricing/commodity-catalog-snapshot.json").read_text())
    return {u["name"]: u["groups"] for u in snap["underlyings"]}, snap["snapshot"]


def source_corpus():
    counts = collections.defaultdict(set)
    stores = [
        "scratch/regbodies.sqlite", "scratch/stream/seg1.sqlite",
        "scratch/stream/seg2.sqlite", "scratch/stream/seg3.sqlite",
        "store/pre2001/fixture.sqlite",
    ]
    doc = 0
    for rel in stores:
        p = ROOT / rel
        if not p.exists():
            continue
        db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        try:
            for (blob,) in db.execute("SELECT compressed_body FROM body_blobs"):
                doc += 1
                try:
                    text = zstandard.ZstdDecompressor().stream_reader(
                        io.BytesIO(blob)).read().decode("utf-8", "replace")
                except Exception:
                    try:
                        text = zlib.decompress(blob).decode("utf-8", "replace")
                    except Exception:
                        continue
                for name in mine_windows(text):
                    c = clean(name)
                    if c:
                        counts[c].add(doc)
        finally:
            db.close()
    return {k: len(v) for k, v in counts.items() if len(v) >= 2}, doc


def source_register():
    counts = collections.Counter()
    texts = [(ROOT / "register/knowns.csv").read_text(encoding="utf-8", errors="replace")]
    for f in glob.glob(str(ROOT / "queue/seen-pass1/deposits/*.json")):
        texts.append(Path(f).read_text(encoding="utf-8", errors="replace"))
    for text in texts:
        for name in mine_windows(text):
            c = clean(name)
            if c:
                counts[c] += 1
    return {k: v for k, v in counts.items() if v >= 3}


def source_hit_returns():
    """Mine snippet/context text in lane 02's hit stores. Reports which
    stores carried text; metadata-only stores contribute nothing and are
    named as such in the run report."""
    counts = collections.Counter()
    provenance = {}
    stores_seen, stores_with_text = [], []
    files = glob.glob(str(ROOT / "scratch/efts-hits/**/*.json*"), recursive=True) + \
        glob.glob(str(ROOT / "store/efts/**/*.json*"), recursive=True)
    text_keys = ("snippet", "text", "context", "hl", "highlight", "excerpt")
    for f in files:
        stores_seen.append(str(Path(f).relative_to(ROOT)))
        had_text = False
        try:
            lines = Path(f).read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue
        for line in lines[:200000]:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            for k in text_keys:
                v = rec.get(k)
                if isinstance(v, str) and len(v) > 20:
                    had_text = True
                    for name in mine_windows(v):
                        c = clean(name)
                        if c:
                            counts[c] += 1
                            provenance.setdefault(c, {
                                "query": rec.get("leaf") or rec.get("query"),
                                "accession": rec.get("adsh") or rec.get("accession"),
                            })
        if had_text:
            stores_with_text.append(str(Path(f).relative_to(ROOT)))
    return dict(counts), provenance, stores_seen, stores_with_text


def compose(names, run_id):
    leaves = []
    for name in sorted(names):
        # Standing intake exclusions: bare oil / bare power / bare gas
        # take no leaves (EFTS token noise); their composed forms
        # (crude oil, electricity, natural gas) carry the underlyings.
        # The names stand in the generated set, marked; the exclusion
        # binds composition only.
        if name in ("oil", "gas", "power"):
            continue
        slug = name.replace(" ", "_")
        for t in TYPES:
            if " " in name:
                head = name.split()[-1]
                q = f'"{name}" AND {head} NEAR({WIDTH}) {t}'
            else:
                q = f"{name} NEAR({WIDTH}) {t}"
            leaves.append({
                "id": f"cp.gen_{slug}_near_{t}", "class": "cp", "kind": "near",
                "query": q, "source": f"commodity-generator-{run_id}", "role": "evidence",
            })
    return leaves


def main():
    run_id = sys.argv[1] if len(sys.argv) > 1 else "run1"
    catalog, snap_id = source_catalog()
    corpus, n_bodies = source_corpus()
    register = source_register()
    hits, hit_prov, hit_seen, hit_text = source_hit_returns()

    # Generation rule (filter-v4): membership sources generate — the
    # catalog lists the name, the acct-cik register carries it, or a
    # hit return surfaces it. Mined counts
    # (corpus bodies, register occurrences) corroborate generated names
    # and otherwise stand as nominations for lane 03's mining seat to
    # verify against filing text; nominations compose no leaves.
    names = {}
    for n, groups in catalog.items():
        names.setdefault(n, {})["catalog"] = {"snapshot": snap_id, "groups": groups}
    for n, c in hits.items():
        names.setdefault(n, {})["hit_return"] = {"returns": c, **hit_prov.get(n, {})}
    acctcik = {}
    try:
        reg_doc = json.loads((ROOT / "mining/acct-cik-commodity-names.json").read_text())
        for e in reg_doc["names"]:
            acctcik[e["name"].lower()] = {"category": e.get("category"),
                                          "source": e.get("source")}
    except FileNotFoundError:
        pass
    for n, prov in acctcik.items():
        names.setdefault(n, {})["acct_cik"] = prov
    nominations = []
    mined = set(corpus) | set(register)
    for n in sorted(mined):
        entry = {"name": n}
        if n in corpus:
            entry["corpus_docs"] = corpus[n]
        if n in register:
            entry["register_occ"] = register[n]
        if n in names:
            for k, v in entry.items():
                if k != "name":
                    names[n][k] = v
        else:
            nominations.append(entry)
    nominations.sort(key=lambda e: (-e.get("corpus_docs", 0), -e.get("register_occ", 0)))
    for n in names:
        srcs = names[n]
        names[n]["stratum"] = (
            "catalog+hit-return" if "catalog" in srcs and "hit_return" in srcs
            else "catalog" if "catalog" in srcs
            else "hit-return" if "hit_return" in srcs
            else "acct-cik" if "acct_cik" in srcs
            else "mined"
        )
        if n in ("oil", "gas", "power"):
            names[n]["excluded_at_composition"] = (
                "standing intake exclusion: bare oil/gas/power take no "
                "leaves; composed forms carry the underlyings")

    leaves = compose(names.keys(), run_id)
    out = {
        "generator": "pricing/commodity_name_generator.py (filter-v4)",
        "run": run_id,
        "sources": {
            "catalog_snapshot": snap_id,
            "acct_cik_register": "mining/acct-cik-commodity-names.json (lane 03 re-trace)",
            "corpus_bodies": n_bodies,
            "hit_stores_seen": hit_seen,
            "hit_stores_with_text": hit_text,
        },
        "names": [{"name": n, **names[n]} for n in sorted(names)],
        "nominations": nominations,
        "leaves": leaves,
    }
    out_path = ROOT / "pricing/commodity-names-generated.json"
    prev = None
    if out_path.exists():
        prev = {x["name"] for x in json.loads(out_path.read_text())["names"]}
    out_path.write_text(json.dumps(out, indent=1))

    print(f"run {run_id}: {len(names)} names, {len(leaves)} leaves, "
          f"{len(nominations)} mined nominations (corpus/register, unverified)")
    print(f"  catalog {len(catalog)} | acct-cik {len(acctcik)} | corpus-mined {len(corpus)} (>=2 of {n_bodies} bodies) "
          f"| register {len(register)} | hit-return {len(hits)} "
          f"(text-bearing stores: {len(hit_text)} of {len(hit_seen)})")
    gaps = [h for h in HAND_LIST_17 if h not in names]
    print(f"  hand-list validation: {17 - len(gaps)}/17 produced; gaps: {gaps}")
    if prev is not None:
        print(f"  diff vs previous run: +{sorted(set(names) - prev)} -{sorted(prev - set(names))}")
    for n in sorted(names):
        print(f"  {n:20s} {names[n]['stratum']:18s} { {k: (v if not isinstance(v, dict) else '...') for k, v in names[n].items() if k != 'stratum'} }")


if __name__ == "__main__":
    main()
