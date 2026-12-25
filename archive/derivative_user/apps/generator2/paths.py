"""The one home for generator2 data-tree locations.

Every loader resolves data files through this module; no other module
builds a path into the data tree. Scope and family discovery is
data-driven: folders are walked, never listed in code (plan rule).
"""

from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
DATA_DIR = PACKAGE_DIR / "data"

TEMPLATES_DIR = DATA_DIR / "templates"
TABLES_DIR = DATA_DIR / "tables"
ARRAYS_DIR = DATA_DIR / "arrays"
ENTITIES_DIR = DATA_DIR / "entities"
INTENTS_DIR = DATA_DIR / "intents"
PARADIGMS_DIR = DATA_DIR / "paradigms"
ERAS_DIR = DATA_DIR / "eras"

INSTRUMENTS_DIR = ENTITIES_DIR / "instruments"
PRONOUNCEMENTS_FILE = ENTITIES_DIR / "pronouncements.parquet"
POPULATION_FILE = ENTITIES_DIR / "population.parquet"
UNDERLYINGS_DIR = ENTITIES_DIR / "underlyings"
COMPANIES_DIR = ENTITIES_DIR / "companies"


def dataset_files(root: Path) -> list[Path]:
    """All .parquet datasets under root, sorted — loader indexes are sorted
    by id at load, and file order never leaks into a draw."""
    if not root.is_dir():
        return []
    return sorted(root.rglob("*.parquet"))


def scope_of(path: Path) -> str:
    """Template scope of a file: its folder path under templates/,
    e.g. 'ir' or 'falsepos/wrong-sense'."""
    return path.parent.relative_to(TEMPLATES_DIR).as_posix()


def family_of(path: Path) -> str:
    """Template family id of a file: its stem, e.g. 'positions'."""
    return path.stem
