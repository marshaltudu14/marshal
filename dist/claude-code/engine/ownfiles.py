"""The files the gates rest on: a run's own copy of the package, and which session it binds."""

from __future__ import annotations

from layout import norm
from names import FOLDER
from pointers import ENFORCEMENT, doc
from shelltargets import changed

_PINNED = "/pinned/"
_BINDING = "/orchestration/.sid-"
_STUDY = "/studies/records/"  # written by the engine alone


def _pinned(path: str) -> bool:
    p = norm(path) + "/"
    return f"/{FOLDER.lower()}/private/runs/" in p and _PINNED in p


def touched(tool: str, call: dict, command: str, cwd: str, trees: list[str]) -> str:
    """Why a call may not change what it changes, "" when it may."""
    def inside(target):  # a run of another checkout or a copy elsewhere is not this one's
        return target.startswith("*") or any(target.startswith(tree) for tree in trees)

    if tool in ("Edit", "Write"):
        path = str(call.get("file_path") or "")
        hit = (_pinned(path) or _BINDING in norm(path) or _STUDY in norm(path)) and inside(norm(path))
    else:
        hit = bool(command) and ("pinned" in command or ".sid-" in command or "records" in command) and any(
            changed(command, cwd, [], [], under=part, inside=inside)
            for part in (_PINNED.rstrip("/") + "/", _BINDING, _STUDY))
    if not hit:
        return ""
    return f"This changes a file the checks of this run rest on. Read {doc(ENFORCEMENT)}"
