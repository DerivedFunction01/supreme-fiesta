"""Convicting and clean fixtures for the ported structure scanners."""

from __future__ import annotations

from pathlib import Path

from tools.scanners.structure import (
    folder_density,
    layers,
    legacy_shims,
    length,
    no_reexport,
    path_discipline,
    tests_tracked_only,
)


def _tree(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def test_layers_convict_an_upward_import(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/foundation/low.py": (
                "import derivative_user.engine.high\n"
            ),
            "derivative_user/engine/high.py": (
                "from derivative_user.foundation import low\n"
                "from ..foundation import low as low2\n"
            ),
        },
    )
    hits = layers.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [
        ("derivative_user/foundation/low.py", "layers")
    ]


def test_length_convicts_over_cap_and_notices_the_band(
    tmp_path: Path,
) -> None:
    over = "\n".join(f"x{i} = {i}" for i in range(801)) + "\n"
    band = "\n".join(f"y{i} = {i}" for i in range(750)) + "\n"
    _tree(tmp_path, {"big.py": over, "mid.py": band, "small.py": "x = 1\n"})
    hits = length.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [("big.py", "file-length")]
    noticed = {rel for rel, _l, _r in length.notices(tmp_path)}
    assert noticed == {"mid.py"}


def test_folder_density_convicts_a_crowded_folder(tmp_path: Path) -> None:
    files = {f"pkg/mod{i:02}.py": "x = 1\n" for i in range(21)}
    files["pkg2/only.py"] = "x = 1\n"
    _tree(tmp_path, files)
    hits = folder_density.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [("pkg", "folder-density")]


def test_legacy_shims_convict_names_and_phrases(tmp_path: Path) -> None:
    phrase = "backward compatibility"
    _tree(
        tmp_path,
        {
            "mod.py": f"# kept for {phrase}\nlegacy = 1\n",
            "ok.py": "current = 1\n",
        },
    )
    hits = legacy_shims.scan(tmp_path)
    assert {rel for rel, _l, _r in hits} == {"mod.py"}
    assert len(hits) >= 2


def test_no_reexport_convicts_a_facade(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/pkg/__init__.py": (
                '"""pkg."""\n\nfrom derivative_user.pkg.mod import thing\n'
            ),
            "derivative_user/pkg/mod.py": "thing = 1\n",
            "derivative_user/clean/__init__.py": '"""clean."""\n',
        },
    )
    hits = no_reexport.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [
        ("derivative_user/pkg/__init__.py", "no-reexport")
    ]


def test_tests_tracked_only_convicts_runtime_paths(tmp_path: Path) -> None:
    runtime = 'P = "va" "r/state.json"\n'
    _tree(
        tmp_path,
        {
            "tests/test_mod.py": runtime,
            "tests/test_paths.py": runtime,
            "derivative_user/mod.py": runtime,
            "tests/test_ok.py": 'P = "data/state.json"\n',
        },
    )
    hits = tests_tracked_only.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [
        ("tests/test_mod.py", "tests-tracked-only")
    ]


def test_path_discipline_convicts_planted_constructions(
    tmp_path: Path,
) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/engine/mod.py": (
                "from pathlib import Path\n\n"
                'DATA = Path(__file__).parent / "data" / "x.json"\n'
                'NAME = "data/x.json"\n'
                "ROOT = Path(__file__).resolve().parents[2]\n"
            ),
            "derivative_user/foundation/paths.py": (
                "from pathlib import Path\n\nROOT = Path(__file__).resolve().parent\n"
            ),
            "check.py": (
                "from pathlib import Path\n\nROOT = Path(__file__).resolve().parent\n"
            ),
        },
    )
    hits = path_discipline.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert "path-discipline/file-chain" in rules
    assert "path-discipline/slash-literal" in rules
    assert "path-discipline/root-climb" in rules
    assert all(rel == "derivative_user/engine/mod.py" for rel, _l, _r in hits)
    noticed = {rel for rel, _l, _r in path_discipline.notices(tmp_path)}
    assert noticed == {"check.py"}


def test_path_discipline_flags_a_stale_exception(tmp_path: Path, monkeypatch) -> None:
    _tree(tmp_path, {"clean.py": "X = 1\n"})
    monkeypatch.setattr(
        path_discipline,
        "EXCEPTIONS",
        ({"path": "clean.py", "kind": "carries no path shape"},),
    )
    hits = path_discipline.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [
        ("clean.py", "path-discipline/stale-exception")
    ]
