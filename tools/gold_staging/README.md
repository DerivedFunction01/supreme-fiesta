# Gold staging — tracked home

The lane13-gold-stage staging code lives here (re-homed 2026-12-06 from the
scratch staging directory; leg-2 fires run from this tracked home, never
from a scratch directory).

Pinned extractor form: `stage_extract.py`, sha256
727b9775df440007edb111f725ef867354c0c51c60f0ea73e2e6b0317dc1f9e7
(30,703 B) — the acquisition re-route form with the accession-route cure
of 2026-12-07: its resolution leg rides the edgar acquisition system
(engine.submissions record leg, document_acquisition pinned selection,
SecBroker transport) with the period-of-report acceptance rule; the
derivation walk fails a key on a failed governing candidate and accepts
no candidate on an unread cover year. Prior form (the re-route proof
set: run deriv-gold-stage-acqroute-20261206-20261207T033628Z, 16/16
status ok): sha256 eb8201fcf20abf21c0a4ffae109059a02c66c4adada6d46fd14b8944b6f65c08.
Vendored exposure: `pkg.tar.gz` (sha256
50ea2e6bedb82c0196c70cb53ffc930fee83cf08ecc656253814e27d93ff1f2b) with
`pkg-manifest.json`; both ride every fire's uploads. Battery payloads
(ir/fx/cp/cr/eq.json) are copies of the repo `battery/` files. Any change
to the extractor lands here first, with its new sha256 named to the
coordinator in the same act; no fire seals an ad hoc variant.

`fire_leg2.py` installs the batch's keys, reseals job lane13-gold-stage,
verifies the seal, and daemonizes the fire; it refuses to reseal while a
run of the job stands in flight. `keys.json` and `run_id.txt` in this
directory are runtime state, rewritten by each fire.
