"""Which run a session is in. The package works only inside one: no hook does anything outside it."""

from __future__ import annotations

from pathlib import Path

from allowing import take_allow
from layout import RUN_BOARD, run_dir
from names import FOLDER
from repo import common_dir, home
from sessions import session_path, sid_file


def _left(r: Path, sid: str) -> Path:
    """The run this session left on the user's word."""
    return r / f".left-{sid_file(r, sid).name[5:]}"


def bound_run(payload: dict) -> str:
    """The open run this session is bound to, else "". Writing a run's board binds the session, and the
    user's word ends it. Nothing is created where no run was ever started."""
    top = home()
    if not top or not (top / FOLDER).is_dir():
        return ""
    r = common_dir() / "orchestration"
    sid = str(payload.get("session_id") or "").strip()
    if not sid or not (r / "sessions").is_dir():
        return ""
    _bind_by_board(r, payload, sid)
    bound = sid_file(r, sid)
    if not bound.exists():
        return ""
    oid = bound.read_text(encoding="utf-8").strip()
    if not oid or not run_dir(top, oid).is_dir() or not session_path(r, oid).is_file():
        return ""
    if take_allow(r, "leave", str(payload.get("transcript_path") or "")):
        bound.unlink()
        _left(r, sid).write_text(oid, encoding="utf-8")
        return ""
    return oid


def _bind_by_board(r: Path, payload: dict, sid: str) -> None:
    """A session that writes an open run's board runs that run."""
    if payload.get("agent_id") or payload.get("tool_name") not in ("Edit", "Write") or sid_file(r, sid).exists():
        return
    path = str((payload.get("tool_input") or {}).get("file_path") or "").replace("\\", "/")
    found = RUN_BOARD.search(path)
    if not found or not session_path(r, found.group(1)).is_file():
        return
    left = _left(r, sid)
    if not left.is_file() or left.read_text(encoding="utf-8") != found.group(1):
        sid_file(r, sid).write_text(found.group(1), encoding="utf-8")


def _naming(r: Path, mark: str, oid: str) -> list[Path]:
    return [f for f in r.glob(mark) if f.read_text(encoding="utf-8").strip() == oid]


def end(r: Path, oid: str) -> None:
    """A closed run holds no session."""
    for f in _naming(r, ".sid-*", oid) + _naming(r, ".left-*", oid):
        f.unlink(missing_ok=True)


def take_up(r: Path, oid: str) -> None:
    """Started again: a session that left it may be bound to it again."""
    for f in _naming(r, ".left-*", oid):
        f.unlink(missing_ok=True)
