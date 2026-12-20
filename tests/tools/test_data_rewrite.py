"""Data-rewrite proofs on fictional Parquet stock in throwaway repos.
Every test builds its own git repository in a temp dir; no test
touches a real branch, and the Parquet files are opaque bytes.
"""

from __future__ import annotations

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.data_rewrite import (
    DataRewriteError,
    blob_at,
    derive_changed_paths,
    main,
    path_blob_census,
    push_branch,
    rewrite_branch,
)

DATA = "stock/positions.parquet"
OTHER = "stock/other.parquet"
CODE = "module.py"


def git(repo: Path, *args: str, data: bytes | None = None) -> str:
    out = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        input=data,
        check=True,
    )
    return out.stdout.decode().strip()


class RepoFixture(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-b", "main")
        git(self.repo, "config", "user.name", "Fixture Builder")
        git(self.repo, "config", "user.email", "fixture@example.invalid")
        git(self.repo, "config", "commit.gpgsign", "false")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, content: bytes) -> None:
        target = self.repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def commit(self, message: str) -> str:
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", message)
        return git(self.repo, "rev-parse", "HEAD")

    def plant_history(self) -> list[str]:
        """Five commits: the data file changes three times."""
        self.write(DATA, b"positions-v1")
        self.write(CODE, b"code-v1")
        c1 = self.commit("plant stock and code")
        self.write(DATA, b"positions-v2")
        c2 = self.commit("revise positions")
        self.write(CODE, b"code-v2")
        c3 = self.commit("revise code only")
        self.write(OTHER, b"other-v1")
        c4 = self.commit("add a second stock file")
        self.write(DATA, b"positions-v3")
        c5 = self.commit("revise positions again")
        return [c1, c2, c3, c4, c5]


class RewriteTest(RepoFixture):
    def test_prior_blobs_removed_tip_tree_identical(self) -> None:
        commits = self.plant_history()
        old_tip = commits[-1]
        tip_tree_before = git(self.repo, "rev-parse", f"{old_tip}^{{tree}}")
        census_before = path_blob_census(self.repo, "main", DATA)
        self.assertEqual(len(census_before), 3)

        report = rewrite_branch(self.repo, "main", [DATA])

        self.assertTrue(report.rewritten)
        self.assertEqual(report.commits_scanned, 5)
        self.assertEqual(report.prior_blobs_removed[DATA], 2)
        tip_tree_after = git(self.repo, "rev-parse", f"{report.new_tip}^{{tree}}")
        self.assertEqual(tip_tree_after, tip_tree_before)
        census_after = path_blob_census(self.repo, "main", DATA)
        tip_blob = blob_at(self.repo, report.new_tip, DATA)
        self.assertEqual(list(census_after), [tip_blob])
        for blob in census_before:
            if blob != tip_blob:
                self.assertNotIn(blob, census_after)
        # the path stands only at the tip commit
        self.assertEqual(census_after[tip_blob], [report.new_tip])
        # the untouched stock file keeps every version in place
        other_census = path_blob_census(self.repo, "main", OTHER)
        self.assertEqual(len(other_census), 1)
        # code history is preserved commit-for-commit in content
        code_blobs = path_blob_census(self.repo, "main", CODE)
        self.assertEqual(len(code_blobs), 2)
        subjects = git(
            self.repo, "log", "--format=%s", "--reverse", "main"
        ).splitlines()
        self.assertEqual(
            subjects,
            [
                "plant stock and code",
                "revise positions",
                "revise code only",
                "add a second stock file",
                "revise positions again",
            ],
        )
        # the backup ref records the pre-rewrite tip
        self.assertIsNotNone(report.backup_ref)
        backed = git(self.repo, "rev-parse", report.backup_ref)
        self.assertEqual(backed, old_tip)

    def test_dry_run_writes_nothing(self) -> None:
        commits = self.plant_history()
        report = rewrite_branch(self.repo, "main", [DATA], dry_run=True)
        self.assertFalse(report.rewritten)
        self.assertEqual(report.prior_blobs_removed[DATA], 2)
        self.assertIsNone(report.backup_ref)
        self.assertEqual(git(self.repo, "rev-parse", "main"), commits[-1])
        refs = git(self.repo, "for-each-ref", "--format=%(refname)")
        self.assertNotIn("data-rewrite", refs)

    def test_noop_when_path_only_at_tip(self) -> None:
        self.write(CODE, b"code-v1")
        self.commit("code only")
        self.write(DATA, b"positions-v1")
        tip = self.commit("add stock at the tip")
        report = rewrite_branch(self.repo, "main", [DATA])
        self.assertFalse(report.rewritten)
        self.assertEqual(report.new_tip, tip)
        self.assertEqual(git(self.repo, "rev-parse", "main"), tip)

    def test_merge_parents_preserved(self) -> None:
        self.write(DATA, b"positions-v1")
        self.write(CODE, b"code-v1")
        self.commit("base")
        git(self.repo, "checkout", "-b", "side")
        self.write(CODE, b"code-side")
        self.commit("side work")
        git(self.repo, "checkout", "main")
        self.write(DATA, b"positions-v2")
        self.commit("main revises positions")
        git(self.repo, "merge", "-q", "--no-ff", "side", "-m", "merge side")
        self.write(DATA, b"positions-v3")
        tip = self.commit("tip revises positions")
        tip_tree = git(self.repo, "rev-parse", f"{tip}^{{tree}}")

        report = rewrite_branch(self.repo, "main", [DATA])

        self.assertTrue(report.rewritten)
        new_tip_tree = git(self.repo, "rev-parse", f"{report.new_tip}^{{tree}}")
        self.assertEqual(new_tip_tree, tip_tree)
        merges = git(
            self.repo, "rev-list", "--merges", "--parents", "main"
        ).splitlines()
        self.assertEqual(len(merges), 1)
        self.assertEqual(len(merges[0].split()), 3)
        census = path_blob_census(self.repo, "main", DATA)
        self.assertEqual(list(census), [blob_at(self.repo, "main", DATA)])


class DerivationTest(RepoFixture):
    def test_range_derivation_picks_parquet_only(self) -> None:
        self.write(DATA, b"positions-v1")
        self.write(CODE, b"code-v1")
        base = self.commit("base")
        self.write(DATA, b"positions-v2")
        self.write(CODE, b"code-v2")
        self.write(OTHER, b"other-v1")
        tip = self.commit("mixed change")
        derived = derive_changed_paths(self.repo, base, tip)
        self.assertEqual(derived, sorted([DATA, OTHER]))


class RefusalTest(RepoFixture):
    def test_refuses_dirty_tree(self) -> None:
        self.plant_history()
        self.write(DATA, b"uncommitted change")
        with self.assertRaises(DataRewriteError):
            rewrite_branch(self.repo, "main", [DATA])

    def test_refuses_unnamed_branch(self) -> None:
        self.plant_history()
        with self.assertRaises(DataRewriteError):
            rewrite_branch(self.repo, "", [DATA])

    def test_refuses_empty_paths(self) -> None:
        self.plant_history()
        with self.assertRaises(DataRewriteError):
            rewrite_branch(self.repo, "main", [])

    def test_refuses_non_parquet_path(self) -> None:
        self.plant_history()
        with self.assertRaises(DataRewriteError):
            rewrite_branch(self.repo, "main", [CODE])

    def test_refuses_missing_branch(self) -> None:
        self.plant_history()
        with self.assertRaises(DataRewriteError):
            rewrite_branch(self.repo, "no-such-branch", [DATA])

    def test_finalized_push_needs_confirmation(self) -> None:
        self.plant_history()
        tip = git(self.repo, "rev-parse", "main")
        with self.assertRaises(DataRewriteError):
            push_branch(self.repo, "finalized", tip)


class ShallowRefusalTest(RepoFixture):
    """A shallow clone is refused at entry, in every mode.
    The fixture clones over file:// at --depth 2, boundary outside.
    """

    def clone_shallow(self) -> Path:
        dest = Path(self._tmp.name) / "shallow"
        subprocess.run(
            ["git", "clone", "--depth", "2", f"file://{self.repo}", str(dest)],
            capture_output=True,
            check=True,
        )
        self.assertEqual(git(dest, "rev-parse", "--is-shallow-repository"), "true")
        return dest

    def test_refuses_shallow_rewrite(self) -> None:
        self.plant_history()
        shallow = self.clone_shallow()
        with self.assertRaises(DataRewriteError) as caught:
            rewrite_branch(shallow, "main", [DATA])
        self.assertIn("shallow", str(caught.exception))
        self.assertIn("full clone", str(caught.exception))

    def test_refuses_shallow_dry_run(self) -> None:
        self.plant_history()
        shallow = self.clone_shallow()
        with self.assertRaises(DataRewriteError) as caught:
            rewrite_branch(shallow, "main", [DATA], dry_run=True)
        self.assertIn("shallow", str(caught.exception))

    def test_cli_refuses_shallow_and_records_no_backup(self) -> None:
        self.plant_history()
        shallow = self.clone_shallow()
        for extra in ([], ["--dry-run"]):
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rc = main(
                    [
                        "data_rewrite.py",
                        "--repo",
                        str(shallow),
                        "--branch",
                        "main",
                        "--paths",
                        DATA,
                        *extra,
                    ]
                )
            self.assertEqual(rc, 1)
            self.assertIn("shallow", stderr.getvalue())
        refs = git(shallow, "for-each-ref", "--format=%(refname)")
        self.assertNotIn("data-rewrite", refs)

    def test_full_clone_control_passes_entry(self) -> None:
        self.plant_history()
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            rc = main(
                [
                    "data_rewrite.py",
                    "--repo",
                    str(self.repo),
                    "--branch",
                    "main",
                    "--paths",
                    DATA,
                    "--dry-run",
                ]
            )
        self.assertEqual(rc, 0)
        self.assertIn('"dry_run": true', stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
