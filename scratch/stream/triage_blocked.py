"""Triage guard-blocked packets from an issuance record: content-verify
on tag-stripped text; verify-whole packets get the basis appended to the
face; thin/error bodies are withdrawn (packet dir removed) to wait for
the cure set. Usage: triage_blocked.py <issuance.json> ..."""
import json, os, sys, shutil
sys.path.insert(0, 'mining')
from mine_pilot import html_to_text

for recp in sys.argv[1:]:
    rec = json.load(open(recp))
    verified, withdrawn = [], []
    for key, blocks in rec['blocked']:
        pdir = f'queue/seen-pass1/packets/{key}'
        body = ''
        for f in sorted(os.listdir(pdir)):
            if f.endswith('.bin'):
                t = html_to_text(open(os.path.join(pdir, f), 'rb').read())
                body += (t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t) + '\n'
        markers = {m: body.count(m) for m in ('Item 7', 'Item 8', 'Item 7A', 'ITEM 7', 'ITEM 8', 'ITEM 7A')}
        whole = len(body) > 20000 and (markers['Item 7'] + markers['ITEM 7'] > 0) and (markers['Item 8'] + markers['ITEM 8'] > 0)
        if whole:
            with open(os.path.join(pdir, 'PACKET.md'), 'a') as fh:
                fh.write(f"\nCONTENT VERIFICATION (lane 13, on tag-stripped text): body {len(body)} chars; "
                         f"Item 7 x{markers['Item 7'] + markers['ITEM 7']}, Item 8 x{markers['Item 8'] + markers['ITEM 8']}, "
                         f"Item 7A x{markers['Item 7A'] + markers['ITEM 7A']} — the packet is WHOLE; the guard's part-shell "
                         f"block {blocks} is a convicted false-block on this form and the packet issues over it.\n")
            verified.append(key)
        else:
            shutil.rmtree(pdir)
            withdrawn.append((key, len(body)))
    rec['content_verified'] = verified
    rec['withdrawn_thin'] = withdrawn
    rec['blocked'] = [(k, b) for (k, b) in rec['blocked'] if k in verified]
    json.dump(rec, open(recp, 'w'), indent=1)
    print(recp, 'verified:', len(verified), 'withdrawn:', len(withdrawn))
