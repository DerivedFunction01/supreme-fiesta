"""The single home for the tree root and paths derived from it.
The root is the nearest ancestor holding pyproject.toml, the only
marker required. RootPaths exposes derived paths as properties, so
consumers name what they need instead of assembling paths.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

_MARKERS = ("pyproject.toml",)


def find_root(start: Path | None = None) -> Path:
    """The tree root above start (default: this file), by marker."""
    current = (start or Path(__file__).resolve()).resolve()
    for candidate in (current, *current.parents):
        if all((candidate / marker).is_file() for marker in _MARKERS):
            return candidate
    raise RuntimeError(f"no tree root with markers {_MARKERS} above {current}")


@dataclass(frozen=True, slots=True)
class RootPaths:
    root: Path

    @classmethod
    def discover(cls, start: Path | None = None) -> RootPaths:
        return cls(root=find_root(start))

    @property
    def var_dir(self) -> Path:
        """Untracked mutable state (databases, ledgers, pins)."""
        return self.root / "var"

    @property
    def llm_db(self) -> Path:
        return self.var_dir / "llm" / "llm.db"

    @property
    def fixtures_pin(self) -> Path:
        return self.var_dir / "fixtures.pin"

    def snapshots_root(self, name: str) -> Path:
        """The DAG snapshots root for a named store."""
        return self.var_dir / "stores" / name

    @property
    def edgar_pkg_archive(self) -> Path:
        """The vendored edgar exposure archive, at the root."""
        return self.root / "pkg.tar.gz"

    @property
    def edgar_pkg_manifest(self) -> Path:
        """The vendored edgar exposure manifest, at the root."""
        return self.root / "pkg-manifest.json"

    @property
    def edgar_pkg_dir(self) -> Path:
        """The vendored edgar extraction root, under var/."""
        return self.var_dir / "edgar-pkg"
