"""What ships, told from the command's words and git's own files: the answer for a step that could not be checked."""

from __future__ import annotations

import os

import gitfiles
from allowing import drop_unchecked
from layout import run_dir
from merging import merge_act
from project import values_in
from publishing import deployment
from release import pushed
from sessions import session_path, sid_file
from shellwords import git_calls

_UNKNOWN = "?"  # a branch that cannot be read may be the release branch


class _Files:
    """What a push asks about the run, answered without starting a program."""

    def __init__(self, top, common, oid):
        self.top, self.common, self.oid = top, common, oid

    def project(self, key: str) -> list[str]:
        found = values_in(self.top, key)
        if key == "Release branches":  # unchecked, a push to the base is held like a release
            return found + values_in(self.top, "Base branch") + [_UNKNOWN]
        return found

    def in_repository(self, directory: str) -> bool:
        return not os.path.isdir(directory) or gitfiles.common(directory) == self.common

    def current_branch(self, directory: str) -> str:
        return gitfiles.branch(directory) or _UNKNOWN


def lapse(payload: dict) -> None:
    """Drop what was permitted to this session's run; told from files alone, as time may be up."""
    files = _run_files(payload)
    if files:
        drop_unchecked(files.common / "orchestration", files.oid)


def _run_files(payload: dict) -> _Files | None:
    """The files of the open run this session is bound to; None outside a run."""
    found = gitfiles.find(os.getcwd())
    sid = str(payload.get("session_id") or "").strip()
    if not found or not sid:
        return None
    checkout, _, common = found
    coord = common / "orchestration"
    top = common.parent if common.name == ".git" else checkout
    bound = sid_file(coord, sid)
    if not bound.is_file():
        return None
    oid = bound.read_text(encoding="utf-8").strip()
    if not oid or not run_dir(top, oid).is_dir() or not session_path(coord, oid).is_file():
        return None
    return _Files(top, common, oid)


def in_run(payload: dict) -> bool:
    """Is this session bound to an open run? True when it cannot be told."""
    try:
        return bool(_run_files(payload))
    except OSError:
        return True


def ships(payload: dict) -> str:
    """What the command would publish, deploy, release or merge; "" when nothing, and outside a run."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return ""
    command = str((payload.get("tool_input") or {}).get("command") or "")
    files = _run_files(payload) if command else None
    if not files:
        return ""
    cwd = str(payload.get("cwd") or "")
    for sub, args, where in git_calls(command, cwd):
        what = pushed(args, where, files) if sub == "push" else ""
        if what:
            return "a push whose branch could not be told" if what.endswith(f" {_UNKNOWN}") else what
    entered = ""  # a lasting branch the command moves to before it merges
    for sub, args, where in git_calls(command, cwd):
        lasting = files.project("Base branch") + files.project("Release branches") + ["main", "master"]
        if sub in ("checkout", "switch"):
            entered = next((a for a in args if a in lasting), "")
        elif sub == "merge" and not {"--abort", "--quit", "--help"} & set(args):
            branch = entered or gitfiles.branch(where)
            if branch in lasting:
                return f"a merge into {branch}"
    what = merge_act(command, cwd, ask=lambda args, where: None)
    if what:
        return what
    words = deployment(command, files.project("Release commands"))
    return f"a deployment ({words[:40]})" if words else ""
