#!/usr/bin/env python3
"""Selective staging reader — the formation's named reader.

Pulls ONLY the named selection, never a whole repo:
- the filing catalog's catalog.sqlite (one named file);
- the bodies parts the selection file names — the parts the
  coverage census determined cover the frame's documents,
  from whichever corpus series carries them.

Every file is verified against its pin before acceptance:
bodies parts against the dataset tree's LFS oid, the catalog
against its tree oid. A file that fails its pin is refused and
the staging exits non-zero. The staging writes its own
manifest (selection, pins, sizes) into the corpus dir, so the
staged face is auditable from the venue.

Usage: counts_stage_corpus2.py <corpus_dir> <selection.json>
selection.json: {"bodies": [{"dataset": ..., "path": ...,
"oid": ...}, ...], "catalog_oid": ...}
"""
import hashlib, json, os, sys, urllib.request

UA = {'User-Agent': 'derivative-user counts staging research@example.com'}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as resp:
        return resp.read()

def stage_file(corpus_dir, dataset, path, oid):
    dest = os.path.join(corpus_dir, os.path.basename(path))
    if os.path.exists(dest):
        if hashlib.sha256(open(dest, 'rb').read()).hexdigest() == oid:
            print(f'SKIP verified {path}', flush=True)
            return dest
        os.unlink(dest)
    data = get(f'https://huggingface.co/datasets/{dataset}'
               f'/resolve/main/{path}')
    h = hashlib.sha256(data).hexdigest()
    if h != oid:
        print(f'PIN FAIL {path}: got {h}, pinned {oid}', flush=True)
        sys.exit(2)
    with open(dest, 'wb') as f:
        f.write(data)
    print(f'STAGED {path} {len(data)} bytes pin ok', flush=True)
    return dest

def main(corpus_dir, selection_path):
    os.makedirs(corpus_dir, exist_ok=True)
    sel = json.load(open(selection_path))
    staged = []
    if sel.get('catalog_oid'):
        stage_file(corpus_dir, 'open-edgar-sec/filing-catalog',
                   'catalog.sqlite', sel['catalog_oid'])
        staged.append({'path': 'catalog.sqlite',
                       'oid': sel['catalog_oid']})
    for item in sel['bodies']:
        stage_file(corpus_dir, item['dataset'], item['path'], item['oid'])
        staged.append(item)
    with open(os.path.join(corpus_dir, 'staging-manifest.json'), 'w') as f:
        json.dump({'staged': staged}, f, indent=1)
    print(f'DONE staging: {len(staged)} files', flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
