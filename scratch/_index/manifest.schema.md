# Scratch manifest schema

One JSON object per line in manifest.jsonl, appended at creation.

Fields:
- id: the run-id, <YYYY-MM-DD>-<slug>.
- kind: lane | family | run | shared | inbox | scheme.
- owner: lane-<NN>, a family class, or shared.
- created: YYYY-MM-DD.
- path: path relative to the repo root.
- state: open | promoted | pinned | trimmed.
- pin_until: null, or YYYY-MM-DD with the reason in a note field.
- promotes_to: null, or "<branch>:<path>".
- note: optional free text, generic form.
