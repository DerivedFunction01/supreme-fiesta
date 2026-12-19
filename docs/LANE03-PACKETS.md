# Lane-03 local-stack packet binaries: archive home

The lane-03/a5-docform-cure local stack's tree differs from the squashed
origin branch (213c0af9e) by exactly two queue packet binaries. Both exceed
GitHub's 100 MB per-file limit (GH001), so they cannot land in this repo in
any branch form. Under the archive-first ruling their home is the HF bucket
`open-edgar-sec/derivatives-bridge`:

- `lane03-packets/1348952_2014/primary.bin` — 434,097,964 bytes — sha256 57c853195dc662c195a830edffc4c85b3a3e8e771f5cd2948785e4c1435230c1
- `lane03-packets/1528059_2017/primary.bin` — 126,309,729 bytes — sha256 ef66efce2a9ee65af897e1a6aaab85b545ebeefb60a89c4089e7c4adabe16c20

Bucket listing verified at landing (sizes match the local files). The local
stack's remaining tree substance is the squash commit's tree, already on
origin at lane-03/a5-docform-cure.
