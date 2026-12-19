#!/usr/bin/env python3
"""Re-drive the residue leg's 25 live failures until counted.

Same route as the cured residue runner (submissions map with
the dashed accession, bundle fallback by <TYPE>), plus two
further legs the first pass did not carry: the accession
directory index (every file in the filing directory, the
frame form's document picked from it) and retries with
backoff on transient errors. A key leaves the failed state
only as a counted row; the output names any key that still
stands uncounted with its last error.
"""
import csv, json, re, sys, time, urllib.request

sys.path.insert(0, '/home/hatch/workspace/ir99-research')
from counts_counter import Matcher
from accession_form import dashed, dashless

UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"',
       '&#39;': "'", '&nbsp;': ' '}


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')


def submissions_map(cik):
    out = {}
    data = json.loads(fetch(
        f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))

    def absorb(block):
        for a, d in zip(block.get('accessionNumber', []),
                        block.get('primaryDocument', [])):
            if d:
                out[a] = d
    absorb(data['filings']['recent'])
    for extra in data['filings'].get('files', []):
        try:
            absorb(json.loads(fetch(
                f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                f"{extra['name']}")))
        except Exception:
            pass
    return out


def resolve(row, smap):
    cik = int(row['cik'])
    acc = dashed(row['accession'])
    acc_nd = dashless(acc)
    doc = row['document'].split(' (')[0].strip()
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc_nd}"
    errs = []
    if '.' in doc:
        try:
            return fetch(f"{base}/{doc}")
        except Exception as e:
            # a segment name (0001.txt) or a stale filename is
            # not a standalone file — fall through to the map
            errs.append(f'direct: {e}')
    primary = smap.get(acc)
    if primary:
        try:
            return fetch(f"{base}/{primary}")
        except Exception as e:
            errs.append(f'primary: {e}')
    # bundle fallback, select by <TYPE>
    try:
        bundle = fetch(f"{base}/{acc}.txt")
        for part in re.split(r'<DOCUMENT>', bundle)[1:]:
            m = re.search(r'<TYPE>([^\n<]+)', part)
            if m and m.group(1).strip().upper() == doc.strip().upper():
                return part
        return bundle
    except Exception as e:
        errs.append(f'bundle: {e}')
    # directory index fallback: pick by form type / largest text
    idx = json.loads(fetch(f"{base}/index.json"))
    items = idx['directory']['item']
    texts = [i for i in items
             if i['name'].lower().endswith(('.txt', '.htm', '.html'))]
    if not texts:
        raise RuntimeError(f'no text file in directory; {errs}')
    def _size(i):
        try:
            return int(i.get('size') or 0)
        except ValueError:
            return 0
    texts.sort(key=_size, reverse=True)
    return fetch(f"{base}/{texts[0]['name']}")


DEFECT_KEYS = {'1143921_2014', '1357231_2014', '1470795_2014'}
BRIDGE_FIX = {'1062438_2014': '0001104659-14-086407'}


def main():
    failed = [k for k in json.load(open(
        '/home/hatch/workspace/ir99-research/'
        'counts-merged-full-decisions-20261214.json'))['failed_live_keys']
        if k not in DEFECT_KEYS]
    if len(sys.argv) > 1:  # mop-up: only the named keys
        failed = json.load(open(sys.argv[1]))
    frame = {}
    for row in csv.DictReader(open(
            '/home/hatch/workspace/ir99-research/'
            'counts-residue-frame-20261214.csv')):
        frame[f"{row['cik']}_{row['fiscal_year']}"] = row
    for k, acc in BRIDGE_FIX.items():
        frame[k]['accession'] = acc
    matcher = Matcher('/home/hatch/workspace/ir99-research/'
                      'counts-input-20261214.json')
    docs, still = {}, {}
    if len(sys.argv) > 1:  # seed from the prior pass's output
        prior = json.load(open('/home/hatch/workspace/ir99-research/'
                               'counts-redrive-25-20261215.json'))
        docs.update(prior['docs'])
    maps = {}
    for key in failed:
        row = frame[key]
        cik = int(row['cik'])
        last = None
        for attempt in range(4):
            try:
                if cik not in maps:
                    maps[cik] = submissions_map(cik)
                    time.sleep(0.15)
                raw = resolve(row, maps[cik])
                t = TAG.sub(' ', raw)
                for k, v in ENT.items():
                    t = t.replace(k, v)
                docs[key] = {f"{a}|{b}": n for (a, b), n
                             in matcher.count_document(t).items()}
                last = None
                break
            except Exception as e:
                last = f'{type(e).__name__}: {e}'
                time.sleep(2 * (attempt + 1))
        if last:
            still[key] = last
        print(f"{key}: {'COUNTED' if key in docs else 'STILL ' + str(last)}",
              flush=True)
        json.dump({'docs': docs, 'still_failed': still},
                  open('/home/hatch/workspace/ir99-research/'
                       'counts-redrive-25-20261215.json', 'w'))
        time.sleep(0.15)
    print(f"counted {len(docs)}/{len(failed)}; still {len(still)}")


if __name__ == '__main__':
    main()
