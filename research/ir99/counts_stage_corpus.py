#!/usr/bin/env python3
"""Stage the cached corpus on a venue, pin-verified.

Pulls the shards/bodies parts of HF dataset
open-edgar-sec/derivative-corpus-phase3 (public) into the
venue's corpus dir, verifying each file's SHA-256 against the
pin the dataset's own tree carries (the LFS oid) before the
file is accepted. A part that fails its pin is deleted and the
staging exits non-zero — a drifted corpus does not stage.
"""
import hashlib, json, os, sys, urllib.request

DATASET = 'open-edgar-sec/derivative-corpus-phase3'
UA = {'User-Agent': 'derivative-user counts staging research@example.com'}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()

def main(corpus_dir):
    os.makedirs(corpus_dir, exist_ok=True)
    tree = json.loads(get(
        f'https://huggingface.co/api/datasets/{DATASET}/tree/main'
        '?recursive=true'))
    parts = [f for f in tree
             if f['type'] == 'file'
             and f['path'].startswith('shards/bodies-part')
             and f['path'].endswith('.parquet')]
    print(f'{len(parts)} bodies parts to stage', flush=True)
    for f in parts:
        pin = f['lfs']['oid']
        dest = os.path.join(corpus_dir, os.path.basename(f['path']))
        if os.path.exists(dest):
            h = hashlib.sha256(open(dest, 'rb').read()).hexdigest()
            if h == pin:
                print(f'SKIP verified {f["path"]}', flush=True)
                continue
            os.unlink(dest)
        data = get(f'https://huggingface.co/datasets/{DATASET}'
                   f'/resolve/main/{f["path"]}')
        h = hashlib.sha256(data).hexdigest()
        if h != pin:
            print(f'PIN FAIL {f["path"]}: got {h}, pinned {pin}',
                  flush=True)
            sys.exit(2)
        with open(dest, 'wb') as fh:
            fh.write(data)
        print(f'STAGED {f["path"]} {len(data)} bytes pin ok',
              flush=True)
    print('DONE staging', flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
