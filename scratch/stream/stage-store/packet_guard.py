#!/usr/bin/env python3
"""Document-role cross-check at packet construction (commission, 2026-11-29).
Role/type come from the capture record (index-manifest docs[] or the shard
candidates header) — never inferred from body text. The cleaned-cover-zone
signal is a mismatch ALARM only. A mismatch, an exhibit slot packeted as the
filing body, or a shell primary (no form cover, no Items) BLOCKS issuance
and names itself, in place of a packet that caps at UNRESOLVED."""
import json, re
from pathlib import Path
ROOT = Path('/home/hatch/workspace/derivative-user-lifecycle')
EXHIBIT_MARK = re.compile(r'\bEXHIBIT\b|\bEX-\d|\bExhibit\s+\d', re.I)
FORM_MARK = re.compile(r'FORM\s+10-K|SECURITIES AND EXCHANGE COMMISSION|For the fiscal year ended|Commission file number', re.I)
PARTII_MARK = re.compile(r'^\s*ITEM\s+(7A|7|8)\b|^\s*Item\s+(7A|7|8)[\.:]\s+[A-Z]|ITEM\s+(7A|7|8)\.\s+(MANAGEMENT|QUANTITATIVE|FINANCIAL STATEMENTS)', re.I | re.M)
STMT_MARK = re.compile(r'CONSOLIDATED (BALANCE SHEETS|STATEMENTS)|NOTES TO[^\n]{0,40}FINANCIAL STATEMENTS|STATEMENTS OF (OPERATIONS|INCOME|EARNINGS)', re.I)
INDEX_CTX = re.compile(r'Exhibit|filed as part|See Note|Original (Filing|Report)|incorporated by reference', re.I)
# Contents-listing exclusion (priced at lane 02, identity-signals supplement 2,
# 2026-11-29): a statements-surface match on a contents-listing line — the
# filing's own statements index ("Consolidated Balance Sheets as of ... F-3",
# numbered contents entries) — is index text, not statements surface. Lane
# 02's form let 3 of 9 shells pass on exactly these lines.
CONTENTS_LINE = re.compile(r'(F-\d+|\bpage\s+\d+|\.{3,}\s*\d+)\s*$|^\s*\d+\.\d+\s+[A-Z]', re.I)
SOLELY_MARK = re.compile(r'filed solely|solely to|being filed solely', re.I)
# Delegating-primary leg MEASURED AND NOT BUILT (2026-11-29, lane 07's three
# specimens 1000230_2004 / 1004980_2003 / 1061069_2008): every body-text form
# prices identically on the specimens and on genuine full bodies (97349_1999,
# 9342_2000 carry the same designation + Part II incorporation signature and
# full statements surface; 1061069 carries no designation phrase at all).
# Incorporation language cannot price document-set completeness from body
# text — the rejected alarm's result, re-measured on the new specimens. The
# class stays with the reader's UNRESOLVED-at-partial discipline + the
# capture route, which held in all specimens (no false verdict issued).

def declared_type(cik, fy, accession):
    man = ROOT / 'store' / 'filings' / f'{cik}-fy{fy}' / 'index-manifest.json'
    if man.exists():
        d = json.loads(man.read_text())
        for doc in d.get('docs', []):
            if doc.get('role') == 'primary':
                return doc.get('document_type', ''), doc.get('role', '')
    for i in range(0, 8):
        cm = ROOT / f'scratch/stream/shard{i}' / f'{cik}_{fy}' / 'candidates.md'
        if cm.exists():
            head = cm.read_text(errors='replace')[:400]
            m = re.search(r'\b(10-K405|10-K/A|10-K|10KSB|20-F)\b', head)
            if m: return m.group(1), 'primary'
    return '', ''

def check(cik, fy, accession, body):
    dtype, role = declared_type(cik, fy, accession)
    head_zone = body[:1500]
    exhibit_cover = bool(EXHIBIT_MARK.search(head_zone))
    form_cover = bool(FORM_MARK.search(head_zone))
    has_partii = bool(PARTII_MARK.search(body))
    stmt_content = False
    for m in STMT_MARK.finditer(body):
        line = body[body.rfind('\n', 0, m.start())+1:body.find('\n', m.end())]
        if CONTENTS_LINE.search(line):
            continue
        if not INDEX_CTX.search(body[max(0, m.start()-120):m.start()+120]):
            stmt_content = True; break
    has_items, has_stmts = has_partii, stmt_content
    alarms, blocks = [], []
    if SOLELY_MARK.search(body[:3000]):
        alarms.append('amendment-purpose signal in the cover zone (solely-to refile language)')
    if exhibit_cover and not form_cover:
        alarms.append('cover-zone: exhibit cover markers, no form cover')
        if dtype and not dtype.upper().startswith('EX'):
            blocks.append(f'cover/type mismatch: exhibit cover on a body declared {dtype}')
    if role and role != 'primary':
        blocks.append(f'role mismatch: packeted body slot is {role}, not primary')
    if dtype.upper().startswith('EX'):
        blocks.append(f'declared type {dtype} is an exhibit slot, packeted as the filing body')
    part34 = bool(re.search(r'\bPART\s+(III|IV)\b', body, re.I))
    if not has_items and not has_stmts:
        kind = f'shell primary (declared {dtype or "undeclared"})' if '/A' not in dtype.upper() else f'amendment shell (declared {dtype})'
        blocks.append(f'{kind}: no Part II headings and no financial-statements surface in the body')
    elif not has_items and int(fy) >= 2001 and '/A' in dtype.upper():
        blocks.append(f'amendment shell (declared {dtype}): no Part II headings — statements fragments inside exhibits do not make the candidate unit')
    elif not has_items and int(fy) >= 2001 and part34:
        blocks.append('partial-part shell: Part III/IV structure present, Part II absent — the packeted document is a partial part, not the filing unit')
    # era boundary: the Part-II-heading legs bind on EDGAR-era bodies (FY2001+);
    # pre-2001 bodies predate the universal modern form (97854 FY1996 carries
    # Part III/IV markers and real content with no modern Item 7/8 heading) —
    # there only the no-content leg above blocks.
    return {'declared_type': dtype, 'role': role, 'alarms': alarms, 'blocks': blocks}

if __name__ == '__main__':
    pk = ROOT / 'queue/seen-pass1/packets'
    known_shells = {'1007019_2012','1137789_2010','1309402_2010','1393726_2009','811830_2010','96869_2012','712534_2010','1051627_2007','1327978_2007'}
    blocked, alarmed, clean = [], [], 0
    for d in sorted(pk.iterdir()):
        if not d.is_dir(): continue
        t = (d / 'packet.txt').read_text(errors='replace')
        hdr, _, body = t.partition('\n\n')
        m = re.search(r'accession (\S+)', hdr)
        cik, fy = d.name.rsplit('_', 1)
        r = check(cik, fy, m.group(1) if m else '', body)
        if r['blocks']: blocked.append((d.name, r['blocks']))
        elif r['alarms']: alarmed.append((d.name, r['alarms']))
        else: clean += 1
    print(f'packets: {clean + len(blocked) + len(alarmed)} | clean {clean} | alarm-only {len(alarmed)} | BLOCKED {len(blocked)}')
    for n, b in blocked: print(' BLOCK', n, b)
    caught = known_shells & {n for n, _ in blocked}
    print(f'known shells caught: {len(caught)} of {len(known_shells)}; missed: {sorted(known_shells - caught)}')
