"""A project that still has the hand-copied workflow: its own hooks hold its own runs."""

from pathlib import Path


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
