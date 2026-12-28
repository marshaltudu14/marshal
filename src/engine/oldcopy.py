"""A project that still has the hand-copied workflow: its own hooks hold what is not a run of this package."""

from pathlib import Path

from layout import run_dir


def wired(top: Path) -> bool:
    if not (top / ".claude" / "orchestration" / "orch.py").is_file():
        return False
    for name in ("settings.json", "settings.local.json"):
        try:
            if "orchestration/orch.py" in (top / ".claude" / name).read_text(encoding="utf-8"):
                return True
        except OSError:
            continue
    return False


def holds(top: Path, oid: str) -> bool:
    """Do the old copy's hooks hold this session, so that this package's stay out of the way?"""
    return wired(top) and not (oid and run_dir(top, oid).is_dir())
