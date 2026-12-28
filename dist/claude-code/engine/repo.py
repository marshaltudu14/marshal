"""What git says: the repository, its home checkout, its base and the state of a branch."""

from __future__ import annotations

import subprocess
from pathlib import Path

from say import die

def git(*args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", *args], capture_output=True, text=True, check=False
        )
    except FileNotFoundError:
        die("git is not on PATH")
    return out.stdout.strip() if out.returncode == 0 else None


_common: dict[str, Path] = {}  # by directory: one process asks many times, and git is slow to start


def common_dir() -> Path | None:
    here = str(Path.cwd())
    if here not in _common:
        common = git("rev-parse", "--git-common-dir")
        if common is None:
            return None
        path = Path(common)
        _common[here] = (path if path.is_absolute() else Path.cwd() / path).resolve()
    return _common[here]
def root() -> Path:
    """The coordination folder, in the git common directory every worktree shares."""
    common = common_dir()
    if common is None:
        die("not inside a git repository")
    r = common / "orchestration"
    for sub in ("sessions", "heartbeat", "read", "locks"):
        (r / sub).mkdir(parents=True, exist_ok=True)
    return r
def home() -> Path | None:
    """The home checkout: a run's files and the project facts live there, never in a worktree."""
    common = common_dir()
    if common and common.name == ".git":
        return common.parent
    top = git("rev-parse", "--show-toplevel")
    return Path(top) if top else None


def detect_base(explicit: str | None) -> str | None:
    if explicit:
        return explicit
    head = git("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head
    for c in (f"origin/{n}" for n in ("develop", "main", "master")):
        if git("rev-parse", "--verify", "--quiet", c) is not None:
            return c
    return None


def work_state(branch: str | None, base: str | None) -> str:
    """merged | gone | unmerged | unknown - what git says about the work."""
    if not branch:
        return "unknown"
    ref = None
    for cand in (branch, f"origin/{branch}"):
        if git("rev-parse", "--verify", "--quiet", cand) is not None:
            ref = cand
            break
    if ref is None:
        return "gone"
    if base and git("rev-parse", "--verify", "--quiet", base) is not None:
        ahead = git("rev-list", "--count", f"{base}..{ref}")
        if ahead is not None:
            return "merged" if ahead.strip() == "0" else "unmerged"
    return "unknown"
