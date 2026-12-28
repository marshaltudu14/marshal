"""Where git keeps things, read from its own files: no program is started, so it cannot hang."""

from __future__ import annotations

from pathlib import Path


def find(directory: str) -> tuple[Path, Path, Path] | None:
    """(checkout, its git folder, the git folder all its worktrees share); None outside a repository."""
    try:
        start = Path(directory).resolve()
        if not start.is_dir():
            return None
        for top in (start, *start.parents):
            git = top / ".git"
            if git.is_file():
                git = (top / git.read_text(encoding="utf-8").split(":", 1)[1].strip()).resolve()
            elif not git.is_dir():
                continue
            shared = git / "commondir"
            common = (git / shared.read_text(encoding="utf-8").strip()).resolve() if shared.is_file() else git
            return top, git, common
    except (OSError, ValueError, IndexError):
        pass
    return None


def common(directory: str) -> Path | None:
    found = find(directory)
    return found[2] if found else None


def branch(directory: str) -> str:
    """The branch checked out there, "HEAD" when none is, "" when it cannot be read."""
    found = find(directory)
    if not found:
        return ""
    try:
        head = (found[1] / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    return head.removeprefix("ref: refs/heads/") if head.startswith("ref: ") else "HEAD"
