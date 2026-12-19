#!/usr/bin/env python3
"""Counts-face audit (census B4): CHECKLIST 10.23 / 10.24 / 10.25
over a counted input and its stored faces. Genericized: paths by
argv, no workspace binding.

- 10.24 metadata-as-pattern: a counted phrase whose text is a
  battery metadata token (a provenance/family/backing label) —
  the counts-layer D-C defect form.
- 10.23 context vocabulary: a class-list entry whose family
  marks it as context/policy vocabulary rather than a class
  phrase (context terms counted as class evidence).
- 10.25 the rule travels with the count: every stored face
  named on argv must carry the decision rule on its face.

Usage: counts_face_audit.py <counts-input.json> <face.json>...
Exit 0 clean, 2 findings.
"""
import json
import sys

META_TOKENS = {"loose", "strict", "core", "extension", "completion",
               "specific", "backing", "provenance", "family", "class"}


def main():
    inp = json.load(open(sys.argv[1]))
    findings = []
    phrases = inp.get("class_phrases", [])
    for e in phrases:
        text = (e.get("phrase") or "").strip().lower()
        if text in META_TOKENS:
            findings.append(f"10.24 metadata-as-pattern: {e}")
        fam = (e.get("family") or "").lower()
        if "context" in fam and e.get("class") not in (None, "general"):
            findings.append(f"10.23 context vocabulary in class "
                            f"{e.get('class')}: {e}")
    for path in sys.argv[2:]:
        face = json.load(open(path))
        blob = json.dumps(face).lower()
        if "≥20" not in blob and ">= 20" not in blob and '"rule"' not in blob:
            findings.append(f"10.25 face carries no decision rule: {path}")
    print(f"counts-face audit: {len(phrases)} class phrases, "
          f"{len(findings)} findings")
    for f in findings:
        print(" -", f)
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
