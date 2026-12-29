"""The package this engine belongs to: the installed one, or the copy a run holds."""

from __future__ import annotations

import json
from pathlib import Path


def root() -> Path:
    return Path(__file__).resolve().parent.parent


def core() -> Path:
    """The steps."""
    return root() / "core"


def limits() -> dict:
    return json.loads((core() / "limits.json").read_text(encoding="utf-8"))


def manifest(at: Path | None = None) -> tuple[str, str]:
    """(version, coding tool) from the manifest the build put beside the engine, of this package or one `at`."""
    at = at or root()
    for path in [at / "version.json", *sorted(at.glob(".*-plugin/plugin.json"))]:
        try:
            version = str(json.loads(path.read_text(encoding="utf-8"))["version"])
        except (OSError, ValueError, KeyError):
            continue
        tool = {".claude-plugin": "claude-code", ".codex-plugin": "codex"}.get(path.parent.name, "unknown")
        return version, tool
    return "source", "unknown"
