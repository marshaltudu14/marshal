"""What the launcher starts: the engine copy the session's run keeps, or the installed one."""

from __future__ import annotations

import io
import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HOOKS = ("guard", "stopcheck", "after-reset")
INSTALLED_ONLY = ("init", "install", "session-start", "renew-pins")
# Roles and rosters are read with these; a copy made before there were domains cannot answer them.
OF_DOMAINS = ("role", "roster", "domains")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _ids(argv: list[str], coord: Path) -> list[str]:
    """The run ids this call may belong to, the surest first."""
    ids = []
    if argv[0] in HOOKS:  # the session is named on standard input, which the engine reads again
        raw = sys.stdin.buffer.read()
        sys.stdin = io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8", errors="replace")
        try:
            sid = str(json.loads(raw.decode("utf-8", "replace")).get("session_id") or "")
        except (ValueError, AttributeError):
            sid = ""
        key = re.sub(r"[^A-Za-z0-9]", "", sid)[-40:]
        ids.append(_read(coord / f".sid-{key}") if key else "")
        if argv[0] != "stopcheck":  # these hold only the run a session is bound to
            return ids
    else:
        ids += [a for a in argv[1:] if a.startswith("ORCH-")]
    here = re.sub(r"[^A-Za-z0-9]", "", str(Path.cwd()))[-32:]
    return ids + [os.environ.get("ORCH_ID", ""), _read(coord / f".me-{here}")]


def _folder(installed: Path) -> str:
    """The project folder of this package, as names.py says it."""
    return runpy.run_path(str(installed / "names.py"))["FOLDER"]


def _pinned(argv: list[str], installed: Path) -> Path | None:
    if not argv or argv[0] in INSTALLED_ONLY:
        return None
    out = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True, check=False)
    if out.returncode != 0:
        return None
    common = Path(out.stdout.strip()).resolve()
    for oid in _ids(argv, common / "orchestration"):
        if oid and re.fullmatch(r"[\w.-]+", oid):
            engine = common.parent / _folder(installed) / "private" / "runs" / oid / "pinned" / "engine"
            if argv[0] in OF_DOMAINS and not (engine.parent / "domains").is_dir():
                return None
            return engine if (engine / "main.py").is_file() else None
    return None


def run(argv: list[str]) -> None:
    installed = Path(__file__).resolve().parent
    try:
        engine = _pinned(argv, installed) or installed
    except Exception:  # a hook that fails here would stop all work
        engine = installed
    os.environ.pop("ORCH_INSTALLED", None)
    if engine != installed:  # a run's copy says when the installed one differs
        os.environ["ORCH_INSTALLED"] = str(installed)
    sys.path[0] = str(engine)
    sys.argv = [str(engine / "main.py"), *argv]
    runpy.run_path(str(engine / "main.py"), run_name="__main__")


if __name__ == "__main__":
    run(sys.argv[1:])
