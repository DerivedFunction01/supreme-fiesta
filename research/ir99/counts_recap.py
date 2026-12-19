"""Re-capture leg for the 170 corpus-null rows: fetch each
filing from its filing-catalog archive_url and count it.
One fetch per accession; a shared accession's counts serve
every key it carries. Bundle fetches select the segment
whose <TYPE> matches the catalog form. Output is written
after every accession (recap-counts.json)."""
import json, os, re, sys, time, urllib.request
BASE = os.environ.get('RECAP_BASE') or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from counts_counter import Matcher

UA = {'User-Agent': 'derivative-user counts research research@example.com'}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as resp:
        return resp.read().decode('utf-8', 'replace')


def segment(text, form):
    if '<DOCUMENT>' not in text:
        return text
    parts = text.split('<DOCUMENT>')
    best, best_len = None, -1
    for p in parts[1:]:
        m = re.search(r'<TYPE>([^\n<]+)', p)
        typ = m.group(1).strip() if m else ''
        body = p.split('</DOCUMENT>')[0]
        if typ == form or typ.startswith(form):
            return body
        if len(body) > best_len:
            best, best_len = body, len(body)
    return best if best is not None else text


def main():
    targets = json.load(open(f'{BASE}/recapture-selected-20261215.json'))
    matcher = Matcher(f'{BASE}/counts-input-20261214.json')
    docs, failed = {}, {}
    for t in targets:
        acc = t['accession_dashless']
        try:
            text = segment(fetch(t['archive_url']), t['form'])
            counts = {}
            for k, v in matcher.count_document(text).items():
                if v:
                    counts['|'.join(k) if isinstance(k, tuple) else k] = v
            for key in t['keys']:
                docs[key] = counts
            print(f"{acc}: COUNTED for {t['keys']}", flush=True)
        except Exception as e:
            failed[acc] = f'{type(e).__name__}: {e}'[:160]
            print(f"{acc}: FAILED {failed[acc]}", flush=True)
        json.dump({'docs': docs, 'failed': failed},
                  open(f'{BASE}/recap-counts.json', 'w'))
        time.sleep(0.15)
    print(f"counted keys {len(docs)}/{sum(len(t['keys']) for t in targets)}; "
          f"failed accessions {len(failed)}")


if __name__ == '__main__':
    main()
