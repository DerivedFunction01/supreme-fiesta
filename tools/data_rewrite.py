"""Data-change landing for the authored Parquet stock.

Filters the changed Parquets' prior versions out of a branch's
history, leaving the current data at the tip; the rule and the
safety form stand in BRANCHES.md ("Data changes on finalized").
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

BACKUP_PREFIX = "refs/backup/data-rewrite"
GUARDED_BRANCH = "finalized"


class DataRewriteError(RuntimeError):
    """The rewrite was refused or could not be carried out."""


@dataclass(frozen=True, slots=True)
class RewriteReport:
    branch: str
    old_tip: str
    new_tip: str
    rewritten: bool
    paths: list[str]
    commits_scanned: int
    commits_changed: int
    prior_blobs_removed: dict[str, int]
    backup_ref: str | None
    tip_tree: str
    dropped_signatures: int = 0
    dry_run: bool = False

    def to_dict(self) -> dict:
        return {
            "branch": self.branch,
            "old_tip": self.old_tip,
            "new_tip": self.new_tip,
            "rewritten": self.rewritten,
            "paths": self.paths,
            "commits_scanned": self.commits_scanned,
            "commits_changed": self.commits_changed,
            "prior_blobs_removed": self.prior_blobs_removed,
            "backup_ref": self.backup_ref,
            "tip_tree": self.tip_tree,
            "dropped_signatures": self.dropped_signatures,
            "dry_run": self.dry_run,
        }


def _git(
    repo: Path,
    *args: str,
    check: bool = True,
    env: dict[str, str] | None = None,
    data: bytes | None = None,
) -> subprocess.CompletedProcess:
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    out = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        env=full_env,
        input=data,
        check=False,
    )
    if check and out.returncode != 0:
        raise DataRewriteError(
            f"git {' '.join(args[:2])} failed: "
            f"{out.stderr.decode('utf-8', 'replace').strip()}"
        )
    return out


def _git_text(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    out = _git(repo, *args, env=env)
    return out.stdout.decode("utf-8", "replace").strip()


def derive_changed_paths(repo: Path, base: str, tip: str) -> list[str]:
    """Parquet paths changed in base..tip, sorted.

    The derivation the landing course states: the paths a landing
    touched, read off the range it landed over, Parquet only.
    """
    out = _git_text(repo, "diff", "--name-only", f"{base}..{tip}", "--", "*.parquet")
    return sorted(line for line in out.splitlines() if line.strip())


def blob_at(repo: Path, commit: str, path: str) -> str | None:
    """The blob hash a commit's tree carries for path, or None."""
    out = _git(repo, "ls-tree", commit, "--", path, check=False)
    text = out.stdout.decode("utf-8", "replace").strip()
    if not text:
        return None
    parts = text.split()
    return parts[2] if len(parts) >= 3 else None


def path_blob_census(repo: Path, ref: str, path: str) -> dict[str, list[str]]:
    """Every blob a ref's history carries for path, mapped to commits."""
    census: dict[str, list[str]] = {}
    commits = _git_text(repo, "rev-list", ref).splitlines()
    for commit in commits:
        blob = blob_at(repo, commit, path)
        if blob is not None:
            census.setdefault(blob, []).append(commit)
    return census


def _require_full_clone(repo: Path) -> None:
    """Refuse a shallow repository before anything reads its history.
    A shallow view truncates the walk: its census under-reports and
    its rebuild dies on a boundary parent the walk never saw.
    """
    if _git_text(repo, "rev-parse", "--is-shallow-repository") == "true":
        raise DataRewriteError(
            "repository is shallow; refusing to read history from a "
            "shallow view: a full clone is required (clone without "
            "--depth, or fetch --unshallow first)"
        )


def _require_clean_tree(repo: Path) -> None:
    out = _git_text(repo, "status", "--porcelain", "--untracked-files=no")
    if out:
        raise DataRewriteError(
            "working tree is dirty; refusing to rewrite history under it"
        )


def _parse_commit(raw: bytes) -> tuple[list[bytes], bytes]:
    head, _, message = raw.partition(b"\n\n")
    return head.split(b"\n"), message


def _header_values(lines: list[bytes], key: bytes) -> list[bytes]:
    return [line[len(key) + 1 :] for line in lines if line.startswith(key + b" ")]


def _strip_paths_from_tree(
    repo: Path, tree: str, paths: list[str], index_file: str
) -> str:
    env = {"GIT_INDEX_FILE": index_file}
    _git(repo, "read-tree", tree, env=env)
    for path in paths:
        _git(repo, "update-index", "--force-remove", "--", path, env=env)
    return _git_text(repo, "write-tree", env=env)


def rewrite_branch(
    repo: Path,
    branch: str,
    paths: list[str],
    *,
    dry_run: bool = False,
) -> RewriteReport:
    """Rebuild branch with each path in paths removed but at the tip.

    With dry_run=True nothing is written and no ref moves: the
    report carries the census the rewrite would act on.
    """
    if not branch or not branch.strip():
        raise DataRewriteError("a branch must be named; refusing to guess")
    if not paths:
        raise DataRewriteError("no changed paths named; nothing to rewrite")
    for path in paths:
        if not path.endswith(".parquet"):
            raise DataRewriteError(
                f"changed paths are Parquet stock only; refusing: {path}"
            )
    _require_full_clone(repo)
    _require_clean_tree(repo)
    old_tip = _git_text(repo, "rev-parse", f"refs/heads/{branch}")
    tip_tree = _git_text(repo, "rev-parse", f"{old_tip}^{{tree}}")
    commits = _git_text(
        repo, "rev-list", "--reverse", "--topo-order", old_tip
    ).splitlines()

    prior_blobs: dict[str, set[str]] = {path: set() for path in paths}
    tip_blobs = {path: blob_at(repo, old_tip, path) for path in paths}
    carriers: dict[str, list[str]] = {path: [] for path in paths}
    for commit in commits:
        if commit == old_tip:
            continue
        for path in paths:
            blob = blob_at(repo, commit, path)
            if blob is not None:
                carriers[path].append(commit)
                if blob != tip_blobs[path]:
                    prior_blobs[path].add(blob)
    removed = {p: len(blobs) for p, blobs in prior_blobs.items()}
    touched = [p for p in paths if carriers[p]]
    if dry_run or not touched:
        return RewriteReport(
            branch=branch,
            old_tip=old_tip,
            new_tip=old_tip,
            rewritten=False,
            paths=sorted(paths),
            commits_scanned=len(commits),
            commits_changed=0,
            prior_blobs_removed=removed,
            backup_ref=None,
            tip_tree=tip_tree,
            dry_run=dry_run,
        )

    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    backup_ref = f"{BACKUP_PREFIX}/{branch}/{stamp}-{old_tip[:12]}"
    _git(repo, "update-ref", backup_ref, old_tip)

    mapping: dict[str, str] = {}
    changed = 0
    dropped_signatures = 0
    handle = tempfile.NamedTemporaryFile(delete=False)
    index_file = handle.name
    handle.close()
    Path(index_file).unlink(missing_ok=True)
    try:
        for commit in commits:
            raw = _git(repo, "cat-file", "commit", commit).stdout
            lines, message = _parse_commit(raw)
            tree = _header_values(lines, b"tree")[0].decode()
            parents = [mapping[p.decode()] for p in _header_values(lines, b"parent")]
            if commit == old_tip:
                new_tree = tree
            else:
                present = [p for p in paths if blob_at(repo, commit, p) is not None]
                new_tree = (
                    _strip_paths_from_tree(repo, tree, present, index_file)
                    if present
                    else tree
                )
            kept: list[bytes] = []
            dropping = False
            for line in lines:
                if line.startswith(b" "):
                    # continuation of the previous header (a signature
                    # block); it stands or falls with that header
                    if not dropping:
                        kept.append(line)
                    continue
                key = line.split(b" ", 1)[0]
                dropping = key == b"gpgsig"
                if key in (b"tree", b"parent"):
                    continue
                if dropping:
                    dropped_signatures += 1
                    continue
                kept.append(line)
            new_lines = [f"tree {new_tree}".encode()]
            new_lines += [f"parent {p}".encode() for p in parents]
            new_lines += kept
            payload = b"\n".join(new_lines) + b"\n\n" + message
            new_oid = _hash_object(repo, payload)
            mapping[commit] = new_oid
            if new_oid != commit:
                changed += 1
    finally:
        Path(index_file).unlink(missing_ok=True)

    new_tip = mapping[old_tip]
    _git(repo, "update-ref", f"refs/heads/{branch}", new_tip, old_tip)
    return RewriteReport(
        branch=branch,
        old_tip=old_tip,
        new_tip=new_tip,
        rewritten=True,
        paths=sorted(paths),
        commits_scanned=len(commits),
        commits_changed=changed,
        prior_blobs_removed=removed,
        backup_ref=backup_ref,
        tip_tree=tip_tree,
        dropped_signatures=dropped_signatures,
    )


def _hash_object(repo: Path, payload: bytes) -> str:
    out = _git(repo, "hash-object", "-w", "-t", "commit", "--stdin", data=payload)
    return out.stdout.decode().strip()


def push_branch(
    repo: Path,
    branch: str,
    old_tip: str,
    *,
    remote: str = "origin",
    confirm_finalized: bool = False,
) -> None:
    """Repush the rewritten branch by force-with-lease on old_tip."""
    if not branch or not branch.strip():
        raise DataRewriteError("a branch must be named; refusing to guess")
    if branch == GUARDED_BRANCH and not confirm_finalized:
        raise DataRewriteError(
            "refusing to repush finalized without --confirm-finalized: "
            "running the script against finalized is the landing "
            "course's own act"
        )
    _git(
        repo,
        "push",
        f"--force-with-lease={branch}:{old_tip}",
        remote,
        branch,
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", required=True, help="branch to rewrite")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--paths", nargs="+", help="changed Parquet paths, named explicitly"
    )
    group.add_argument(
        "--range",
        dest="range_spec",
        help="BASE..TIP range to derive the changed Parquet paths from; "
        "TIP must be the branch tip",
    )
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--repo", default=".", help="repository root")
    parser.add_argument(
        "--push",
        action="store_true",
        help="repush after the rewrite, by force-with-lease",
    )
    parser.add_argument(
        "--confirm-finalized",
        action="store_true",
        help="required to --push the finalized branch",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="report the census the rewrite would act on; write nothing",
    )
    args = parser.parse_args(argv[1:])
    repo = Path(args.repo).resolve()
    try:
        _require_full_clone(repo)
        if args.range_spec:
            base, _, tip = args.range_spec.partition("..")
            tip = tip.lstrip(".")
            if not base or not tip:
                raise DataRewriteError(
                    f"range must read BASE..TIP; got: {args.range_spec}"
                )
            branch_tip = _git_text(repo, "rev-parse", f"refs/heads/{args.branch}")
            if _git_text(repo, "rev-parse", tip) != branch_tip:
                raise DataRewriteError(
                    "the range tip is not the branch tip; the derivation "
                    "must describe the landing being ridden"
                )
            paths = derive_changed_paths(repo, base, tip)
        else:
            paths = list(args.paths)
        report = rewrite_branch(repo, args.branch, paths, dry_run=args.dry_run)
        if args.push and report.rewritten:
            push_branch(
                repo,
                args.branch,
                report.old_tip,
                remote=args.remote,
                confirm_finalized=args.confirm_finalized,
            )
    except DataRewriteError as exc:
        print(f"data_rewrite: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
