"""Scanner proofs on constructed specimens.

Forbidden strings are assembled from fragments in the tests, so this
file does not carry the literals the scanners hunt.
"""

from __future__ import annotations

from pathlib import Path

from tools.scanners import run_all
from tools.scanners.content import infra_paths, live_specifics
from tools.scanners.structure import scratch_residue


def _tree(tmp_path: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


def test_clean_tree_passes(tmp_path: Path) -> None:
    root = _tree(tmp_path, {"module.py": "VALUE = 1\n", "doc.md": "# Title\n"})
    assert run_all.run_all(root) == 0


def test_infra_path_flagged(tmp_path: Path) -> None:
    bad = "/" + "ho" + "me" + "/someone/project/file.py"
    root = _tree(tmp_path, {"module.py": f"P = '{bad}'\n"})
    hits = infra_paths.scan(root)
    assert hits and hits[0][2] == "infra-paths"


def test_accession_flagged(tmp_path: Path) -> None:
    accession = "0000320193" + "-23-" + "000106"
    root = _tree(tmp_path, {"doc.md": f"see {accession}\n"})
    hits = live_specifics.scan(root)
    assert hits and hits[0][2] == "live-specifics"


def test_frozen_frame_carry_sanctioned(tmp_path: Path) -> None:
    accession = "0000320193" + "-23-" + "000106"
    root = _tree(
        tmp_path,
        {
            "derivative_user/engine/ir99-frozen-frame-1675.csv": (
                f"1,2020,asu2017,ACTIVE_YE,False,{accession},x\n"
            ),
            "derivative_user/engine/irscore-freeze.json": (
                f'{{"verification": "governing accession {accession}"}}\n'
            ),
            "doc.md": f"see {accession}\n",
        },
    )
    hits = live_specifics.scan(root)
    assert [hit[0] for hit in hits] == ["doc.md"]
    assert live_specifics._SANCTIONED_PATHS == {
        "derivative_user/engine/ir99-frozen-frame-1675.csv",
        "derivative_user/engine/irscore-freeze.json",
        "pkg-manifest.json",
        "docs/CHECKLIST.md",
        "docs/INDEX.md",
        "docs/SPEC.md",
    }


def test_scratch_residue_flagged(tmp_path: Path) -> None:
    root = _tree(tmp_path, {"scratch/notes.md": "draft\n", "run.log": "x\n"})
    hits = scratch_residue.scan(root)
    assert len(hits) == 2
