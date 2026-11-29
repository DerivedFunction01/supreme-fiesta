#!/usr/bin/env python3
"""Assemble the decision-stage system prompt from register/RULES.md.

The register is the one home for the binding rules; this script extracts the
blocks fenced as ```prompt under the skeleton section, R-A1, and R-D1..R-D8
(in id order) and concatenates them into the system prompt the decision stage
runs. No prompt-shaped text lives outside RULES.md.

Usage: python3 register/assemble_prompt.py [out-path]
Default out-path: scratch/stream/bakeoff/fixed/system-assembled.txt
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "register" / "RULES.md"
DEFAULT_OUT = ROOT / "scratch" / "stream" / "bakeoff" / "fixed" / "system-assembled.txt"


def prompt_blocks(text: str) -> dict[str, str]:
    """Map each '### R-…' / '## Prompt skeleton' heading to its ```prompt block."""
    blocks: dict[str, str] = {}
    current: str | None = None
    for part in re.split(r"(?m)^(#{2,3} .*)$", text):
        m = re.match(r"#{2,3} .*?(R-[ADBS]\d+|Prompt skeleton)", part)
        if part.startswith("#"):
            current = m.group(1) if m else None
            continue
        if current and "```prompt" in part:
            block = part.split("```prompt", 1)[1].split("```", 1)[0].strip("\n")
            blocks[current] = block
            current = None
    return blocks


def main() -> int:
    blocks = prompt_blocks(RULES.read_text())
    need = ["Prompt skeleton", "R-A1"] + [f"R-D{i}" for i in range(1, 9)]
    missing = [k for k in need if k not in blocks]
    if missing:
        print(f"RULES.md is missing prompt blocks for: {missing}", file=sys.stderr)
        return 1
    rules = "\n".join(blocks[f"R-D{i}"] for i in range(1, 9))
    text = (blocks["Prompt skeleton"] + "\n\n" + blocks["R-A1"] + "\n\n"
            + "Decision rules (binding, apply in order):\n" + rules + "\n")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out.write_text(text)
    print(f"assembled {out} from RULES.md: skeleton + R-A1 + R-D1..R-D8 "
          f"({len(text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
